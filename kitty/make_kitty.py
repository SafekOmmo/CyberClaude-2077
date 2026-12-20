#!/usr/bin/env python3
"""Write kitty/cyberclaude-colors.conf from the same palette the iTerm profile uses.

  python3 make_kitty.py [a|b|c|off]   (install.sh and `cyber set backdrop` run it; nothing here needs a package)

Also writes kitty/cyberclaude-backdrop.conf: the faint line-art background, the same design as the iTerm
`backdrop` setting (a, b, c or off; b when there is none). The image files are the iTerm ones, drawn at
double strength because iTerm blends them 50%; kitty's tint is set to 0.75, i.e. half as strong as the iTerm look (0.5).
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("make_theme", os.path.join(HERE, "..", "iterm", "make_theme.py"))
theme = importlib.util.module_from_spec(spec)
spec.loader.exec_module(theme)
C = theme.COLORS

lines = ["# CyberClaude colors for kitty. Made by kitty/make_kitty.py from the iTerm palette: don't edit by hand.",
         "foreground %s" % C["Foreground Color"],
         "background %s" % C["Background Color"],
         "selection_foreground %s" % C["Selected Text Color"],
         "selection_background %s" % C["Selection Color"],
         "cursor %s" % C["Cursor Color"],
         "cursor_text_color %s" % C["Cursor Text Color"],
         "url_color %s" % C["Link Color"],
         "active_border_color #C5003C",
         "inactive_border_color #1A1A24",
         "bell_border_color #F3E600",
         "# tab bar",
         "# solid black / very dark red mix, no picture behind it",
         "tab_bar_background #16060B",
         "active_tab_foreground #F2F6F8",
         "active_tab_background #2E0A14",
         "inactive_tab_foreground #8A8590",
         "inactive_tab_background #16060B",
         "# the 16 terminal colors"]
for i in range(16):
    lines.append("color%d %s" % (i, C["Ansi %d Color" % i]))
with open(os.path.join(HERE, "cyberclaude-colors.conf"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("wrote cyberclaude-colors.conf")


def chosen():
    if len(sys.argv) > 1 and sys.argv[1] in ("a", "b", "c", "off"):
        return sys.argv[1]
    conf = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "cyberclaude", "settings.conf")
    try:
        for raw in open(conf):
            line = raw.split("#", 1)[0]
            if "=" in line and line.split("=", 1)[0].strip() == "backdrop":
                v = line.split("=", 1)[1].strip()
                return v if v in ("a", "b", "c") else "off"
    except OSError:
        pass
    return "b"


choice = chosen()
image = os.path.join(HERE, "..", "iterm", "backdrop-%s.png" % choice)
out = ["# Made by kitty/make_kitty.py from the `backdrop` setting (cyber set backdrop a|b|c|off). Don't edit by hand."]
if choice != "off" and os.path.exists(image):
    out += ["background_image %s" % os.path.normpath(image),
            "background_image_layout scaled",      # stretch to the window, like iTerm's \"scale to fill\"
            "background_tint 0.75"]                # the fade: 75% background color over the picture, so it shows at half the strength it had at 0.5
else:
    out += ["background_image none"]
with open(os.path.join(HERE, "cyberclaude-backdrop.conf"), "w") as f:
    f.write("\n".join(out) + "\n")
print("wrote cyberclaude-backdrop.conf (%s)" % choice)
