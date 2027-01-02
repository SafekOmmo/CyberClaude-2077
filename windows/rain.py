#!/usr/bin/env python3
"""`cyber rain` on Windows: the digital-rain screensaver at 60 frames a second. Any key stops it.

The Mac version (shell/rain.py) moves streams once every few ticks. Here every stream has its own
speed in rows per second and moves by the clock, its trail fades through many shades, and each frame
goes out in one piece, so it stays even when the terminal is busy. Stdlib only.
"""
import msvcrt
import random
import shutil
import sys
import time

GLYPHS = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ0123456789<>/{}[]#$%&*+=:;"
FPS = 60
SHADES = 10
HINT = " press any key to jack out "
HINT_COLOR = "\x1b[0;38;2;122;127;144;48;2;11;11;16m"


def ramp(*stops):
    """SHADES colors that blend from the first stop to the last."""
    out = []
    for i in range(SHADES):
        at = i / (SHADES - 1) * (len(stops) - 1)
        k = min(int(at), len(stops) - 2)
        a, b, t = stops[k], stops[k + 1], at - k
        out.append("\x1b[0;38;2;%d;%d;%dm" % tuple(round(x + (y - x) * t) for x, y in zip(a, b)))
    return out


# (head, trail from bright to nearly the background)
RED = ("\x1b[0;1;38;2;255;170;182m", ramp((255, 59, 92), (197, 0, 60), (136, 4, 37), (32, 9, 18)))
CYAN = ("\x1b[0;1;38;2;220;255;250m", ramp((143, 245, 230), (85, 234, 212), (42, 143, 132), (12, 30, 32)))


class Stream:
    def __init__(self, x, rows, anywhere):
        self.x = x
        self.restart(rows, anywhere)

    def restart(self, rows, anywhere=False):
        self.y = random.uniform(0, rows) if anywhere else -random.uniform(1, rows * 0.6)
        self.row = int(self.y // 1)
        self.speed = random.uniform(9, 32)  # rows per second
        self.length = random.randint(8, max(10, int(rows * 0.7)))
        self.head, self.trail = CYAN if random.random() < 0.28 else RED
        # the rows behind the head where the color changes: only those are drawn again when it moves
        self.steps = {}
        for i, color in enumerate(self.trail):
            self.steps[max(1, round(i * self.length / SHADES))] = color


def main():
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        print("rain needs a terminal window.")
        return
    raw = sys.stdout.buffer
    cells = {}    # (row, column) -> (color, glyph) as it is on screen
    buf = []
    cols = rows = 0

    def put(row, col, color, glyph):
        if 0 <= row < rows and 0 <= col < cols - 1:
            cells[row, col] = (color, glyph)
            buf.append("\x1b[%d;%dH%s%s" % (row + 1, col + 1, color, glyph))

    def recolor(row, col, color):
        cell = cells.get((row, col))
        if cell:
            put(row, col, color, cell[1])

    def restore(row, first, width):
        """Draw what the rain had there again, after something was shown on top of it."""
        for col in range(first, first + width):
            if 0 <= row < rows and 0 <= col < cols - 1:
                color, glyph = cells.get((row, col), ("\x1b[0m", " "))
                buf.append("\x1b[%d;%dH%s%s" % (row + 1, col + 1, color, glyph))

    def send(text):
        # 2026: the terminal shows the frame when it's complete, so it never tears
        raw.write(("\x1b[?2026h" + text + "\x1b[?2026l").encode("utf-8", "replace"))
        raw.flush()

    try:
        send("\x1b[?1049h\x1b[?25l\x1b[2J")
        streams, glitches = [], []
        started = last = due = time.perf_counter()
        frame, hint = 0, True
        while True:
            now = time.perf_counter()
            passed, last = min(now - last, 0.1), now   # after a hiccup: carry on, don't jump
            if frame % 15 == 0:
                size = tuple(shutil.get_terminal_size((100, 30)))
                if size != (cols, rows):
                    cols, rows = size
                    cells.clear()
                    glitches.clear()
                    buf.append("\x1b[0m\x1b[2J")
                    streams = [Stream(x, rows, True) for x in range(0, cols - 1, 2)]
            frame += 1

            for s in streams:
                s.y += s.speed * passed
                while s.row < int(s.y // 1):
                    s.row += 1
                    put(s.row, s.x, s.head, random.choice(GLYPHS))
                    for back, color in s.steps.items():
                        recolor(s.row - back, s.x, color)
                    gone = s.row - s.length
                    if cells.pop((gone, s.x), None):
                        buf.append("\x1b[%d;%dH\x1b[0m " % (gone + 1, s.x + 1))
                    if gone >= rows:
                        s.restart(rows)
                        break
                if random.random() < 0.05:   # flicker: a glyph in the trail changes, its color stays
                    row = s.row - random.randint(1, s.length - 1)
                    if (row, s.x) in cells:
                        put(row, s.x, cells[row, s.x][0], random.choice(GLYPHS))

            if random.random() < 0.5 * passed:   # about every two seconds a short yellow glitch
                width = random.randint(3, 12)
                row, col = random.randrange(rows), random.randint(0, max(0, cols - 20))
                buf.append("\x1b[%d;%dH\x1b[0;38;2;243;230;0m%s" % (row + 1, col + 1, "▚" * min(width, cols - 1 - col)))
                glitches.append((now + 0.12, row, col, width))
            while glitches and glitches[0][0] <= now:
                restore(*glitches.pop(0)[1:])

            if hint:
                at = max(0, (cols - len(HINT)) // 2)
                hint = now - started < 3
                if hint:
                    buf.append("\x1b[%d;%dH%s%s" % (rows, at + 1, HINT_COLOR, HINT[:cols - 1]))
                else:
                    restore(rows - 1, at, len(HINT))

            if buf:
                send("".join(buf))
                buf.clear()
            if msvcrt.kbhit():
                while msvcrt.kbhit():
                    msvcrt.getwch()
                break
            due = max(due + 1 / FPS, time.perf_counter() - 1 / FPS)   # aim at a fixed rhythm, not sleep + work
            time.sleep(max(0.001, due - time.perf_counter()))
    except KeyboardInterrupt:
        pass
    finally:
        send("\x1b[0m\x1b[2J\x1b[?25h\x1b[?1049l")


if __name__ == "__main__":
    main()
