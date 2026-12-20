#!/usr/bin/env python3
"""Write kitty/cyberclaude-colors.conf from the same palette the iTerm profile uses.

  python3 make_kitty.py      (install.sh runs it; nothing here needs a package)
"""
import importlib.util
import os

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
         "tab_bar_background #0B0B10",
         "active_tab_foreground #F2F6F8",
         "active_tab_background #880425",
         "inactive_tab_foreground #7A7F90",
         "inactive_tab_background #1A1A24",
         "# the 16 terminal colors"]
for i in range(16):
    lines.append("color%d %s" % (i, C["Ansi %d Color" % i]))
with open(os.path.join(HERE, "cyberclaude-colors.conf"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("wrote cyberclaude-colors.conf")
