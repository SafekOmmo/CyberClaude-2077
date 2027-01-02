#!/usr/bin/env python3
"""The moving Night City behind the Claude desktop app (stdlib only).

Writes claude/plugin/cyberclaude/hooks/scene.ts: one SVG, 1600 x 1000, drawn with
"xMaxYMax slice", so a window of any shape keeps the bottom-right corner (Claude on his
roof) and crops the left and the top. Same pixel art and line art as the terminal:
art/pixels.json and design B of iterm/make_backdrop.py.

What moves is slow and small (rain, a few windows, two cars, Claude breathing), and each
moving part has a resting place, so it looks finished with reduced motion too.

  py art/make_scene.py              # or python3
  py art/make_scene.py --preview [dawn|day|dusk]   # also writes art/scene-preview.svg

The sky of the hour is a layer of its own, put in behind the towers by hooks/desktop.tsx.
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "claude", "plugin", "cyberclaude", "hooks", "scene.ts")
sys.path.insert(0, os.path.join(ROOT, "iterm"))
sys.dont_write_bytecode = True
from make_backdrop import MINI  # noqa: E402  (the 3x5 pixel letters)

W, H = 1600, 1000
LIMIT = 55000  # the app leaves a scene out when its rewritten markup passes 131,072 characters

INK, RED, DEEP, PINK = "#0B0B10", "#C5003C", "#880425", "#FF3B5C"
CYAN, YELLOW = "#55EAD4", "#F3E600"
FAR, MID, NEAR, ROOF = "#14111C", "#100E17", "#0C0B12", "#08080C"

rnd = random.Random(2077)


def box(x, y, w, h):
    return "M%g %gh%gv%gh-%gz" % (x, y, w, h, w)


def path(d, fill, extra=""):
    return '<path fill="%s"%s d="%s"/>' % (fill, " " + extra if extra else "", "".join(d) if isinstance(d, list) else d)


def line(d, color, width=1.5, extra=""):
    return '<path fill="none" stroke="%s" stroke-width="%g"%s d="%s"/>' % (color, width, " " + extra if extra else "", d)


def label(x, y, text, s=2):
    """Pixel text as one path; s units per dot."""
    d = []
    for ch in text.upper():
        for i, b in enumerate(MINI.get(ch, MINI[" "])):
            if b == "1":
                d.append(box(x + (i % 3) * s, y + (i // 3) * s, s, s))
        x += 4 * s
    return "".join(d)


def picture(pic):
    """Pixel art -> one path per color, runs of equal pixels joined."""
    by = {}
    for y, row in enumerate(pic["px"]):
        x = 0
        while x < len(row):
            c, n = row[x], 1
            while x + n < len(row) and row[x + n] == c:
                n += 1
            if c:
                by.setdefault(c.upper(), []).append(box(x, y, n, 1))
            x += n
    return "".join(path(d, c) for c, d in by.items())


def skyline(y, lo, hi, wmin, wmax, color, gap=0):
    """A row of towers along the bottom; returns (svg, towers)."""
    x, d, towers = -20, [], []
    while x < W + 20:
        w = rnd.randint(wmin, wmax)
        h = rnd.randint(lo, hi)
        top = y - h
        d.append(box(x, top, w, H - top))
        kind = rnd.random()
        if kind < 0.3:  # a step on the roof
            d.append(box(x + w * 0.2, top - 16, round(w * 0.5), 16))
        elif kind < 0.55:  # an antenna
            d.append(box(x + w // 2, top - 46, 3, 46))
        towers.append((x, top, w))
        x += w + rnd.randint(0, gap)
    return path(d, color), towers


def windows(towers, step, size, chance, floor):
    """Lit windows, sorted into groups: most stay lit, some slowly dim and come back."""
    groups = {"c": [], "r": [], "y": [], "t1": [], "t2": []}
    for x, top, w in towers:
        for wy in range(int(top) + 14, floor, step + 4):
            for wx in range(int(x) + 8, int(x + w) - 8, step):
                if rnd.random() < chance:
                    k = rnd.choices(("c", "r", "y", "t1", "t2"), (34, 34, 8, 12, 12))[0]
                    groups[k].append(box(wx, wy, size, size + 2))
    return groups


def corner(x, y, dx, dy, n=18):
    return "M%d %dh%dM%d %dv%d" % (x, y, dx * n, x, y, dy * n)


def sky(name, top, low, haze):
    """Another time of day over the night sky. Dark on purpose: words sit on top of it."""
    return ('<defs><linearGradient id="%s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/>'
            '<stop offset=".5" stop-color="%s"/><stop offset=".8" stop-color="%s"/></linearGradient></defs>'
            % (name, top, low, haze)) + path(box(0, 0, W, H), "url(#%s)" % name, 'opacity=".8"')


SKIES = {
    "night": "",
    "dawn": sky("sky", "#141428", "#3A1C3A", "#7A3A3A"),
    "day": sky("sky", "#152430", "#25383E", "#57502E"),
    "dusk": sky("sky", "#1A1030", "#4A1440", "#8A3420"),
}


def scene():
    """The markup before and after the place where the sky goes."""
    art = json.load(open(os.path.join(HERE, "pixels.json"), encoding="utf-8"))
    o = []

    # sky: ink, with the city's red and cyan haze low down
    o.append('<defs><radialGradient id="g1" cx="74%" cy="74%" r="52%"><stop offset="0" stop-color="#C5003C" stop-opacity=".42"/>'
             '<stop offset=".5" stop-color="#880425" stop-opacity=".16"/><stop offset="1" stop-color="#0B0B10" stop-opacity="0"/></radialGradient>'
             '<radialGradient id="g2" cx="14%" cy="78%" r="40%"><stop offset="0" stop-color="#55EAD4" stop-opacity=".18"/>'
             '<stop offset="1" stop-color="#0B0B10" stop-opacity="0"/></radialGradient></defs>')
    o.append(path(box(0, 0, W, H), INK))
    o.append(path(box(0, 0, W, H), "url(#g1)"))
    o.append(path(box(0, 0, W, H), "url(#g2)"))
    behind, o = o, []

    # the terminal backdrop's line art (design B), up where the sky is empty
    for y, x0, tag, c in ((84, 1130, "0X7F3A", CYAN), (104, 1090, "", RED), (330, 1180, "SEC.04", RED),
                          (344, 1150, "", DEEP), (520, 1290, "0X2077", RED)):
        o.append(line("M%d %dH%d" % (x0, y, W), RED if c != DEEP else DEEP, 1.5, 'opacity=".4"'))
        o.append(path(box(x0 - 26, y - 3, 18, 6), c, 'opacity=".5"'))
        if tag:
            o.append(path(label(x0 + 18, y - 15, tag), c, 'opacity=".45"'))
    gx, gy = 1340, 160
    dots = [box(gx + i * 11, gy + j * 11, 2, 2) for i in range(18) for j in range(9)]
    o.append('<g opacity=".5">' + path(dots, CYAN) + line(
        corner(gx - 14, gy - 14, 1, 1) + corner(gx + 203, gy - 14, -1, 1) + corner(gx - 14, gy + 104, 1, -1) +
        corner(gx + 203, gy + 104, -1, -1), CYAN) + path(label(gx - 14, gy - 34, "NET//SUBNET 07"), CYAN) + "</g>")
    o.append('<g class="s">' + line("M%d %dh12M%d %dv12" % (gx + 94, gy + 44, gx + 100, gy + 38), PINK, 1.5) + "</g>")
    o.append(path([box(gx + i * 18, gy + 122, 14, 6) for i in range(8)], RED, 'opacity=".55"'))
    o.append(path([box(gx + i * 18, gy + 122, 14, 6) for i in range(8, 11)], DEEP, 'opacity=".55"'))
    o.append(line("M44 0V%d" % H, DEEP, 1.5, 'opacity=".5"'))
    o.append(path([box(39, y, 11, 11) + box(50, y + 5, 18, 1.5) for y in range(100, 700, 138)], RED, 'opacity=".45"'))

    # three rows of towers, with cars passing between them
    far, t = skyline(770, 90, 330, 46, 96, FAR, 26)
    o.append(far)
    g = windows(t, 13, 3, 0.11, 800)
    o.append('<g opacity=".45">%s%s%s</g>' % (path(g["c"] + g["t1"], CYAN), path(g["r"] + g["t2"], RED), path(g["y"], YELLOW)))
    o.append('<g class="c1">%s%s</g>' % (path(box(420, 556, 11, 3), CYAN), path(box(405, 557, 13, 1.5), CYAN, 'opacity=".4"')))
    mid, t = skyline(850, 60, 250, 70, 130, MID, 40)
    o.append(mid)
    g = windows(t, 17, 4, 0.12, 880)
    o.append('<g opacity=".7">%s%s%s</g>' % (path(g["c"], CYAN), path(g["r"], RED), path(g["y"], YELLOW)))
    o.append('<g class="w1" opacity=".7">%s</g><g class="w2" opacity=".7">%s</g>' % (path(g["t1"], CYAN), path(g["t2"], PINK)))
    o.append('<g class="c2">%s%s</g>' % (path(box(980, 668, 13, 3), PINK), path(box(995, 669, 16, 1.5), PINK, 'opacity=".4"')))
    near, _ = skyline(930, 10, 90, 110, 190, NEAR)
    o.append(near)

    # rain: two sheets of thin slanted strokes, each falling one screen and starting over
    for cls, n, ln, op in (("r1", 46, 34, ".16"), ("r2", 30, 54, ".22")):
        d = []
        for _ in range(n):
            x, y = rnd.randint(0, W + 200), rnd.randint(0, H)
            d.append("M%d %dl%d %dM%d %dl%d %d" % (x, y, -ln // 6, ln, x + 167, y - H, -ln // 6, ln))
        o.append('<g class="%s" opacity="%s">%s</g>' % (cls, op, line("".join(d), "#9FD8D2", 1)))

    # the roof, bottom right: Claude in his jacket under the sign
    o.append(path(box(1296, 900, 304, 100) + box(1284, 890, 316, 12), ROOF))
    o.append(line("M1284 890H1600", RED, 2))
    o.append(line("M1296 902V1000", DEEP, 1.5))
    o.append(path(label(1312, 916, "SYS.NC-2077 // JACKED IN"), RED, 'opacity=".7"'))
    o.append('<ellipse cx="1464" cy="889" rx="96" ry="7" fill="#000" opacity=".5"/>')
    o.append('<g class="b"><g transform="translate(1364 760) scale(4)" shape-rendering="crispEdges">%s</g></g>' % picture(art["claude"]))
    o.append('<g class="n"><g transform="translate(1346 672) scale(2.3)" shape-rendering="crispEdges">%s</g></g>' % picture(art["title_b_m"]))
    o.append(line(corner(1334, 660, 1, 1, 12) + corner(1592, 728, -1, -1, 12), DEEP))

    # resting places first: with the animation taken out, everything still shows
    style = ("@keyframes dim{0%,60%,100%{opacity:.7}80%{opacity:.12}}"
             "@keyframes glow{0%,100%{opacity:1}50%{opacity:.78}}"
             "@keyframes breathe{0%,100%{transform:translateY(0)}50%{transform:translateY(4px)}}"
             "@keyframes fall{to{transform:translate(-167px,1000px)}}"
             "@keyframes east{from{transform:translateX(-520px)}to{transform:translateX(1260px)}}"
             "@keyframes west{from{transform:translateX(660px)}to{transform:translateX(-1080px)}}"
             "@keyframes scan{0%,100%{transform:translate(0,0)}30%{transform:translate(66px,-22px)}65%{transform:translate(-55px,33px)}}"
             ".w1{animation:dim 11s ease-in-out infinite}.w2{animation:dim 17s ease-in-out -6s infinite}"
             ".n{animation:glow 9s ease-in-out infinite}.b{animation:breathe 5s steps(2,jump-none) infinite}"
             ".r1{animation:fall 9s linear infinite}.r2{animation:fall 6s linear infinite}"
             ".c1{animation:east 70s linear -20s infinite}.c2{animation:west 52s linear -12s infinite}"
             ".s{animation:scan 24s ease-in-out infinite}")
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" preserveAspectRatio="xMaxYMax slice">'
            "<style>%s</style>%s" % (W, H, style, "".join(behind)), "".join(o) + "</svg>")


def main():
    before, after = scene()
    size = len(before + after) + max(map(len, SKIES.values()))
    if size > LIMIT:
        sys.exit("the scene is %d characters, over %d: draw less" % (size, LIMIT))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("// Generated by art/make_scene.py. Do not edit by hand.\n")
        f.write("const BEFORE = `%s`\nconst AFTER = `%s`\n" % (before, after))
        f.write("const SKIES = {\n%s}\n" % "".join("  %s: `%s`,\n" % kv for kv in SKIES.items()))
        f.write("\nexport type Sky = keyof typeof SKIES\n"
                "/** The whole scene, as one SVG. */\n"
                "export const city = (sky: Sky): string => BEFORE + SKIES[sky] + AFTER\n")
    print("wrote", os.path.relpath(OUT, ROOT), "at most", size, "characters")
    if "--preview" in sys.argv:
        with open(os.path.join(HERE, "scene-preview.svg"), "w", encoding="utf-8", newline="\n") as f:
            f.write(before + "".join(SKIES.get(a, "") for a in sys.argv) + after)
        print("wrote art/scene-preview.svg")


if __name__ == "__main__":
    main()
