#!/usr/bin/env python3
"""Claude Code status line for Windows: the same two lines as statusline.sh, without bash or jq.

  Opus 5.5·high │  main*↑1          (+ the folder when the mod's red bar is off)
  ctx ▰▰▱▱▱▱▱▱ 23% │ 5h ▰▱▱▱ 34% ↻14:00 │ 7d ▰▱▱▱ 12% ↻Mon │ $1.23 │ +120 −8 │ 12m

Claude Code sends session info as JSON on stdin. A segment whose data is missing is left out.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime


def rgb(code, bold=False):
    return "\x1b[%s38;2;%sm" % ("1;" if bold else "", code)


RED, PINK, DRED, CYAN = rgb("197;0;60", True), rgb("255;59;92"), rgb("136;4;37"), rgb("85;234;212")
YELLOW, WHITE, GREY, DIM = rgb("243;230;0"), rgb("200;211;218"), rgb("122;127;144"), rgb("74;78;92")
R = "\x1b[0m"
SEP = " %s│%s " % (DRED, R)


def at(data, *path):
    for key in path:
        data = data.get(key) if isinstance(data, dict) else None
    return data


def number(value):
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def clean(text):
    return "".join(c for c in str(text) if c.isprintable())


def resets(value, fmt):
    try:
        if number(value) is not None:
            return datetime.fromtimestamp(value).strftime(fmt)
        if value:
            return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone().strftime(fmt)
    except (ValueError, OSError, OverflowError):
        pass
    return ""


def meter(label, percent, cells, reset=""):
    """Grey label, thin bar (cyan / yellow from 70% / red from 90%), percent."""
    p = int(percent)
    color = PINK if p >= 90 else YELLOW if p >= 70 else CYAN
    filled = min(cells, max(1 if p > 0 else 0, (p * cells + 50) // 100))  # any use shows one cell
    out = "%s%s%s %s%s%s %s%d%%%s" % (GREY, label, R, color, "▰" * filled + "▱" * (cells - filled), R, GREY, p, R)
    return out + (" %s↻%s%s" % (DIM, reset, R) if reset else "")


def statusbar_off():
    conf = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "cyberclaude", "settings.conf")
    try:
        with open(conf, encoding="utf-8") as f:
            return bool(re.search(r"^\s*claude\.statusbar\s*=\s*off", f.read(), re.M))
    except OSError:
        return False


def find_git():
    """git on PATH, or the copy inside GitHub Desktop."""
    found = shutil.which("git")
    if found:
        return found
    app = os.path.join(os.environ.get("LOCALAPPDATA", ""), "GitHubDesktop", "app-*", "resources", "app", "git", "cmd", "git.exe")
    copies = glob.glob(app)
    return max(copies, key=os.path.getmtime) if copies else None


def git_segment(folder):
    git = find_git()
    if not git:
        return ""
    # git with a folder's own fsmonitor/hooks switched off, and no fetching (a "partial clone" can name
    # a command to fetch missing files with): a downloaded repo can't run code through the status bar
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="")

    def g(*args):
        r = subprocess.run([git, "-c", "safe.bareRepository=explicit", "-c", "core.fsmonitor=false",
                            "-c", "core.hooksPath=/dev/null", "-C", folder, "--no-optional-locks"] + list(args),
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=5,
                           stdin=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return r.returncode, r.stdout

    try:
        branch = clean(g("branch", "--show-current")[1].strip())
        if not branch:
            return ""
        seg = "%s\ue0a0 %s%s%s%s" % (DRED, R, WHITE, branch, R)
        # the * (unsaved changes) needs `git status`, which can run filter programs; a folder that sets
        # up its own filters (not your global ones, like git-lfs) is skipped instead of trusted
        code, filters = g("config", "--show-scope", "--get-regexp", r"^filter\.")
        if code <= 1 and not re.search(r"^(local|worktree)\s", filters, re.M):
            if g("status", "--porcelain", "--untracked-files=no", "--ignore-submodules=all")[1].strip():
                seg += "%s*%s" % (PINK, R)
        code, counts = g("rev-list", "--left-right", "--count", "@{upstream}...HEAD")
        if code == 0 and len(counts.split()) == 2:
            behind, ahead = (int(x) for x in counts.split())
            seg += "%s↑%d%s" % (CYAN, ahead, R) if ahead else ""
            seg += "%s↓%d%s" % (CYAN, behind, R) if behind else ""
        return seg
    except (OSError, ValueError, subprocess.SubprocessError):
        return ""


def main():
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig", "replace"))
    except ValueError:
        data = {}

    # ---- line 1: who and where
    top = "%s%s%s" % (RED, clean(at(data, "model", "display_name") or "Claude"), R)
    effort = at(data, "effort", "level")
    if effort:
        top += "%s·%s%s%s%s" % (DIM, R, GREY, clean(effort), R)
    folder = at(data, "workspace", "current_dir") or at(data, "cwd")
    if isinstance(folder, str) and folder:
        if statusbar_off():  # otherwise the folder is on the mod's red bar right above
            home = os.path.normcase(os.path.normpath(folder)) == os.path.normcase(os.path.expanduser("~"))
            name = "~" if home else os.path.basename(os.path.normpath(folder)) or folder
            top += "%s%s%s%s" % (SEP, YELLOW, clean(name), R)
        branch = git_segment(folder)
        top += SEP + branch if branch else ""

    # ---- line 2: meters
    segs = []
    for label, cells, path, fmt in (("ctx", 8, ("context_window",), None),
                                    ("5h", 4, ("rate_limits", "five_hour"), "%H:%M"),
                                    ("7d", 4, ("rate_limits", "seven_day"), "%a")):
        used = number(at(data, *path, "used_percentage"))
        if used is not None:
            segs.append(meter(label, used, cells, resets(at(data, *path, "resets_at"), fmt) if fmt else ""))
    cost = number(at(data, "cost", "total_cost_usd"))
    if cost is not None:
        segs.append("%s$%.2f%s" % (WHITE, cost, R))
    added, removed = (number(at(data, "cost", "total_lines_" + k)) or 0 for k in ("added", "removed"))
    if added or removed:
        segs.append("%s+%d%s %s−%d%s" % (CYAN, added, R, PINK, removed, R))
    took = number(at(data, "cost", "total_duration_ms"))
    if took is not None:
        m = int(took // 60000)
        segs.append("%s%s%s" % (GREY, "%dh%02dm" % (m // 60, m % 60) if m >= 60 else "%dm" % m, R))

    sys.stdout.buffer.write((top + "\n" + SEP.join(segs)).encode("utf-8"))


if __name__ == "__main__":
    main()
