#!/usr/bin/env python3
"""The iTerm background line art: design a, b, c, or off (faint scanlines).

  python3 backdrop.py a|b|c|off   # use that design (`cyber set backdrop c` does this too)
  python3 backdrop.py status      # which one is on
  python3 backdrop.py preview     # open the previews of a, b and c

The choice is the `backdrop` setting in ~/.config/cyberclaude/settings.conf. It is written
into the "CyberClaude" iTerm profile, which iTerm picks up at once.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROFILE = os.path.join(HERE, "CyberClaude.json")
DYNAMIC = os.path.expanduser("~/Library/Application Support/iTerm2/DynamicProfiles/CyberClaude.json")
CONF = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "cyberclaude", "settings.conf")
OPTIONS = ("a", "b", "c")
DEFAULT = "b"


def current():
    """The `backdrop` setting (b when there is none yet)."""
    try:
        with open(CONF) as f:
            for raw in f:
                line = raw.split("#", 1)[0]
                if "=" in line and line.split("=", 1)[0].strip() == "backdrop":
                    v = line.split("=", 1)[1].strip()
                    return v if v in OPTIONS else "off"
    except OSError:
        pass
    return DEFAULT


def background_keys(choice):
    """The profile keys for a choice (shared with make_theme.py)."""
    if choice in OPTIONS:
        return {
            "Background Image Location": os.path.join(HERE, "backdrop-%s.png" % choice),
            "Background Image Mode": 2,  # scale to fill the window
            "Background Image Is Tiled": False,
            "Blend": 0.5,
        }
    return {
        "Background Image Location": os.path.join(HERE, "scanlines.png"),
        "Background Image Mode": 1,  # tile
        "Background Image Is Tiled": True,
        "Blend": 0.5,
    }


def apply(choice):
    if choice in OPTIONS and not os.path.exists(os.path.join(HERE, "backdrop-%s.png" % choice)):
        subprocess.run([sys.executable, os.path.join(HERE, "make_backdrop.py"), choice], check=True)
    if not os.path.exists(PROFILE):
        subprocess.run([sys.executable, os.path.join(HERE, "make_theme.py")], check=True, capture_output=True)
    with open(PROFILE) as f:
        data = json.load(f)
    data["Profiles"][0].update(background_keys(choice))
    with open(PROFILE, "w") as f:
        json.dump(data, f, indent=2)
    if os.path.isdir(os.path.dirname(DYNAMIC)):
        with open(PROFILE) as src, open(DYNAMIC, "w") as dst:
            dst.write(src.read())
    print("Background: %s (iTerm updates the CyberClaude profile right away)."
          % ("design " + choice.upper() if choice in OPTIONS else "off, faint scanlines"))


def main():
    arg = (sys.argv[1] if len(sys.argv) > 1 else "status").lower()
    if arg == "status":
        c = current()
        print("background: %s" % (c.upper() if c in OPTIONS else "off"))
    elif arg == "preview":
        subprocess.run(["open"] + [os.path.join(HERE, "preview-%s.png" % o) for o in OPTIONS])
    elif arg in OPTIONS or arg == "off":
        apply(arg)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
