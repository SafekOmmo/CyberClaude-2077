#!/usr/bin/env python3
"""One line when a new terminal window opens, plus where the settings are.

The line is random, or time-aware 60% of the time when one fits the hour (late night,
early morning, Monday morning, Friday afternoon, weekends): same rules as the Claude
start screen. Lines live in claude/plugin/cyberclaude/hooks/lines.ts.

Switches (cyber): welcome = on/off, welcome.timed = on/off, welcome.hint = on/off.
"""
import os
import random
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lines  # noqa: E402

YELLOW, RED, CYAN, GREY, DIM, RESET = (
    "\x1b[38;2;243;230;0m", "\x1b[38;2;197;0;60m", "\x1b[38;2;85;234;212m",
    "\x1b[38;2;122;127;144m", "\x1b[38;2;74;78;92m", "\x1b[0m")


def timed_set(now):
    """Same rules as timedSet in the Claude mod (hooks/pick.ts)."""
    h, day = now.hour, now.weekday()  # Monday = 0
    if h < 5:
        return "late_night"
    if h < 8:
        return "early"
    if day == 0 and h < 12:
        return "monday"
    if day == 4 and h >= 15:
        return "friday"
    if day >= 5:
        return "weekend"
    return None


def pick_line(now, timed=True):
    data = lines.load()
    choice = timed_set(now) if timed else None
    pool = data["timed"].get(choice) if choice else None
    if not (isinstance(pool, list) and pool and random.random() < 0.6):
        pool = [data["slogan"]] + data["welcome"]
    return random.choice(pool).replace("{time}", now.strftime("%H:%M"))


def main():
    if not sys.stdout.isatty():
        return
    now = datetime.now()
    line = pick_line(now, os.environ.get("CYBER_WELCOME_TIMED", "on") != "off")
    print("%s▚%s %s%s%s  %s%s%s" % (YELLOW, RESET, GREY, line, RESET, DIM, now.strftime("%H:%M"), RESET))
    if os.environ.get("CYBER_WELCOME_HINT", "on") != "off":
        print("%s  type %scyber%s%s for settings%s" % (DIM, CYAN, RESET, DIM, RESET))


if __name__ == "__main__":
    main()
