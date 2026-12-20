#!/usr/bin/env python3
"""Background line art for iTerm, in the spirit of a game's menu / loading screens.

Original abstract designs: thin lines, bars, brackets and hatching, drawn at 25%
strength over the window color, kept mostly to the edges so text stays clear.

  python3 make_backdrop.py            # writes backdrop-a/b/c.png and preview-a/b/c.png
Stdlib only.
"""
import os
import random
import struct
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 2560, 1600
BG = (0x0B, 0x0B, 0x10)
OPACITY = 0.25  # was 0.20; raised 5 points (2026-12-20)


def mix(c, a=OPACITY, base=BG):
    return tuple(round(base[i] * (1 - a) + c[i] * a) for i in range(3))


def set_strength(k):
    """k=1: colors as they look on screen (25%). iTerm's Blend 0.5 halves the image,
    so the file iTerm loads is drawn with k=2."""
    global RED, DEEP, CYAN, YEL
    RED = mix((0xC5, 0x00, 0x3C), OPACITY * k)
    DEEP = mix((0x88, 0x04, 0x25), 0.40 * k)  # deep red is dark already: a bit stronger to show
    CYAN = mix((0x55, 0xEA, 0xD4), OPACITY * k)
    YEL = mix((0xF3, 0xE6, 0x00), 0.17 * k)  # tiny yellow accents, never near text


set_strength(1)


class Img:
    def __init__(self, w=W, h=H, bg=BG):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0, x1 = max(0, min(x0, x1)), min(self.w, max(x0, x1))
        y0, y1 = max(0, min(y0, y1)), min(self.h, max(y0, y1))
        row = bytes(c) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x0, x1, y, c, t=2):
        self.rect(x0, y, x1, y + t, c)

    def vline(self, x, y0, y1, c, t=2):
        self.rect(x, y0, x + t, y1, c)

    def line(self, x0, y0, x1, y1, c, t=2):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(n + 1):
            x = round(x0 + (x1 - x0) * k / n)
            y = round(y0 + (y1 - y0) * k / n)
            self.rect(x, y, x + t, y + t, c)

    def hatch(self, x0, y0, x1, y1, c, gap=14, t=2):
        """45° stripes clipped to a box."""
        for s in range(x0 - (y1 - y0), x1, gap):
            for k in range(y1 - y0):
                x, y = s + k, y1 - k
                if x0 <= x < x1:
                    self.rect(x, y, x + t, y + 1, c)

    def save(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * self.w * 3:(y + 1) * self.w * 3]) for y in range(self.h))

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
        with open(path, "wb") as f:
            f.write(png)


def bracket(im, x, y, size, c, dx=1, dy=1, t=3):
    """Corner bracket opening toward (dx, dy)."""
    im.hline(x, x + dx * size, y, c, t)
    im.vline(x, y, y + dy * size, c, t)


def chamfer_frame(im, m, cut, c, t=2):
    """Frame inset by m with 45° cut corners (top-left and bottom-right)."""
    l, r, tp, b = m, im.w - m, m, im.h - m
    im.hline(l + cut, r, tp, c, t)
    im.vline(r - t, tp, b - cut, c, t)
    im.line(r - t, b - cut, r - cut, b - t, c, t)
    im.hline(l, r - cut, b - t, c, t)
    im.vline(l, tp + cut, b, c, t)
    im.line(l, tp + cut, l + cut, tp, c, t)


def ticks(im, x0, x1, y, step, c, long_every=5):
    for i, x in enumerate(range(x0, x1, step)):
        im.vline(x, y, y + (16 if i % long_every == 0 else 8), c, 2)


def bars(im, x, y, widths, c, h=10, gap=8):
    for w in widths:
        im.rect(x, y, x + w, y + h, c)
        x += w + gap


