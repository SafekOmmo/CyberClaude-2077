#!/bin/bash
# Remove CyberClaude and put your setup back the way it was.
#
#   ./uninstall.sh          (or: cyber uninstall)
#
# Takes out everything install.sh added: the ~/.zshrc block, the cyber command, the lsd and
# git colors, the kitty.conf block, the iTerm profile, the Claude mod, theme and status line. Tools it installed
# with Homebrew (starship, lsd, bat, fzf, jq, the font) stay: `brew uninstall` them if you like;
# ones `cyber fetch` downloaded are in ~/.local/bin and ~/Library/Fonts. Your own lines
# (~/.config/cyberclaude/lines.json) stay too, in case you come back.
# This folder stays too; delete it yourself when you're done.

set -u
CYBER_HOME="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}/cyberclaude"
BEFORE="$CONFIG/before"
R=$'\e[0m'; CYAN=$'\e[38;2;85;234;212m'; YEL=$'\e[38;2;243;230;0m'; GREY=$'\e[38;2;122;127;144m'; DIM=$'\e[38;2;74;78;92m'
ok()   { printf '  %s✓%s %s\n' "$CYAN" "$R" "$*"; }
skip() { printf '  %s·%s %s%s%s\n' "$DIM" "$R" "$GREY" "$*" "$R"; }
have() { command -v "$1" >/dev/null 2>&1; }

printf '\n%s▚ CYBERCLAUDE%s %suninstall%s\n\n' "$YEL" "$R" "$GREY" "$R"
if [ -t 0 ]; then
  printf '  Remove CyberClaude from this Mac? %s[y/N]%s ' "$DIM" "$R"
  read -r reply
  case "$reply" in y|Y|yes|YES) ;; *) echo "  Nothing changed."; exit 0 ;; esac
fi

# shell
if [ -f "$HOME/.zshrc" ]; then
  python3 - "$HOME/.zshrc" <<'PY'
import re, sys
p = sys.argv[1]
s = open(p).read()
s = re.sub(r"\n?# >>> cyberclaude >>>.*?# <<< cyberclaude <<<\n?", "\n", s, flags=re.S)
open(p, "w").write(s.rstrip("\n") + "\n")
PY
  ok "~/.zshrc block removed"
fi
[ -L "$HOME/.local/bin/cyber" ] && rm "$HOME/.local/bin/cyber" && ok "cyber command removed"
LSD_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/lsd"
if [ -L "$LSD_DIR" ] && [ "$(readlink "$LSD_DIR")" = "$CYBER_HOME/extras/lsd" ]; then rm "$LSD_DIR" && ok "lsd colors removed"; fi
if have git; then
  git config --global --fixed-value --unset-all include.path "$CYBER_HOME/extras/git/cyber.gitconfig" 2>/dev/null && ok "git colors removed"
fi
rm -rf "${XDG_CACHE_HOME:-$HOME/.cache}/cyberclaude"

# kitty
KITTY_CONF="${XDG_CONFIG_HOME:-$HOME/.config}/kitty/kitty.conf"
if [ -f "$KITTY_CONF" ] && grep -q "# >>> cyberclaude >>>" "$KITTY_CONF"; then
  python3 - "$KITTY_CONF" <<'PY'
import re, sys
p = sys.argv[1]
s = open(p).read()
s = re.sub(r"\n?# >>> cyberclaude >>>.*?# <<< cyberclaude <<<\n?", "\n", s, flags=re.S)
open(p, "w").write(s.rstrip("\n") + "\n")
PY
  ok "kitty.conf block removed"
fi
TB="${XDG_CONFIG_HOME:-$HOME/.config}/kitty/tab_bar.py"
[ -L "$TB" ] && [ "$(readlink "$TB")" = "$CYBER_HOME/kitty/tab_bar.py" ] && rm "$TB" && ok "tab title script removed"
QA="${XDG_CONFIG_HOME:-$HOME/.config}/kitty/quick-access-terminal.conf"
[ -L "$QA" ] && [ "$(readlink "$QA")" = "$CYBER_HOME/kitty/quick-access-terminal.conf" ] && rm "$QA" && ok "drop-down terminal settings removed"

# iTerm
DYN="$HOME/Library/Application Support/iTerm2/DynamicProfiles/CyberClaude.json"
[ -f "$DYN" ] && rm "$DYN" && ok "iTerm profile removed"
if [ -f "$BEFORE/iterm-default-profile.txt" ]; then
  if pgrep -x iTerm2 >/dev/null; then
    skip "iTerm's old default profile comes back after you quit iTerm and run: python3 '$CYBER_HOME/iterm/make_default.py' --undo"
  else
    python3 "$CYBER_HOME/iterm/make_default.py" --undo && ok "iTerm default profile restored"
  fi
fi

# Claude Code
if have claude; then
  claude plugin uninstall cyberclaude@cyberclaude >/dev/null 2>&1 && ok "Claude mod removed"
  claude plugin marketplace remove cyberclaude >/dev/null 2>&1
  python3 - "$HOME/.claude/settings.json" "$BEFORE/claude-settings.json" "$CYBER_HOME" <<'PY'
import json, os, sys
path, before_path, home = sys.argv[1:4]
try:
    data = json.load(open(path))
except (OSError, ValueError):
    sys.exit()
try:
    before = json.load(open(before_path))
except (OSError, ValueError):
    before = {}
if home in str((data.get("statusLine") or {}).get("command", "")):
    if "statusLine" in before: data["statusLine"] = before["statusLine"]
    else: data.pop("statusLine")
if data.get("theme") == "custom:cyberclaude":
    if "theme" in before: data["theme"] = before["theme"]
    else: data.pop("theme")
json.dump(data, open(path, "w"), indent=2)
open(path, "a").write("\n")
PY
  rm -f "$HOME/.claude/themes/cyberclaude.json"
  ok "Claude theme and status line put back"
fi

# settings (the copies in before/ go too, unless iTerm's old default still has to come back)
if [ -f "$BEFORE/iterm-default-profile.txt" ]; then
  rm -f "$CONFIG/settings.conf" && ok "settings removed (kept $BEFORE for the iTerm step)"
else
  find "$CONFIG" -mindepth 1 -maxdepth 1 ! -name lines.json -exec rm -rf {} + 2>/dev/null
  if [ -f "$CONFIG/lines.json" ]; then ok "settings removed (kept your own lines: $CONFIG/lines.json)"
  else rmdir "$CONFIG" 2>/dev/null; ok "settings removed"; fi
fi
printf '\n%s▚%s Done. Open a new tab for a plain shell. This folder (%s) is yours to delete.\n\n' "$YEL" "$R" "$CYBER_HOME"
