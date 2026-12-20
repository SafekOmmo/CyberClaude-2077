#!/usr/bin/env python3
"""Make "CyberClaude" iTerm's default profile, so every new window uses it.

iTerm keeps its settings in memory and writes them back when it quits, so this waits for
iTerm to quit, changes the one setting, then opens iTerm again. Your iTerm settings file
is copied to ~/.config/cyberclaude/before/ first (uninstall.sh puts the old default back).

  python3 make_default.py          # wait for iTerm to quit (install.sh runs it detached)
  python3 make_default.py --now    # change it now (only when iTerm is closed)
  python3 make_default.py --undo   # back to the default you had before (when iTerm is closed)
"""
import os
import plistlib
import shutil
import subprocess
import sys
import time

GUID = "C7B2E077-2077-4C0D-9E77-0C1B2E077000"  # the CyberClaude profile (make_theme.py)
PREFS = os.path.expanduser("~/Library/Preferences/com.googlecode.iterm2.plist")
BEFORE = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "cyberclaude", "before")
SAVED = os.path.join(BEFORE, "iterm-default-profile.txt")


def iterm_running():
    return subprocess.run(["pgrep", "-x", "iTerm2"], capture_output=True).returncode == 0


def read():
    raw = subprocess.run(["defaults", "export", "com.googlecode.iterm2", "-"], capture_output=True, check=True).stdout
    return plistlib.loads(raw)


def write(prefs):
    tmp = os.path.join(BEFORE, "iterm.new.plist")
    with open(tmp, "wb") as f:
        plistlib.dump(prefs, f, fmt=plistlib.FMT_BINARY)
    subprocess.run(["defaults", "import", "com.googlecode.iterm2", tmp], check=True)
    os.remove(tmp)


def make_default():
    os.makedirs(BEFORE, exist_ok=True)
    if os.path.exists(PREFS) and not os.path.exists(os.path.join(BEFORE, "iterm2.plist")):
        shutil.copy2(PREFS, os.path.join(BEFORE, "iterm2.plist"))
    prefs = read()
    old = prefs.get("Default Bookmark Guid", "")
    if old != GUID and not os.path.exists(SAVED):
        with open(SAVED, "w") as f:
            f.write(old)
    prefs["Default Bookmark Guid"] = GUID
    write(prefs)


def undo():
    if not os.path.exists(SAVED):
        return
    prefs = read()
    if prefs.get("Default Bookmark Guid") == GUID:
        with open(SAVED) as f:
            old = f.read().strip()
        if old:
            prefs["Default Bookmark Guid"] = old
        else:
            prefs.pop("Default Bookmark Guid", None)
        write(prefs)
    os.remove(SAVED)


def main():
    if "--undo" in sys.argv or "--now" in sys.argv:
        if iterm_running():
            raise SystemExit("Quit iTerm first (Cmd+Q), then run this again.")
        undo() if "--undo" in sys.argv else make_default()
        return
    os.setsid()  # survive iTerm (and the shell that started this) closing
    deadline = time.time() + 6 * 3600
    while iterm_running():
        if time.time() > deadline:
            return
        time.sleep(1)
    time.sleep(2)  # let iTerm finish saving its settings
    make_default()
    subprocess.run(["open", "-a", "iTerm"])


if __name__ == "__main__":
    main()