def barcode(im, x, y, n, h, c, rnd):
    for _ in range(n):
        w = rnd.choice((2, 2, 4, 6))
        im.rect(x, y, x + w, y + h, c)
        x += w + rnd.choice((3, 4, 6))


# ---- option A: angular frame ----------------------------------------------------
def option_a():
    rnd = random.Random(1)
    im = Img()
    chamfer_frame(im, 40, 120, RED)
    chamfer_frame(im, 58, 90, DEEP, 1)
    bracket(im, 90, 90, 60, CYAN)
    bracket(im, im.w - 90, im.h - 90, 60, CYAN, -1, -1)
    ticks(im, 300, 900, 46, 20, RED)
    ticks(im, im.w - 900, im.w - 300, im.h - 62, 20, RED)
    bars(im, im.w - 520, 80, (120, 40, 40, 200), RED)
    bars(im, im.w - 520, 100, (60, 260), DEEP, h=4)
    barcode(im, 110, im.h - 140, 40, 30, CYAN, rnd)
    im.hatch(im.w - 420, im.h - 220, im.w - 120, im.h - 120, DEEP, gap=16)
    im.rect(im.w - 140, 150, im.w - 120, 170, YEL)
    return im


# ---- tiny pixel font for labels (3x5) ----------------------------------------------
MINI = {
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110",
    "E": "111100110100111", "F": "111100110100100", "H": "101101111101101", "I": "111010010010111",
    "J": "001001001101010", "K": "101101110101101", "L": "100100100100111", "M": "101111111101101",
    "N": "110101101101101", "O": "010101101101010", "P": "110101110100100", "R": "110101110101101",
    "S": "011100010001110", "T": "111010010010010", "U": "101101101101111", "X": "101101010101101",
    "Y": "101101010010010", "0": "111101101101111", "1": "010110010010111", "2": "110001010100111",
    "3": "110001010001110", "4": "101101111001001", "5": "111100110001110", "6": "011100111101111",
    "7": "111001010010010", "8": "111101111101111", "9": "111101111001110", "/": "001001010100100",
    ".": "000000000000010", ":": "000010000010000", "%": "101001010100101", "-": "000000111000000",
    "_": "000000000000111", "#": "101111101111101", ">": "100010001010100", " ": "000000000000000",
}


