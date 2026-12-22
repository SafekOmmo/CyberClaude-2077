#!/usr/bin/env python3
"""Generate the CyberClaude iTerm2 color scheme (.itermcolors) and its dynamic profile.

Palette rules: dark background, accents #880425 / #C5003C / #55EAD4, no magenta,
yellow #F3E600 for the cursor and selection; the ANSI yellow slot stays a soft amber.

  python3 make_theme.py   # writes CyberClaude.itermcolors and CyberClaude.json (the profile, with
                          # this machine's paths) next to this file; install.sh runs it
"""
import json
import os
import plistlib
import struct
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
GUID = "C7B2E077-2077-4C0D-9E77-0C1B2E077000"

COLORS = {
    "Background Color": "#0B0B10",
    "Foreground Color": "#D6E2E8",
    "Bold Color": "#F2F6F8",
    "Cursor Color": "#F3E600",          # yellow: cursor block
    "Cursor Text Color": "#0B0B10",
    "Selection Color": "#F3E600",       # yellow: selection background
    "Selected Text Color": "#0B0B10",
    "Link Color": "#55EAD4",
    "Tab Color": "#880425",
    "Cursor Guide Color": "#1A1A24",
    # ANSI 0-7 / 8-15
    "Ansi 0 Color": "#1A1A24",   # black
    "Ansi 8 Color": "#4A4E5C",   # bright black (comments, dim text)
    "Ansi 1 Color": "#C5003C",   # red
    "Ansi 9 Color": "#FF3B5C",
    "Ansi 2 Color": "#4BD6A1",   # green, leaning cyan
    "Ansi 10 Color": "#7CF2C2",
    "Ansi 3 Color": "#E8C96B",   # yellow slot: soft amber so text never uses #F3E600
    "Ansi 11 Color": "#F0D98C",
    "Ansi 4 Color": "#3A7BD5",   # blue
    "Ansi 12 Color": "#6FA8FF",
    "Ansi 5 Color": "#A8344F",   # magenta slot remapped to crimson (no magenta)
    "Ansi 13 Color": "#D9577A",
    "Ansi 6 Color": "#55EAD4",   # cyan
    "Ansi 14 Color": "#8FF5E6",
    "Ansi 7 Color": "#C8D3DA",   # white
    "Ansi 15 Color": "#F2F6F8",
}


# The other palettes (`cyber set palette soft|contrast`): only what differs from neon (above).
PALETTES = {
    "neon": {},
    # lifted charcoal background and gentler accents, for bright rooms and long sessions
    "soft": {
        "Background Color": "#17171F", "Foreground Color": "#D0DADF", "Bold Color": "#E6ECEF",
        "Cursor Text Color": "#17171F", "Selected Text Color": "#17171F", "Cursor Guide Color": "#24242E",
        "Ansi 0 Color": "#262630", "Ansi 8 Color": "#676C7D",
        "Ansi 1 Color": "#D4476C", "Ansi 9 Color": "#EC6F8C",
        "Ansi 2 Color": "#6CC9A4", "Ansi 10 Color": "#92E0C0",
        "Ansi 6 Color": "#72D5C6", "Ansi 14 Color": "#A0E6DB",
    },
    # pure black, brighter text and accents
    "contrast": {
        "Background Color": "#000000", "Foreground Color": "#FFFFFF", "Bold Color": "#FFFFFF",
        "Cursor Text Color": "#000000", "Selected Text Color": "#000000",
        "Ansi 8 Color": "#8A90A6",
        "Ansi 1 Color": "#FF2A5F", "Ansi 9 Color": "#FF6B86",
        "Ansi 2 Color": "#4DFFB8", "Ansi 10 Color": "#90FFD2",
        "Ansi 3 Color": "#FFD75F", "Ansi 11 Color": "#FFE58F",
        "Ansi 4 Color": "#5C9CFF", "Ansi 12 Color": "#90BCFF",
        "Ansi 5 Color": "#E0567A", "Ansi 13 Color": "#FF85A1",
        "Ansi 6 Color": "#3DFFE0", "Ansi 14 Color": "#9DFFF0",
        "Ansi 7 Color": "#EAF0F3", "Ansi 15 Color": "#FFFFFF",
    },
}


def chosen_palette():
    conf = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "cyberclaude", "settings.conf")
    try:
        with open(conf) as fh:
            for raw in fh:
                line = raw.split("#", 1)[0]
                if "=" in line and line.split("=", 1)[0].strip() == "palette":
                    v = line.split("=", 1)[1].strip()
                    return v if v in PALETTES else "neon"
    except OSError:
        pass
    return "neon"


NEON = dict(COLORS)  # the .itermcolors file in the repo always holds these
COLORS.update(PALETTES[chosen_palette()])


def comp(hexcolor, alpha=1.0):
    r, g, b = (int(hexcolor[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return {"Red Component": r, "Green Component": g, "Blue Component": b,
            "Alpha Component": alpha, "Color Space": "sRGB"}


FONT_SIZE = 15
SCANLINES = os.path.join(HERE, "scanlines.png")


def write_scanlines(path, bg="#0B0B10", line="#1E1E2A", width=64):
    """Tiny tile image: two background rows, then one slightly lighter row.
    With Blend 0.5 the lines end up about 4% brighter than the background."""
    def px(h):
        return bytes(int(h[i:i + 2], 16) for i in (1, 3, 5))
    rows = [px(bg) * width, px(bg) * width, px(line) * width]
    raw = b"".join(b"\x00" + r for r in rows)

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", width, len(rows), 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    scheme = {k: comp(v) for k, v in COLORS.items()}
    write_scanlines(SCANLINES)
    with open(os.path.join(HERE, "CyberClaude.itermcolors"), "wb") as f:
        plistlib.dump({k: comp(v) for k, v in NEON.items()}, f)

    profile = {
        "Name": "CyberClaude",
        "Guid": GUID,
        "Normal Font": "JetBrainsMonoNFM-Regular %d" % FONT_SIZE,
        "Non Ascii Font": "JetBrainsMonoNFM-Regular %d" % FONT_SIZE,
        "Use Non-ASCII Font": False,
        "ASCII Ligatures": False,      # off: ligatures force iTerm off the GPU (slow scrolling)
        "Use Bold Font": True,
        "Use Bright Bold": False,
        "Horizontal Spacing": 1.0,
        "Vertical Spacing": 1.1,
        "Transparency": 0.0,          # off: see-through + blur made scrolling choppy on Intel graphics
        "Blur": False,
        "Blur Radius": 6,
        "Cursor Type": 2,             # box
        "Blinking Cursor": False,
        "Use Tab Color": True,
        "Use Cursor Guide": False,
        "Minimum Contrast": 0.0,
        "Unlimited Scrollback": False,
        "Scrollback Lines": 10000,
        # background: faint CRT scanlines, or the line art picked with backdrop.py
        # badge: current folder name (set by shell/cyber.zsh), faint dark red, top right
        "Badge Text": "\\(user.dir)",
        "Badge Font": "JetBrainsMonoNFM-Bold",
        "Badge Max Width": 0.35,
        "Badge Max Height": 0.1,
    }
    import backdrop  # noqa: E402  (same folder)
    profile.update(backdrop.background_keys(backdrop.current()))
    profile.update(scheme)
    profile["Badge Color"] = comp("#880425", 0.45)
    with open(os.path.join(HERE, "CyberClaude.json"), "w") as f:
        json.dump({"Profiles": [profile]}, f, indent=2)
    print("wrote CyberClaude.itermcolors and CyberClaude.json")


if __name__ == "__main__":
    main()
