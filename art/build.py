#!/usr/bin/env python3
"""CYBERCLAUDE pixel art — source of truth (pixel-art-studio workflow).

  python3 build.py   (needs Pillow and the pixel-art-studio skill; dev only)

Writes claude.png / title_a.png / title_b.png (1x masters), *_x8.png display copies,
and pixels.json (every pixel as hex or null) that the terminal banner renders with
half-block characters (1 cell = 2 stacked pixels).

Brief
- Claude street-merc, 50x32 px (16 terminal rows). No visor, no antenna.
  Hair: one big voluminous crest, wild tips; sides trimmed short with a shaved line
  cut into the trim. Jacket: yellow only, light white trim (main: one horizontal line
  through the middle). A neckpiece rises behind the head; its back glows light blue.
- One light, top-left. Hand-picked hue-shifted ramps. Selective outline.
- Title: ORIGINAL lettering inspired by the game's title style (studied from its cover):
  thin sharp brush-italic strokes with pointed tips, a long swash on the C, a hard cyan
  shadow, and a small widely spaced 2077 in a thin cyan box that the last letter's
  swash cuts across. Nothing traced.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.expanduser("~/.claude/skills/pixel-art-studio/scripts"))
from pixelstudio import Sprite  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- palette ----------------------------------------------------------------------
H = ["#241E28", "#3A3038", "#5A4A50", "#8C7476", "#C8AEA8"]   # hair, warm charcoal
S = ["#6E2A22", "#A4483A", "#D97757", "#EE9A72", "#FAC4A0"]   # Claude orange
J = ["#5C5410", "#A89A00", "#F3E600", "#FFF35A", "#FFFBB0"]   # jacket yellow
WH = ["#9AA6B2", "#D2DCE4", "#F2F6F8"]                        # light white trim
LB = ["#1E5A8C", "#2F86C8", "#57B4F0", "#9ADCFF", "#D6F4FF"]  # neckpiece glow, dark->light
C = ["#14635E", "#2A9F92", "#55EAD4", "#A8FFF0"]              # cyan
T = ["#12121E", "#22223A", "#34345A", "#50508A"]              # tee / sneakers
R = ["#5A0024", "#880425", "#C5003C", "#FF3B5C"]              # red (cyber eye, chip)
M = ["#3A3E4E", "#5E6478", "#8A90A2", "#C8CED8", "#EEF2F8"]   # soles
EYE = "#140C16"
BG = "#0B0B10"


def selout(s, dark, mid, x0, y0, x1, y1):
    """Selective outline on the current layer inside a box: border px facing
    down/right get `dark`; border px facing up/left get `mid` (light-side rule)."""
    pix = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if s.get(x, y) is None:
                continue
            down, right = s.get(x, y + 1) is None, s.get(x + 1, y) is None
            up, left = s.get(x, y - 1) is None, s.get(x - 1, y) is None
            if down or right:
                pix[(x, y)] = dark
            elif (up or left) and mid:
                pix[(x, y)] = mid
    for (x, y), c in pix.items():
        s.px(x, y, c)


# ---- Claude -------------------------------------------------------------------------
def claude():
    s = Sprite(50, 32)

    # neckpiece: a tall ribbed collar on the back of the jacket, standing up behind the
    # head; its back face glows with a light-blue gradient (light at the top)
    s.layer("neck")
    for y in range(11, 19):
        out = max(0, (15 - y))                           # top edge curves outward
        xl, xr = 6 - out // 2, 43 + out // 2
        g = LB[max(0, 4 - (y - 11) * 5 // 8)]
        s.rect(xl, y, xr, y, g)
        s.px(xl, y, J[2] if y > 11 else J[3]); s.px(xr, y, J[1])   # yellow shell rim
    for x in (8, 10, 40, 42):
        s.rect(x, 12, x, 18, LB[1], only="opaque")      # ribs
    s.rect(4, 11, 45, 11, J[3], only="opaque")

    # head: Claude's orange block
    s.layer("head")
    s.rect(11, 7, 38, 17, S[2])
    s.px(11, 7, None); s.px(38, 7, None)
    s.rect(12, 11, 30, 12, S[3])                         # lit upper-left of the face
    s.rect(13, 11, 17, 11, S[4])
    s.rect(36, 11, 38, 17, S[1])
    s.rect(11, 16, 38, 17, S[1])
    selout(s, S[0], S[2], 11, 7, 38, 17)
    # trimmed sides: short hair hugging the skull (stubble texture), a shaved line cut in
    for x0, x1 in ((11, 17), (32, 38)):
        s.rect(x0, 7, x1, 9, H[2])
        for y in range(7, 10):
            for x in range(x0, x1 + 1):
                if (x + y) % 2 == 0:
                    s.px(x, y, H[3] if x < 25 else H[1])
        s.rect(x0, 10, x1, 10, S[1])                     # skin just under the trim line
    s.px(11, 7, None); s.px(38, 7, None)
    s.line(11, 8, 14, 8, S[4])                           # shaved line, edge -> middle of trim
    s.line(35, 8, 38, 8, S[3])
    # eyes: tall dark bars, glint top-left; right eye is cyberware
    s.rect(17, 13, 18, 15, EYE); s.px(17, 13, M[4])
    s.rect(31, 13, 32, 15, EYE); s.px(31, 13, R[3]); s.px(32, 14, R[2]); s.px(33, 13, R[1])
    s.rect(14, 15, 15, 15, S[3]); s.rect(34, 15, 35, 15, S[2])

    # crest: ONE continuous voluminous mass (no separate locks): a big swept-back
    # shape with a wild, jagged top edge. Volume comes from broad shading only:
    # rim light on the up/left edges, a wide sheen patch upper-left, occlusion lower-right.
    s.layer("hair")
    crest = [(17, 10), (16, 7), (15, 5), (12, 2), (17, 3), (19, 0), (22, 2), (26, 0), (28, 2),
             (32, 0), (34, 2), (39, 1), (37, 3), (42, 4), (38, 6), (35, 8), (33, 10)]
    s.polygon(crest, H[2])
    s.polygon([(29, 10), (31, 6), (35, 4), (38, 5), (35, 8), (33, 10)], H[1], only="opaque")
    s.rect(17, 9, 33, 10, H[1], only="opaque")
    s.polygon([(17, 8), (17, 5), (20, 3), (25, 2), (29, 3), (24, 4), (20, 6), (19, 8)], H[3], only="opaque")
    selout(s, H[0], H[3], 0, 0, 49, 11)
    for y in range(0, 11):
        for x in range(0, 50):
            if s.get(x, y) is not None and s.get(x, y - 1) is None and x < 32:
                s.px(x, y, H[4])                         # rim light on the lit top edge
    s.rect(17, 10, 33, 10, H[0], only="opaque")

    # jacket: yellow only, light white trim. Arms out to the sides like classic Claude.
    # The white line runs horizontally across the body and turns into a vertical band
    # on each sleeve.
    s.layer("jacket")
    s.rect(5, 18, 44, 22, J[2])                          # shoulders + sleeves
    s.rect(10, 18, 39, 25, J[2])                         # body
    s.rect(5, 18, 18, 18, J[3]); s.rect(6, 18, 9, 18, J[4])
    s.rect(10, 23, 12, 24, J[3])
    s.rect(5, 22, 15, 22, J[1]); s.rect(34, 22, 44, 22, J[1])
    s.rect(37, 23, 39, 25, J[1]); s.rect(40, 18, 44, 19, J[1])
    s.rect(10, 25, 39, 25, J[1])
    s.rect(12, 18, 18, 19, J[3]); s.rect(31, 18, 37, 19, J[1])   # lapels in yellow
    s.line(12, 19, 18, 19, J[1]); s.line(31, 19, 37, 19, J[0])
    # tee underneath
    s.rect(19, 18, 30, 18, S[1])
    s.rect(20, 19, 29, 25, T[2]); s.rect(20, 19, 29, 19, T[1]); s.rect(28, 20, 29, 25, T[1])
    s.rect(21, 20, 22, 21, T[3])
    s.rect(24, 21, 25, 22, R[2]); s.px(24, 21, R[3])
    s.line(22, 23, 23, 23, C[1]); s.line(26, 23, 27, 23, C[1])
    s.rect(19, 19, 19, 25, J[1]); s.rect(30, 19, 30, 25, J[0])
    # white trim: horizontal across the body, vertical band on each sleeve (one line)
    s.line(7, 20, 18, 20, WH[2]); s.line(31, 20, 42, 20, WH[1])
    s.line(9, 21, 18, 21, WH[0]); s.line(31, 21, 41, 21, WH[0])
    s.line(7, 18, 7, 22, WH[2]); s.line(8, 18, 8, 19, WH[0]); s.line(8, 21, 8, 22, WH[0])
    s.line(42, 18, 42, 22, WH[1]); s.line(43, 18, 43, 22, WH[0])
    s.line(10, 22, 18, 22, J[1]); s.line(31, 22, 39, 22, J[1])
    s.line(13, 24, 16, 24, J[1]); s.line(33, 24, 36, 24, J[0])  # pocket flaps
    selout(s, J[0], None, 5, 18, 44, 25)
    s.rect(2, 18, 4, 22, J[1]); s.rect(2, 18, 4, 18, J[2]); s.rect(45, 18, 47, 22, J[0])   # cuffs
    s.rect(0, 19, 1, 21, S[2]); s.px(0, 19, S[3]); s.px(1, 21, S[1])
    s.rect(48, 19, 49, 21, S[2]); s.px(49, 21, S[0]); s.px(48, 19, S[3])

    # legs
    s.layer("legs")
    for x0 in (13, 18, 29, 34):
        s.rect(x0, 26, x0 + 2, 28, S[2])
        s.rect(x0, 26, x0 + 2, 26, S[1])
        s.rect(x0, 27, x0, 28, S[3])
        s.rect(x0 + 2, 27, x0 + 2, 28, S[1])

    # sneakers
    s.layer("shoes")
    for x0 in (12, 28):
        s.rect(x0, 29, x0 + 10, 29, T[2]); s.rect(x0, 29, x0 + 2, 29, T[3])
        s.px(x0 + 3, 29, C[2]); s.px(x0 + 4, 29, C[1]); s.px(x0 + 8, 29, C[2]); s.px(x0 + 6, 29, M[3])
        s.rect(x0, 30, x0 + 10, 30, M[3]); s.rect(x0, 30, x0 + 3, 30, M[4]); s.rect(x0 + 9, 30, x0 + 10, 30, M[2])
        s.rect(x0 + 1, 31, x0 + 9, 31, M[1])
    return s


# ---- title -----------------------------------------------------------------------------
# Strokes are polylines in an upright letter space (x-height 5..13, ascenders from -1,
# descenders to 17). Each stroke tapers to a point at both ends. The word is slanted and
# rasterised at 8x then thresholded, so the diagonals stay clean at 1x.
SS = 8
SLANT = 0.5           # px right per px up
BASE = 13

LETTERS = {  # name: (advance, [(points, max width)])
    "C": (11, [([(12, 1), (9, 0), (4, 1), (1, 5), (0, 10), (3, 13), (10, 13)], 2.8, 0.9),
               ([(3, 13), (-7, 15)], 2.2)]),                       # long swash to the left
    "y": (8, [([(0, 5), (1, 11), (3, 13), (6, 12)], 2.2),
              ([(6, 5), (6, 15), (3, 17), (-5, 17)], 2.4)]),       # descender sweeps back
    "b": (8, [([(0, -1), (0, 13)], 2.4),
              ([(0, 8), (4, 5), (7, 7), (7, 11), (4, 13), (0, 13)], 2.2)]),
    "e": (8, [([(1, 9), (7, 8), (6, 5), (2, 5), (0, 9), (1, 12), (4, 13), (8, 12)], 2.2)]),
    "r": (7, [([(0, 5), (0, 13)], 2.4), ([(0, 9), (3, 5), (8, 4)], 2.0)]),
    "c": (7, [([(7, 6), (4, 5), (1, 6), (0, 10), (2, 13), (7, 12)], 2.2)]),
    "l": (4, [([(1, -1), (0, 12), (3, 13)], 2.4)]),
    "a": (9, [([(7, 6), (4, 5), (1, 6), (0, 10), (2, 13), (5, 12), (7, 9)], 2.2),
              ([(7, 5), (7, 12), (9, 13)], 2.4)]),
    "u": (9, [([(0, 5), (0, 11), (2, 13), (5, 12), (7, 9)], 2.2),
              ([(7, 5), (7, 12), (9, 13)], 2.4)]),
    "d": (9, [([(7, 6), (4, 5), (1, 6), (0, 10), (2, 13), (5, 12), (7, 9)], 2.2),
              ([(8, -1), (7, 12), (9, 13)], 2.4)]),
    "E": (10, [([(1, 9), (7, 8), (6, 5), (2, 5), (0, 9), (1, 12), (4, 13), (9, 12), (16, 16)], 2.2)]),
}
WORD = ["C", "y", "b", "e", "r", "c", "l", "a", "u", "d", "E"]   # E = final e with a swash
GAP = 2
DIGITS_7 = {
    "2": ["####", "...#", "...#", "####", "#...", "#...", "####"],
    "0": ["####", "#..#", "#..#", "#..#", "#..#", "#..#", "####"],
    "7": ["####", "...#", "...#", "..#.", "..#.", ".#..", ".#.."],
}
DIGITS_5 = {
    "2": ["###", "..#", "###", "#..", "###"],
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "7": ["###", "..#", "..#", ".#.", ".#."],
}
DIG = {  # (unused stroke digits, kept for reference)
    "2": [([(0, 0), (5, 0), (5, 3.5), (0, 3.5), (0, 7), (5, 7)], 1.7)],
    "0": [([(0, 0), (5, 0), (5, 7), (0, 7), (0, 0)], 1.7)],
    "7": [([(0, 0), (5, 0), (2, 7)], 1.7)],
}


def _stroke(d, pts, wmax, ox, oy, base=BASE, taper=True, start=0.35, k=1.0):
    """Tapered polyline on an SS-scaled mask, slanted around `base`, scaled by k."""
    wmax = max(1.35, wmax * k)
    segs = list(zip(pts, pts[1:]))
    lens = [math.dist(a, b) for a, b in segs]
    total = sum(lens) or 1
    done = 0
    for (a, b), L in zip(segs, lens):
        steps = max(2, int(L * 4))
        for i in range(steps + 1):
            t = (done + L * i / steps) / total
            lo = start if t < 0.5 else 0.35
            w = wmax * (min(1.0, lo + 2.2 * min(t, 1 - t)) if taper else 1.0)
            x = a[0] + (b[0] - a[0]) * i / steps
            y = a[1] + (b[1] - a[1]) * i / steps
            X = (ox + (x + (base - y) * SLANT) * k) * SS
            Y = (oy + y * k) * SS
            r = w * SS / 2
            d.ellipse([X - r, Y - r, X + r, Y + r], fill=255)
        done += L


def _mask(draw_fn, w, h):
    m = Image.new("L", (w * SS, h * SS), 0)
    draw_fn(ImageDraw.Draw(m))
    small = m.resize((w, h), Image.BOX)
    return [[small.getpixel((x, y)) > 110 for x in range(w)] for y in range(h)]


def word_layout(k=1.0):
    xs, x = [], 7 * k       # room for the C swash
    for ch in WORD:
        xs.append(x)
        x += (LETTERS[ch][0] + GAP) * k
    return xs, x


def letters_width(k=1.0):
    return math.ceil(word_layout(k)[1] + (BASE * SLANT + 2) * k)


SIZES = {"": 1.0, "_m": 0.75, "_s": 0.55}   # full / medium / small window


def title(variant="a", k=1.0):
    xs, end = word_layout(k)
    W, Hh = letters_width(k) + math.ceil(10 * k), math.ceil(27 * k) + 1
    oy = 2 * k

    face = _mask(lambda d: [_stroke(d, st[0], st[1], x, oy, start=st[2] if len(st) > 2 else 0.35, k=k)
                            for ch, x in zip(WORD, xs) for st in LETTERS[ch][1]], W, Hh)
    s = Sprite(W, Hh)

    # 2077 box: thin slanted frame under the end of the word; the final e's swash
    # cuts across its top edge. Digits are hand-placed pixels (sharp at any size),
    # slanted on the same 2:1 step as the letters, widely spaced.
    s.layer("box")
    font = DIGITS_7 if k >= 0.75 else DIGITS_5
    dh, dw = len(font["2"]), len(font["2"][0])
    track = 3 if k >= 0.75 else 2
    bh = dh + 3
    bw = 4 * dw + 3 * track + 7
    bx = W - 1 - bw - round(bh * SLANT)
    by = min(Hh - 1 - bh, round(oy + 16 * k))
    for yy in range(by, by + bh + 1):
        sh = round((by + bh - yy) * SLANT)
        if variant == "a" and by < yy < by + bh:
            s.line(bx + sh + 1, yy, bx + bw + sh - 1, yy, C[0])
        if yy == by:
            s.line(bx + sh, yy, bx + bw + sh, yy, C[3])
        elif yy == by + bh:
            s.line(bx + sh, yy, bx + bw + sh, yy, C[1])
        else:
            s.px(bx + sh, yy, C[3]); s.px(bx + bw + sh, yy, C[1])
    for i, ch in enumerate("2077"):
        for r, row in enumerate(font[ch]):
            yy = by + 2 + r
            sh = round((by + bh - yy) * SLANT)
            for c, bit in enumerate(row):
                if bit == "#":
                    s.px(bx + sh + 4 + i * (dw + track) + c, yy, C[3] if variant == "a" else C[2])

    # hard cyan shadow, 1px right + 1px down
    s.layer("shadow")
    for y in range(Hh - 1):
        for x in range(W - 1):
            if face[y][x]:
                s.px(x + 1, y + 1, C[1])

    # yellow letters: lit top edges, a touch darker toward the base
    s.layer("face")
    for y in range(Hh):
        for x in range(W):
            if face[y][x]:
                up = y == 0 or not face[y - 1][x]
                col = J[4] if up else (J[1] if y > oy + BASE * k else J[2])
                s.px(x, y, col)
    return s


# Small-window title: hand-placed pixel lettering (strokes blur at this size).
# Upright 9-row cells: rows 0-1 ascenders, 2-6 x-height, 7-8 descenders; then sheared
# on the same 2:1 step as the big title. Same swashes, shadow and 2077 box.
SMALL = {
    "C": ["..####", ".#....", "#.....", "#.....", "#.....", "#.....", ".####.", "", ""],
    "y": ["", "", "#..#", "#..#", "#..#", ".###", "...#", "...#", "###."],
    "b": ["#...", "#...", "###.", "#..#", "#..#", "#..#", "###.", "", ""],
    "e": ["", "", ".##.", "#..#", "####", "#...", ".###", "", ""],
    "r": ["", "", "#.##", "##..", "#...", "#...", "#...", "", ""],
    "c": ["", "", ".###", "#...", "#...", "#...", ".###", "", ""],
    "l": ["#.", "#.", "#.", "#.", "#.", "#.", ".#", "", ""],
    "a": ["", "", ".###", "#..#", "#..#", "#..#", ".###", "", ""],
    "u": ["", "", "#..#", "#..#", "#..#", "#..#", ".###", "", ""],
    "d": ["...#", "...#", ".###", "#..#", "#..#", "#..#", ".###", "", ""],
    "E": ["", "", ".##.", "#..#", "####", "#...", ".#####", "......##", ""],
}
SMALL_SWASH_C = [(-5, 7), (-4, 7), (-3, 7), (-2, 7), (-1, 7), (0, 7), (1, 6)]


def title_small(variant="a"):
    oy, ox = 1, 7
    cells, x = [], ox
    for ch in WORD:
        cells.append((ch, x))
        x += max(len(r) for r in SMALL[ch] if r) + 1 if ch != "E" else 5
    end = x
    W = end + 6
    Hh = 17
    face = [[False] * W for _ in range(Hh)]

    def put(px_, py):
        xx = px_ + round((6 - py) * SLANT)
        if 0 <= xx < W and 0 <= oy + py < Hh:
            face[oy + py][xx] = True
    for ch, x0 in cells:
        for r, row in enumerate(SMALL[ch]):
            for c, bit in enumerate(row):
                if bit == "#":
                    put(x0 + c, r)
    for dx, r in SMALL_SWASH_C:
        put(ox + dx, r)
    s = Sprite(W, Hh)

    s.layer("box")
    font, track = DIGITS_5, 2
    dh, dw = 5, 3
    bh, bw = dh + 3, 4 * dw + 3 * track + 7
    bx, by = W - 1 - bw - round(bh * SLANT), oy + 8
    for yy in range(by, by + bh + 1):
        sh = round((by + bh - yy) * SLANT)
        if variant == "a" and by < yy < by + bh:
            s.line(bx + sh + 1, yy, bx + bw + sh - 1, yy, C[0])
        if yy == by:
            s.line(bx + sh, yy, bx + bw + sh, yy, C[3])
        elif yy == by + bh:
            s.line(bx + sh, yy, bx + bw + sh, yy, C[1])
        else:
            s.px(bx + sh, yy, C[3]); s.px(bx + bw + sh, yy, C[1])
    for i, ch in enumerate("2077"):
        for r, row in enumerate(font[ch]):
            yy = by + 2 + r
            sh = round((by + bh - yy) * SLANT)
            for c, bit in enumerate(row):
                if bit == "#":
                    s.px(bx + sh + 4 + i * (dw + track) + c, yy, C[3] if variant == "a" else C[2])

    s.layer("shadow")
    for y in range(Hh - 1):
        for x in range(W - 1):
            if face[y][x]:
                s.px(x + 1, y + 1, C[1])
    s.layer("face")
    for y in range(Hh):
        for x in range(W):
            if face[y][x]:
                up = y == 0 or not face[y - 1][x]
                s.px(x, y, J[2] if y > oy + 1 else J[3])   # flat: 1px strokes stripe otherwise
    return s, end + 3


def dump(s):
    im = s.composite()
    w, h = im.size
    px = im.load()
    return {"width": w, "height": h,
            "px": [["#%02X%02X%02X" % px[x, y][:3] if px[x, y][3] > 0 else None for x in range(w)]
                   for y in range(h)]}


def main():
    cl = claude()
    cl.save_png(os.path.join(HERE, "claude.png"))
    cl.save_png(os.path.join(HERE, "claude_x8.png"), scale=8, bg=BG)
    cl.save_silhouette(os.path.join(HERE, "claude_silhouette.png"))
    cl.stats()
    data = {"claude": dump(cl), "letters_width": letters_width(),
            "sizes": {suf: letters_width(k) for suf, k in SIZES.items()}}
    for v in ("a", "b"):
        for suf, k in SIZES.items():
            if suf == "_s":
                t, lw = title_small(v)
                data["sizes"]["_s"] = lw
            else:
                t = title(v, k)
            name = "title_%s%s" % (v, suf)
            t.save_png(os.path.join(HERE, name + ".png"))
            t.save_png(os.path.join(HERE, name + "_x6.png"), scale=6, bg=BG)
            data[name] = dump(t)
    with open(os.path.join(HERE, "pixels.json"), "w") as f:
        json.dump(data, f)


if __name__ == "__main__":
    main()
