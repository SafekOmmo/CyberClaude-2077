#!/usr/bin/env python3
"""Once a day, in the background: is a newer CyberClaude out on GitHub?

Reads the VERSION file of the GitHub repo this copy was cloned from (one small request,
nothing sent but the address) and keeps the answer in ~/.cache/cyberclaude/latest for
welcome.py. Copies that weren't cloned from GitHub are never checked.
Switch: cyber off update.check
"""
import os
import re
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "cyberclaude", "latest")
DAY = 24 * 3600
VERSION_RE = re.compile(r"\d+(\.\d+){0,3}")


def as_tuple(v):
    return tuple(int(x) for x in v.split(".")) if v and VERSION_RE.fullmatch(v) else ()


def local_version():
    try:
        with open(os.path.join(ROOT, "VERSION")) as f:
            return f.read().strip()
    except OSError:
        return ""


def newer():
    """The newer version the last check found, or ''."""
    try:
        with open(CACHE) as f:
            latest = f.read().strip()
    except OSError:
        return ""
    return latest if as_tuple(latest) > as_tuple(local_version()) > () else ""


def origin():
    try:
        url = subprocess.run(["git", "-C", ROOT, "remote", "get-url", "origin"],
                             capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.fullmatch(r"(?:https://github\.com/|git@github\.com:)([\w.-]+)/([\w.-]+?)(?:\.git)?/?", url)
    return m.groups() if m else None


def check():
    try:
        if time.time() - os.path.getmtime(CACHE) < DAY:
            return
    except OSError:
        pass
    repo = origin()
    if not repo:
        return
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    found = ""
    try:
        url = "https://raw.githubusercontent.com/%s/%s/HEAD/VERSION" % repo
        req = urllib.request.Request(url, headers={"User-Agent": "cyberclaude-update-check"})
        with urllib.request.urlopen(req, timeout=5) as r:
            text = r.read(64).decode("ascii", "replace").strip()
        found = text if VERSION_RE.fullmatch(text) else ""
    except Exception:
        pass  # offline or GitHub unreachable: try again tomorrow
    with open(CACHE, "w") as f:
        f.write(found + "\n")


if __name__ == "__main__":
    if sys.argv[1:] == ["--newer"]:
        print(newer())
    else:
        check()
