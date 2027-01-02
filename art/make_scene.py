#!/usr/bin/env python3
"""The moving Night City behind the Claude desktop app (stdlib only).

Writes claude/plugin/cyberclaude/hooks/scene.ts: one SVG, 1600 x 1000, drawn with
"xMaxYMax slice", so a window of any shape keeps the bottom-right corner (Claude on his
roof) and crops the left and the top. Same pixel art and line art as the terminal:
art/pixels.json and design B of iterm/make_backdrop.py.

What moves is slow and small (rain, traffic, a few windows, a hologram, Claude breathing), and
each moving part has a resting place, so it looks finished with reduced motion too.

  py art/make_scene.py              # or python3
  py art/make_scene.py --preview [HOUR]   # also writes art/scene-preview.svg

The sky has a version for every hour, put in behind the towers by hooks/desktop.tsx.
"""
import json
import math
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
FAR, CORPO, MID, NEAR, ROOF = "#171420", "#13111B", "#100E17", "#0C0B12", "#08080C"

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


# The sky at some hours: top, middle, horizon. The hours between are mixed from their neighbours.
# Dark on purpose, noon too: words sit on top of it.
HOURS = ((0, "#0A0A16", "#150F20", "#361122"), (4, "#0D0D1E", "#1C132A", "#40162C"), (6, "#1C1A38", "#4A2340", "#8A4238"),
         (8, "#1F2F40", "#37424A", "#6E5A3C"), (12, "#1E3844", "#35505A", "#6A6238"), (16, "#22303E", "#46443F", "#7E5630"),
         (18, "#24143A", "#5E1A46", "#A03A20"), (20, "#150F26", "#34123A", "#5E1830"), (22, "#0C0B18", "#1A1026", "#421326"),
         (24, "#0A0A16", "#150F20", "#361122"))


def mix(a, b, t):
    rgb = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))


def sky(hour):
    """The whole sky of an hour: its colors, and the sun (6 to 18) or the moon on its way across."""
    a, b = next((a, b) for a, b in zip(HOURS, HOURS[1:]) if a[0] <= hour < b[0])
    top, middle, low = (mix(x, y, (hour - a[0]) / (b[0] - a[0])) for x, y in zip(a[1:], b[1:]))
    sun = 6 <= hour <= 18
    t = ((hour - 6) if sun else (hour - 18) % 24) / 12
    # up beside the left landmarks, down beside the right ones: the middle stays calm for the words
    x, y = round(150 + 320 * t if t < 0.5 else 920 + 160 * t), round(560 - 400 * math.sin(math.pi * t))
    color = mix("#F0C060", "#FF5A3C", abs(t - 0.5) * 2) if sun else "#C4D2E0"
    size = 50 if sun else 36
    o = ['<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset=".45" stop-color="%s"/>'
         '<stop offset=".78" stop-color="%s"/></linearGradient><radialGradient id="halo"><stop offset="0" stop-color="%s" stop-opacity=".4"/>'
         '<stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient></defs>' % (top, middle, low, color, color),
         path(box(0, 0, W, H), "url(#sky)")]
    if hour >= 20 or hour <= 4:
        stars = random.Random(7)
        o.append(path([box(stars.randint(60, 1300), stars.randint(20, 380), 2, 2) for _ in range(34)], "#C4D2E0", 'opacity=".4"'))
    o.append('<circle cx="%d" cy="%d" r="%d" fill="url(#halo)"/>' % (x, y, size * 4))
    # a disc cut into strips, like a bad projection
    strips = []
    for dy in range(-size, size, 6):
        half = math.sqrt(size * size - (dy + 2) ** 2) if abs(dy + 2) < size else 0
        strips.append(box(round(x - half), y + dy, round(half * 2), 5 if dy < 0 else 4))
    o.append(path(strips, color, 'opacity=".5"'))
    return "".join(o)


SKIES = [sky(hour) for hour in range(24)]


