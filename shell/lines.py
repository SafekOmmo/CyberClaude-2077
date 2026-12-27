#!/usr/bin/env python3
"""Read CyberClaude's lines: the built-in ones (claude/plugin/cyberclaude/hooks/lines.ts,
plain JSON inside) plus your own (~/.config/cyberclaude/lines.json, from `cyber lines add`).

  import lines; lines.load()["welcome"]
  python3 lines.py --zsh          # zsh arrays for the shell's own lines (cached by cyber.zsh)
  python3 lines.py --json <file>  # the same lines as JSON (cached by windows/shell.ps1)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "claude", "plugin", "cyberclaude", "hooks", "lines.ts")
MINE = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "cyberclaude", "lines.json")
MARK = "\nexport const LINES = "


def add_mine(data):
    """Your lines go after the built-in ones. Keys are paths: "welcome", "timed.monday"."""
    try:
        with open(MINE, encoding="utf-8") as f:
            mine = json.load(f)
    except (OSError, ValueError):
        return data
    if not isinstance(mine, dict):
        return data
    for path, extra in mine.items():
        node = data
        *parents, last = str(path).split(".")
        for part in parents:
            node = node.get(part) if isinstance(node, dict) else None
        if isinstance(node, dict) and isinstance(node.get(last), list) and isinstance(extra, list):
            node[last] = node[last] + [x for x in extra if isinstance(x, str) and x.strip()]
    return data


def load(mine=True):
    with open(SRC, encoding="utf-8") as f:
        text = f.read()
    data = json.loads(text[text.index(MARK) + len(MARK):])
    return add_mine(data) if mine else data


def zsh_quote(s):
    return "'" + s.replace("'", "'\\''") + "'"


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--json":
        data = load()
        out = {k: ["".join(c for c in s if c.isprintable()) for s in data[k]]
               for k in ("shell_errors", "not_found", "jackout")}
        os.makedirs(os.path.dirname(os.path.abspath(sys.argv[2])), exist_ok=True)
        with open(sys.argv[2], "w", encoding="utf-8") as f:
            json.dump(out, f)
        return
    if sys.argv[1:] != ["--zsh"]:
        sys.exit(__doc__)
    lines = load()
    for name, key in (("_cyber_err_lines", "shell_errors"), ("_cyber_cnf_lines", "not_found"),
                      ("_cyber_jackout_lines", "jackout")):
        print("%s=(%s)" % (name, " ".join(zsh_quote("".join(c for c in s if c.isprintable())) for s in lines[key])))


if __name__ == "__main__":
    main()
