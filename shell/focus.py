#!/usr/bin/env python3
"""Exit 0 when a Mac Focus mode (Do Not Disturb, Work, Sleep...) is switched on, else 1.

macOS keeps this in ~/Library/DoNotDisturb, which it only lets apps with Full Disk Access
read. Without that, this can't tell and answers "not on" (quiet.hours still works).
"""
import json
import os
import sys

PATH = os.path.expanduser("~/Library/DoNotDisturb/DB/Assertions.json")


def focus_on():
    try:
        with open(PATH) as f:
            data = json.load(f)
    except (OSError, ValueError):
        return False
    for entry in data.get("data", []) if isinstance(data, dict) else []:
        if isinstance(entry, dict) and entry.get("storeAssertionRecords"):
            return True
    return False


if __name__ == "__main__":
    sys.exit(0 if focus_on() else 1)
