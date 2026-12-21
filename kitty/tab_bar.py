"""CyberClaude tab titles for kitty (kitty calls draw_title(data) for the {custom} field of tab_title_template).

Each tab reads, top to bottom:
     1 folder · command      yellow number (one space in from the edge), then the tab's name
       name, continued       a long name wraps under its first letter, not under the number
       ⎇ branch              the git branch of the folder the tab is in (only inside a git folder)
       ◆ needs you           Claude's status dot + words (only when a Claude in that tab reports one)

The empty part of each card is filled with faint diagonal lines (the card's color, a little lighter).
The name and branch use the tab's own text color (cyan on the open tab, dim on the others).
With the tab bar at the bottom (`cyber set tabbar bottom`) the same pieces sit on one line.
This file only reads: the tab's folder, .git/HEAD, and the status kitty already holds. A failure
here falls back to "number name" so the tab bar can never break.
"""
import os
import re
import stat
import time

Y, C, G, R_, DIM, RST = ("\x1b[38;2;243;230;0m", "\x1b[38;2;85;234;212m", "\x1b[38;2;75;214;161m",
                         "\x1b[38;2;255;59;92m", "\x1b[38;2;122;127;144m", "\x1b[39m")
BOLD, NOBOLD = "\x1b[1m", "\x1b[22m"
WIDTH = 22  # tab_title_max_length in cyberclaude-tabbar.conf: lines are wrapped here so kitty doesn't re-wrap them
SETTINGS = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "cyberclaude", "settings.conf")

# Claude status: state name -> (dot and words, color)
STATUS = {
    "working": ("● working", C),
    "blocked": ("◆ needs you", Y),
    "done": ("✓ done", G),
    "error": ("✘ error", R_),
    "failed": ("✘ error", R_),
    "idle": ("○ idle", DIM),
}

_cache = {}
_CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]")


def _clean(text, limit=120):
    """Text from files or titles can contain escape codes: drop control characters and cap the length."""
    return _CONTROL.sub("", str(text))[:limit]


def _read_small(path, limit=512):
    """First bytes of a regular file only (never a pipe or device, which could block kitty's drawing)."""
    st = os.stat(path)
    if not stat.S_ISREG(st.st_mode):
        return ""
    with open(path, "rb") as f:
        return f.read(limit).decode("utf-8", "replace").strip()


def _cached(key, ttl, fn):
    now = time.monotonic()
    hit = _cache.get(key)
    if hit and now - hit[0] < ttl:
        return hit[1]
    value = fn()
    _cache[key] = (now, value)
    return value


def _setting(name, default):
    def read():
        try:
            for raw in open(SETTINGS):
                line = raw.split("#", 1)[0]
                if "=" in line and line.split("=", 1)[0].strip() == name:
                    return line.split("=", 1)[1].strip() or default
        except OSError:
            pass
        return default
    return _cached("setting:" + name, 5, read)


def _branch(wd):
    """Git branch (or short commit) for a folder, found by reading .git/HEAD; no git program is run."""
    def read():
        d = wd
        for _ in range(40):
            dot = os.path.join(d, ".git")
            if os.path.isdir(dot):
                head = os.path.join(dot, "HEAD")
                break
            if os.path.isfile(dot):  # worktree or submodule: ".git" is a file pointing at the real folder
                try:
                    target = _read_small(dot)
                except OSError:
                    return ""
                if not target.startswith("gitdir:"):
                    return ""
                gd = target[7:].strip()
                head = os.path.join(gd if os.path.isabs(gd) else os.path.join(d, gd), "HEAD")
                break
            parent = os.path.dirname(d)
            if parent == d:
                return ""
            d = parent
        else:
            return ""
        try:
            text = (_read_small(head).splitlines() or [""])[0].strip()
        except OSError:
            return ""
        if text.startswith("ref: refs/heads/"):
            return _clean(text[len("ref: refs/heads/"):], 60)
        return _clean(text, 7)  # detached head: short commit
    return _cached("branch:" + wd, 3, read) if wd else ""


def _claude_state(data):
    """The most urgent status a program in this tab reported (kitty keeps it per window), or ''."""
    from kitty.boss import get_boss
    tab_id = data.get("tab_id")
    if tab_id is None:
        tab_id = data["tab"].tab_id
    tab = get_boss().tab_for_id(tab_id)
    if tab is None:
        return ""
    best, best_rank = "", None
    for window in tab.windows:
        ps = getattr(window, "program_status", None)
        record = ps.most_urgent() if ps is not None else None
        if record is None:
            continue
        state = getattr(record, "state", "")
        state = getattr(state, "name", state)
        state = str(state).rsplit(".", 1)[-1].lower()
        rank = ps.rank(record) if hasattr(ps, "rank") else (0,)
        if best_rank is None or rank > best_rank:
            best, best_rank = state, rank
    return best


def _width(text):
    try:
        from kitty.fast_data_types import wcswidth
        return wcswidth(text)
    except Exception:
        return len(text)