def label(im, x, y, text, c, s=3):
    """Pixel text, s pixels per dot; returns the x after the text."""
    for ch in text.upper():
        bits = MINI.get(ch, MINI[" "])
        for i, b in enumerate(bits):
            if b == "1":
                im.rect(x + (i % 3) * s, y + (i // 3) * s, x + (i % 3) * s + s, y + (i // 3) * s + s, c)
        x += 4 * s
    return x


def segments(im, x, y, n, filled, c_on, c_off, w=22, h=10, gap=5):
    for i in range(n):
        im.rect(x, y, x + w, y + h, c_on if i < filled else c_off)
        x += w + gap


def crosshair(im, x, y, c, r=10):
    im.hline(x - r, x - 3, y, c, 2)
    im.hline(x + 4, x + r + 1, y, c, 2)
    im.vline(x, y - r, y - 3, c, 2)
    im.vline(x, y + 4, y + r + 1, c, 2)


# ---- option B: data lines -----------------------------------------------------------
def option_b():
    rnd = random.Random(2)
    im = Img()
    W_, H_ = im.w, im.h
    # long thin lines entering from the right edge at uneven heights, each with a tag
    tags = ("0X7F3A", "LINK 99%", "SEC.04", "NODE 12", "0X2077", "TRACE OK", "BUF 64K", "PING 07")
    for y, tag in zip((120, 150, 420, 436, 980, 1300, 1316, 1500), tags):
        x0 = rnd.randint(int(W_ * 0.62), int(W_ * 0.8))
        col = RED if rnd.random() < 0.6 else DEEP
        im.hline(x0, W_, y, col, 2)
        im.rect(x0 - 40, y - 4, x0 - 10, y + 6, CYAN if rnd.random() < 0.4 else RED)
        if rnd.random() < 0.7:
            label(im, x0 + 30, y - 22, tag, col if col is RED else RED, 3)
    # left rail with numbered nodes
    im.vline(70, 0, H_, DEEP, 2)
    for k, y in enumerate(range(160, H_, 220)):
        im.rect(62, y, 80, y + 18, RED)
        im.hline(80, 112, y + 8, RED, 2)
        label(im, 30, y + 26, "%02d" % (k + 1), DEEP, 2)
    # dot grid top-right, framed by corner brackets, with a header label
    gx0, gy0, gx1, gy1 = W_ - 420, 200, W_ - 120, 360
    for gy in range(gy0, gy1, 16):
        for gx in range(gx0, gx1, 16):
            im.rect(gx, gy, gx + 3, gy + 3, CYAN)
    for (bx, by, dx, dy) in ((gx0 - 20, gy0 - 20, 1, 1), (gx1 + 14, gy0 - 20, -1, 1),
                             (gx0 - 20, gy1 + 14, 1, -1), (gx1 + 14, gy1 + 14, -1, -1)):
        bracket(im, bx, by, 26, CYAN, dx, dy, 2)
    label(im, gx0 - 20, gy0 - 52, "NET//SUBNET 07", CYAN, 3)
    crosshair(im, gx0 + 176, gy0 + 64, RED)
    # signal bar under the grid
    segments(im, gx0, gy1 + 40, 11, 8, RED, DEEP)
    # glitch bars on the right edge
    for _ in range(5):
        y = rnd.randint(560, 900)
        x = W_ - rnd.randint(60, 340)
        im.rect(x, y, x + rnd.randint(40, 200), y + rnd.choice((3, 5, 8)), rnd.choice((RED, DEEP, CYAN)))
    # bottom-left hatch block with a frame tag
    im.hatch(100, H_ - 260, 520, H_ - 160, DEEP, gap=14)
    label(im, 100, H_ - 130, "SYS.NC-2077 // JACKED IN", RED, 3)
    # bottom-right barcode, segmented bar and a status line
    barcode(im, W_ - 600, H_ - 120, 50, 24, RED, rnd)
    label(im, W_ - 600, H_ - 160, "ID 0451-77 > OK", DEEP, 3)
    im.rect(W_ - 130, H_ - 200, W_ - 110, H_ - 180, YEL)
    crosshair(im, W_ - 160, H_ - 300, CYAN)
    return im


# ---- option C: big slashes -------------------------------------------------------
def option_c():
    rnd = random.Random(3)
    im = Img()
    # parallel diagonals across the bottom-right corner
    for k, c in zip(range(6), (RED, RED, DEEP, RED, DEEP, CYAN)):
        off = 900 + k * 70
        im.line(im.w - off, im.h, im.w, im.h - off, c, 3 if k % 3 == 0 else 2)
    # a thinner pair across the top-left corner
    for k in range(2):
        off = 380 + k * 40
        im.line(0, off, off, 0, DEEP, 2)
    # glitch bars
    for _ in range(6):
        y = rnd.randint(60, im.h - 60)
        x = rnd.choice((rnd.randint(0, 300), rnd.randint(im.w - 700, im.w - 200)))
        im.rect(x, y, x + rnd.randint(80, 320), y + rnd.choice((4, 6, 10)), rnd.choice((RED, DEEP, CYAN)))
    bracket(im, 60, im.h - 60, 80, RED, 1, -1)
    bracket(im, im.w - 60, 60, 80, RED, -1, 1)
    barcode(im, 120, 60, 30, 20, CYAN, rnd)
    im.rect(im.w - 110, 160, im.w - 90, 180, YEL)
    return im


# ---- vertical-only designs (task 4) ---------------------------------------------------
# Text scrolls up and down. Anything at a fixed height (a tick, a label, a horizontal line)
# is a mark the eye watches the text slide past. These designs only use full-height lines
# and side glows, so every height looks the same and scrolling has nothing to slide past.
# The four corner brackets act like the window frame. Shown with "stretch", so they are never cropped.

def glow(im, x0, x1, c, strength):
    """Full-height soft glow: strongest at x1, fading to nothing at x0."""
    n = abs(x1 - x0)
    step = 1 if x1 > x0 else -1
    for i, x in enumerate(range(x0, x1, step)):
        t = (i / n) ** 2.2 * strength
        col = tuple(round(BG[j] * (1 - t) + c[j] * t) for j in range(3))
        im.vline(x, 0, im.h, col, 1)


def corners(im, c, m=36, size=70, t=3):
    bracket(im, m, m, size, c, 1, 1, t)
    bracket(im, im.w - m - t, m, size, c, -1, 1, t)
    bracket(im, m, im.h - m - t, size, c, 1, -1, t)
    bracket(im, im.w - m - t, im.h - m - t, size, c, -1, -1, t)


def option_v1():
    """Left rail + right line cluster + right-edge cyan glow."""
    im = Img()
    W_ = im.w
    glow(im, W_ - 260, W_, CYAN, 0.55)
    im.vline(70, 0, im.h, DEEP, 3)          # the old rail, now unbroken
    im.vline(84, 0, im.h, DEEP, 2)
    for x, c, t in ((W_ - 470, DEEP, 3), (W_ - 452, RED, 2), (W_ - 300, DEEP, 2),
                    (W_ - 150, CYAN, 3), (W_ - 140, CYAN, 2)):
        im.vline(x, 0, im.h, c, t)
    corners(im, CYAN)
    return im


def option_v2():
    """Framed: both sides get a rail pair and a glow (red left, cyan right), plus a thin yellow line."""
    im = Img()
    W_ = im.w
    glow(im, 220, 0, RED, 0.45)
    glow(im, W_ - 260, W_, CYAN, 0.55)
    for x, c, t in ((70, DEEP, 3), (84, DEEP, 2), (104, RED, 2)):
        im.vline(x, 0, im.h, c, t)
    for x, c, t in ((W_ - 470, DEEP, 3), (W_ - 452, RED, 2), (W_ - 330, YEL, 2),
                    (W_ - 150, CYAN, 3), (W_ - 140, CYAN, 2)):
        im.vline(x, 0, im.h, c, t)
    corners(im, RED)
    corners(im, CYAN, m=50, size=40, t=2)
    return im


def preview(im):
    """Same image with grey blocks standing in for terminal text, to judge readability."""
    rnd = random.Random(7)
    p = Img()
    p.px[:] = im.px
    text = (0xD6, 0xE2, 0xE8)
    dim = (0x4A, 0x4E, 0x5C)
    cyan = (0x55, 0xEA, 0xD4)
    y = 130
    while y < p.h - 160:
        x = 140
        for _ in range(rnd.randint(1, 9)):
            w = rnd.randint(3, 12) * 18
            if x + w > p.w - 200:
                break
            p.rect(x, y, x + w, y + 22, rnd.choice((text, text, text, dim, cyan)))
            x += w + 18
        y += 44 if rnd.random() < 0.85 else 88
    return p


DESIGNS = {"a": option_a, "b": option_b, "c": option_c, "v1": option_v1, "v2": option_v2}

if __name__ == "__main__":
    import sys
    for name in (sys.argv[1:] or ("a", "b", "c")):  # v1 / v2 only when named (previews in archive/iterm)
        fn = DESIGNS[name]
        set_strength(2)
        fn().save(os.path.join(HERE, "backdrop-%s.png" % name))
        set_strength(1)
        preview(fn()).save(os.path.join(HERE, "preview-%s.png" % name))
        print("wrote backdrop-%s.png and preview-%s.png" % (name, name))
