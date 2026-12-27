#!/usr/bin/env python3
"""`rain`: a CyberClaude digital-rain screensaver. Any key stops it.

Red and cyan streams of glyphs fall down the window; now and then a line glitches.
Runs on the alternate screen, so your scrollback comes back untouched.
Stdlib only.
"""
import os
import random
import shutil
import signal
import sys
import time

WINDOWS = os.name == "nt"
if WINDOWS:
    import msvcrt
else:
    import select
    import termios
    import tty

GLYPHS = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ0123456789<>/{}[]#$%&*+=:;"

# (head, near trail, mid trail, far trail) per stream color
RED = ("\x1b[1;38;2;255;120;140m", "\x1b[38;2;255;59;92m", "\x1b[38;2;197;0;60m", "\x1b[38;2;136;4;37m")
CYAN = ("\x1b[1;38;2;220;255;250m", "\x1b[38;2;143;245;230m", "\x1b[38;2;85;234;212m", "\x1b[38;2;42;143;132m")
FPS = 24


class Drop:
    def __init__(self, x, rows, start_above=True):
        self.x = x
        self.rows = rows
        self.reset(start_above)

    def reset(self, start_above=True):
        self.y = -random.randint(0, self.rows) if start_above else random.randint(0, self.rows)
        self.speed = random.choice((1, 1, 1, 2))  # rows per tick
        self.length = random.randint(6, max(8, self.rows // 2))
        self.pal = CYAN if random.random() < 0.28 else RED
        self.wait = random.randint(0, 2)  # ticks between moves (varies speed)
        self.tick = 0


def main():
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        print("rain needs a terminal window.")
        return
    out = sys.stdout
    fd = sys.stdin.fileno()
    saved = None if WINDOWS else termios.tcgetattr(fd)
    size = {"changed": True}
    if not WINDOWS:  # Windows has no resize signal: the loop looks at the size itself
        signal.signal(signal.SIGWINCH, lambda *_: size.update(changed=True))

    def key_pressed():
        """Wait one frame; True when a key was pressed."""
        if WINDOWS:
            time.sleep(1 / FPS)
            hit = msvcrt.kbhit()
            while msvcrt.kbhit():
                msvcrt.getwch()
            return hit
        r, _, _ = select.select([fd], [], [], 1 / FPS)
        if r:
            os.read(fd, 64)
        return bool(r)

    def put(y, x, code, ch):
        if 0 <= y < rows and 0 <= x < cols - 1:
            buf.append("\x1b[%d;%dH%s%s" % (y + 1, x + 1, code, ch))

    try:
        if not WINDOWS:
            tty.setcbreak(fd)
        out.write("\x1b[?1049h\x1b[?25l\x1b[2J")
        drops, cols, rows = [], 0, 0
        started = time.time()
        while True:
            if WINDOWS and (cols, rows) != tuple(shutil.get_terminal_size((100, 30))):
                size["changed"] = True
            if size["changed"]:
                size["changed"] = False
                cols, rows = shutil.get_terminal_size((100, 30))
                out.write("\x1b[0m\x1b[2J")
                drops = [Drop(x, rows, start_above=False) for x in range(0, cols - 1, 2)]
            buf = []
            for d in drops:
                d.tick += 1
                if d.tick <= d.wait:
                    continue
                d.tick = 0
                for _ in range(d.speed):
                    d.y += 1
                    y = d.y
                    put(y, d.x, d.pal[0], random.choice(GLYPHS))
                    put(y - 1, d.x, d.pal[1], random.choice(GLYPHS))
                    put(y - 3, d.x, d.pal[2], random.choice(GLYPHS))
                    put(y - d.length // 2, d.x, d.pal[3], random.choice(GLYPHS))
                    put(y - d.length, d.x, "\x1b[0m", " ")
                    if y - d.length > rows:
                        d.reset()
                # flicker: a random glyph in the trail changes
                if random.random() < 0.3:
                    put(d.y - random.randint(2, max(2, d.length - 1)), d.x, d.pal[2], random.choice(GLYPHS))
            # rare glitch: one row smears sideways for a frame
            if random.random() < 0.02:
                gy = random.randint(0, rows - 1)
                gx = random.randint(0, max(0, cols - 20))
                put(gy, gx, "\x1b[38;2;243;230;0m", "▚" * random.randint(3, 12))
            # hint for the first seconds
            if time.time() - started < 3:
                hint = " press any key to jack out "
                put(rows - 1, max(0, (cols - len(hint)) // 2), "\x1b[0;38;2;122;127;144;48;2;11;11;16m", hint)
            elif time.time() - started < 3.2:
                put(rows - 1, 0, "\x1b[0m", " " * (cols - 1))
            out.write("".join(buf))
            out.flush()
            if key_pressed():
                break
    except KeyboardInterrupt:
        pass
    finally:
        out.write("\x1b[0m\x1b[2J\x1b[?25h\x1b[?1049l")
        out.flush()
        if not WINDOWS:
            termios.tcsetattr(fd, termios.TCSADRAIN, saved)


if __name__ == "__main__":
    main()