def megabuilding(x, top, w, number, color, foot):
    """A housing block the size of a district: shoulders, floor bands, a lit shaft, its number."""
    o = [path(box(x, top + 60, w, H - top) + box(x + 24, top, w - 48, 60) + box(x + 50, top - 26, w // 3, 26), MID)]
    o.append(path([box(x, y, w, 3) for y in range(top + 96, 860, 46)], "#1E1A29"))  # floors
    sx, sw = x + w * 0.42, w * 0.16
    o.append(path(box(sx, top + 110, sw, 760 - top), "#1C1322"))
    o.append(path([box(sx + 6, y, sw - 12, 3) for y in range(top + 118, foot, 15)], color, 'opacity=".55"'))
    o.append(line("M%g %gH%gM%g %gV%g" % (x + 24, top, x + w - 24, x, top + 60, top + 200), color, 2, 'opacity=".7"'))
    o.append(path(label(x + 34, top + 20, number, 5), color, 'opacity=".85"'))
    return "".join(o), [(x + 2, top + 92, w * 0.38), (x + w * 0.6, top + 92, w * 0.38)]


def highway(d, width):
    """An elevated road: deck, lit edge, and two streams of traffic."""
    return (line(d, "#0A0910", width) + line(d, "#2A2232", width - 5) + line(d, "#15121C", width - 8) +
            line(d, YELLOW, 2, 'class="t1" stroke-dasharray="9 31 7 53" opacity=".7" transform="translate(0 -3)"') +
            line(d, PINK, 2, 'class="t2" stroke-dasharray="8 41 10 29" opacity=".8" transform="translate(0 4)"'))


def scene():
    """The markup before and after the place where the sky goes."""
    art = json.load(open(os.path.join(HERE, "pixels.json"), encoding="utf-8"))
    o = []

    # sky: ink, with the city's red and cyan haze low down
    o.append('<defs><radialGradient id="g1" cx="74%" cy="74%" r="52%"><stop offset="0" stop-color="#C5003C" stop-opacity=".42"/>'
             '<stop offset=".5" stop-color="#880425" stop-opacity=".16"/><stop offset="1" stop-color="#0B0B10" stop-opacity="0"/></radialGradient>'
             '<radialGradient id="g2" cx="14%" cy="78%" r="40%"><stop offset="0" stop-color="#55EAD4" stop-opacity=".18"/>'
             '<stop offset="1" stop-color="#0B0B10" stop-opacity="0"/></radialGradient>'
             '<linearGradient id="smog" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C5003C" stop-opacity="0"/>'
             '<stop offset="1" stop-color="#C5003C" stop-opacity=".3"/></linearGradient></defs>')
    o.append(path(box(0, 0, W, H), INK))
    behind, o = o, []
    o.append(path(box(0, 0, W, H), "url(#g1)") + path(box(0, 0, W, H), "url(#g2)"))

    # the terminal backdrop's line art (design B), up where the sky is empty
    for y, x0, tag, c in ((84, 1130, "0X7F3A", CYAN), (104, 1090, "", RED)):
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

    # searchlights from the corpo plaza
    o.append('<g opacity=".09"><path class="l1" fill="#BFEFFF" d="M390 700L120 -200H274Z"/><path class="l2" fill="#FF8FA3" d="M1180 700L1321 -200H1463Z"/></g>')

    # far off: a wall of towers
    far, t = skyline(780, 130, 400, 44, 92, FAR, 22)
    o.append(far)
    g = windows(t, 14, 3, 0.06, 760)
    o.append('<g opacity=".45">%s%s%s</g>' % (path(g["c"] + g["t1"], CYAN), path(g["r"] + g["t2"], RED), path(g["y"], YELLOW)))
    o.append('<g class="c1">%s%s</g>' % (path(box(420, 470, 11, 3) + box(520, 462, 9, 3), CYAN), path(box(405, 471, 13, 1.5), CYAN, 'opacity=".4"')))

    # the corpo towers everybody can see: the bright ones at the sides, the middle is for the chat
    o.append(path(box(1100, 190, 74, 700) + box(1192, 230, 74, 700) + box(1174, 330, 18, 30) + box(1174, 480, 18, 30) +  # twin slabs
                  "M350 900V330L374 270V210L392 160L410 210V270L434 330V900Z" + box(390, 90, 4, 80) +  # the spire
                  "M470 900V470L570 390V900Z" +  # the blade
                  box(718, 460, 92, 440) + box(708, 500, 112, 12) + box(708, 580, 112, 12), CORPO))  # the stack
    o.append(path(box(1134, 206, 5, 560) + box(1226, 246, 5, 560), RED, 'opacity=".75"'))
    o.append(line("M1100 190H1174M1192 230H1266", RED, 3))
    o.append(line("M392 160V700M374 270V210L392 160L410 210V270", CYAN, 1.5, 'opacity=".6"'))
    o.append(line("M470 470L570 390", YELLOW, 3, 'opacity=".4"'))
    o.append(path(box(708, 500, 112, 3) + box(708, 580, 112, 3), PINK, 'opacity=".3"'))
    g = windows([(1100, 250, 36), (1140, 250, 36), (1192, 290, 36), (1232, 290, 36), (354, 340, 34), (396, 340, 34)], 12, 3, 0.25, 800)
    o.append('<g opacity=".6">%s%s%s</g>' % (path(g["c"] + g["t1"], CYAN), path(g["r"] + g["t2"], PINK), path(g["y"], YELLOW)))
    o.append('<g class="w1">%s</g>' % path(box(389, 86, 6, 6) + box(1102, 182, 5, 5) + box(1259, 222, 5, 5), PINK))

    # a koi of light over the right block, and a ring of ads round the spire
    koi = "M0 0C30 -26 84 -26 122 -5C140 -12 152 -28 172 -30C160 -12 160 12 172 30C152 28 140 12 122 5C84 26 30 26 0 0ZM52 -20C62 -38 84 -38 100 -30L94 -13M40 18C46 34 58 40 72 38L62 20"
    o.append('<g class="k"><g transform="translate(1395 352) scale(.95)">%s%s%s%s</g></g>' % (
        path(koi, CYAN, 'opacity=".2"'), line(koi, CYAN, 1.5, 'opacity=".8"'),
        line("M44 -19C52 -6 52 6 44 19M62 -20C70 -7 70 7 62 20M80 -18C87 -6 87 6 80 18M98 -13C103 -5 103 5 98 13", PINK, 2, 'opacity=".7"'),
        path(box(16, -6, 4, 4), YELLOW)))
    o.append('<ellipse cx="392" cy="300" rx="76" ry="15" fill="none" stroke="%s" stroke-width="5" stroke-dasharray="22 7 46 9" class="t1" opacity=".55"/>' % PINK)

    # smog between the plaza and the blocks in front of it
    o.append(path(box(0, 560, W, 340), "url(#smog)"))

    # megabuildings, with the city packed in between them
    mid, t = skyline(880, 60, 210, 64, 120, MID, 30)
    o.append(mid)
    for x, top, w, number, c, foot in ((20, 330, 300, "H7", CYAN, 850), (1315, 420, 250, "H4", YELLOW, 640)):  # H4's lights stop above the sign
        svg, walls = megabuilding(x, top, w, number, c, foot)
        o.append(svg)
        t += walls
    g = windows(t, 17, 4, 0.13, 880)
    o.append('<g opacity=".7">%s%s%s</g>' % (path(g["c"], CYAN), path(g["r"], RED), path(g["y"], YELLOW)))
    o.append('<g class="w1" opacity=".7">%s</g><g class="w2" opacity=".7">%s</g>' % (path(g["t1"], CYAN), path(g["t2"], PINK)))

    # signs: tall ones down the walls, a screen on the big block
    for x, y, w, h, c, text in ((326, 540, 34, 150, PINK, "夜市街"), (74, 540, 30, 120, CYAN, "電脳"), (1276, 520, 32, 140, RED, "未来城")):
        o.append(path(box(x, y, w, h), "#0B0B10") + line("M%d %dh%dv%dh-%dz" % (x, y, w, h, w), c, 2))
        for i, ch in enumerate(text):
            o.append('<text x="%g" y="%g" fill="%s" font-family="sans-serif" font-weight="bold" font-size="%d" text-anchor="middle">%s</text>'
                     % (x + w / 2, y + (i + 0.5) * h / len(text) + 9, c, w - 9, ch))
    o.append(path(box(206, 470, 104, 58), "#1A0A14") + line("M206 470h104v58h-104z", PINK, 2) + path(label(216, 480, "NO FUTURE", 2.4), YELLOW) +
             path(box(216, 502, 84, 3) + box(216, 510, 56, 3) + box(216, 518, 70, 3), PINK, 'opacity=".7"'))

    # the highways, one over the other, on their legs
    low, high = "M-40 800C260 770 420 850 700 800S1120 700 1640 790", "M-40 690C200 720 380 740 620 690S900 640 1180 700S1500 800 1640 790"
    o.append(path([box(x, 712, 12, 200) for x in (60, 250, 480, 640, 860, 1080, 1290)], "#0A0910"))
    o.append(highway(high, 20))
    o.append('<g class="c2">%s%s</g>' % (path(box(980, 628, 13, 3), PINK), path(box(995, 629, 16, 1.5), PINK, 'opacity=".4"')))
    o.append(highway(low, 26))

    # closest: dark roofs with tanks and ducts
    near, t = skyline(930, 10, 80, 110, 190, NEAR)
    o.append(near)
    o.append(path([box(x + w * 0.6, top - 20, 26, 14) + box(x + w * 0.6 + 3, top - 6, 3, 8) + box(x + w * 0.6 + 20, top - 6, 3, 8) for x, top, w in t[::2]], NEAR))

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
             "@keyframes drive{to{stroke-dashoffset:-400}}@keyframes back{to{stroke-dashoffset:352}}"
             "@keyframes sweep{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(9deg)}}"
             "@keyframes swim{0%,100%{transform:translate(0,0)}50%{transform:translate(-46px,-16px)}}"
             ".t1{animation:drive 16s linear infinite}.t2{animation:back 18s linear infinite}"
             ".l1{transform-origin:390px 700px;animation:sweep 38s ease-in-out infinite}.l2{transform-origin:1180px 700px;animation:sweep 46s ease-in-out -20s infinite}"
             ".k{animation:swim 30s ease-in-out infinite}"
             ".w1{animation:dim 11s ease-in-out infinite}.w2{animation:dim 17s ease-in-out -6s infinite}"
             ".n{animation:glow 9s ease-in-out infinite}.b{animation:breathe 5s steps(2,jump-none) infinite}"
             ".r1{animation:fall 9s linear infinite}.r2{animation:fall 6s linear infinite}"
             ".c1{animation:east 70s linear -20s infinite}.c2{animation:west 52s linear -12s infinite}"
             ".s{animation:scan 24s ease-in-out infinite}")
    o.append(path(box(0, 0, W, H), INK, 'opacity=".5"'))  # dims the whole city: higher is darker
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" preserveAspectRatio="xMaxYMax slice">'
            "<style>%s</style>%s" % (W, H, style, "".join(behind)), "".join(o) + "</svg>")


def main():
    before, after = scene()
    size = len(before + after) + max(map(len, SKIES))
    if size > LIMIT:
        sys.exit("the scene is %d characters, over %d: draw less" % (size, LIMIT))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("// Generated by art/make_scene.py. Do not edit by hand.\n")
        f.write("const BEFORE = `%s`\nconst AFTER = `%s`\n" % (before, after))
        f.write("const SKIES = [\n%s]\n" % "".join("  `%s`,\n" % sky for sky in SKIES))
        f.write("\n/** The whole scene at an hour (0 to 23), as one SVG. */\n"
                "export const city = (hour: number): string => BEFORE + SKIES[hour] + AFTER\n")
    print("wrote", os.path.relpath(OUT, ROOT), "at most", size, "characters")
    if "--preview" in sys.argv:
        with open(os.path.join(HERE, "scene-preview.svg"), "w", encoding="utf-8", newline="\n") as f:
            f.write(before + SKIES[next((int(a) for a in sys.argv if a.isdigit()), 0)] + after)
        print("wrote art/scene-preview.svg")


if __name__ == "__main__":
    main()