def _wrap(text, first, rest):
    """Split text into lines: the first at most `first` cells wide, the others at most `rest`.
    Breaks after a space or a / when one is near the end of the line, otherwise mid-word."""
    lines, limit = [], first
    while _width(text) > limit and limit > 0:
        cut, used = 0, 0
        for i, ch in enumerate(text):
            used += max(_width(ch), 0)
            if used > limit:
                break
            cut = i + 1
        cut = max(cut, 1)
        soft = max(text.rfind(" ", 0, cut + 1), text.rfind("/", 0, cut))
        if soft >= cut // 3:
            cut = soft + 1
        lines.append(text[:cut].rstrip())
        text = text[cut:].lstrip(" ")
        limit = rest
    lines.append(text)
    return lines


_RGB = re.compile(r"(\d+)[:;](\d+)[:;](\d+)m$")
HATCH = "\u2571"  # ╱


def _texture(data):
    """Color for the faint diagonal lines on a card: the card's own background, 14% lighter.
    Taken from the tab's current background, so it also works on a tab that has turned red."""
    m = _RGB.search(str(data["fmt"].bg.tab))
    r, g, b = (int(v) for v in m.groups())
    r, g, b = (round(v + (255 - v) * 0.14) for v in (r, g, b))
    return "\x1b[38;2;%d;%d;%dm" % (r, g, b)


def _hatch(row, start, end):
    """Diagonal lines from column `start` to `end`: every other cell, shifted one per row so they join up."""
    return "".join(HATCH if (c + row) % 2 == 0 else " " for c in range(start, end))


FILLER = {"a", "an", "the", "and", "or", "of", "to", "for", "in", "on", "at", "with", "my", "your", "this", "that",
          "project", "folder", "repo", "session", "please", "some", "new"}
SKIP_CMD = {"sudo", "env", "command", "builtin", "nocorrect", "noglob", "time", "exec", "caffeinate", "nice"}
SHORT_MAX = 16


def _short(title):
    """The shortest name that still says what the tab is (only for names kitty made, never one you typed):
        TerminalDesign · git log --oneline   ->  TerminalDesign · git     (folder + program, no arguments)
        ✳ Fix the login bug in auth module   ->  Fix login bug            (Claude's topic: first words, no filler)
    """
    title = title.strip()
    if " · " in title:  # from shell/cyber.zsh: "folder · command"
        folder, cmd = title.split(" · ", 1)
        words = [w for w in cmd.replace("…", "").split() if "=" not in w and not w.startswith("-")]
        while words and words[0] in SKIP_CMD:
            words.pop(0)
        prog = os.path.basename(words[0]) if words else ""
        return folder + (" · " + prog if prog else "")
    title = re.sub(r"^[^\w~/]+", "", title)  # Claude's spinner / ✳ in front
    words = title.split()
    if len(words) <= 1:
        return title
    kept = [w for i, w in enumerate(words) if i == 0 or w.lower().strip(".,:;!?") not in FILLER] or words
    out = kept[0]
    for w in kept[1:]:
        if len(out) + 1 + len(w) > SHORT_MAX:
            break
        out += " " + w
    return out


def _typed_name(data):
    """The name you gave the tab yourself (Cmd+Shift+I), or ''."""
    from kitty.boss import get_boss
    tab = get_boss().tab_for_id(data["tab_id"])
    return (getattr(tab, "name", "") or "") if tab is not None else ""


def _build(data):
    number = str(int(data["index"]))
    title = _clean(data["title"], 200)
    try:
        if not _typed_name(data):
            title = _short(title) or title
    except Exception:
        pass
    try:
        branch = _branch(data["tab"].active_wd)
    except Exception:
        branch = ""
    try:
        state = _claude_state(data)
    except Exception:
        state = ""
    try:
        # the tab's own text color (active/inactive_tab_foreground in the colors file); a plain "back to default"
        # would give the dim inactive color on every tab
        text = str(data["fmt"].fg.tab)
    except Exception:
        text = RST
    try:
        tex = _texture(data)
    except Exception:
        tex = ""
    num = Y + BOLD + number + text + NOBOLD
    extra = []  # (plain text for measuring, text with colors)
    if branch:
        extra.append(("\ue0a0 " + branch, text + "\ue0a0 " + branch))
    if state in STATUS:
        words, color = STATUS[state]
        extra.append((words, color + words + text))
    if _setting("tabbar", "left") == "bottom":
        line = "  ".join([" " + num + " " + title] + [e[1] for e in extra])
        return line + (" " + tex + HATCH * 3 + text if tex else "") + " "
    pad = " " * (len(number) + 2)  # lines under the name start where the name starts
    names = _wrap(title, WIDTH - len(pad), WIDTH - len(pad))
    rows = [(" " + number + " " + names[0], " " + num + " " + names[0])]
    rows += [(pad + n, pad + text + n) for n in names[1:]]
    rows += [(pad + e[0], pad + e[1]) for e in extra]
    out = []
    for i, (plain, colored) in enumerate(rows):
        used = _width(plain) + 1  # one blank cell between the words and the lines
        if tex and used < WIDTH:
            colored += " " + tex + _hatch(i, used, WIDTH) + text
        out.append(colored)
    return "\n".join(out)


def draw_title(data):
    try:
        return _build(data)
    except Exception:
        return "%s %s" % (_clean(data.get("index", ""), 4), _clean(data.get("title", ""), 200))
