#!/usr/bin/env python3
"""Read CyberClaude's lines (claude/plugin/cyberclaude/hooks/lines.ts, plain JSON inside).

  import lines; lines.load()["welcome"]
  python3 lines.py --zsh    # zsh arrays for the shell's own lines (cached by cyber.zsh)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "claude", "plugin", "cyberclaude", "hooks", "lines.ts")
MARK = "\nexport const LINES = "


def load():
    with open(SRC, encoding="utf-8") as f:
        text = f.read()
    return json.loads(text[text.index(MARK) + len(MARK):])


def zsh_quote(s):
    return "'" + s.replace("'", "'\\''") + "'"


def main():
    if sys.argv[1:] != ["--zsh"]:
        sys.exit(__doc__)
    lines = load()
    for name, key in (("_cyber_err_lines", "shell_errors"), ("_cyber_cnf_lines", "not_found"),
                      ("_cyber_jackout_lines", "jackout")):
        print("%s=(%s)" % (name, " ".join(zsh_quote(s) for s in lines[key])))


if __name__ == "__main__":
    main()
