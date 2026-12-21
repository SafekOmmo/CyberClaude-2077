#!/bin/bash
# CyberClaude installer: a Night City skin for your terminal (zsh + iTerm and/or kitty) and Claude Code.
#
#   ./install.sh            install, asking before anything that downloads or changes defaults
#   ./install.sh --yes      same, answering yes to every question
#   ./install.sh --update   re-apply after `git pull` (no questions, nothing downloaded)
#   ./install.sh --kitty-sessions     also turn on kitty's session/tab tools (kesh, Raycast); this
#                                     switches kitty's remote control to a socket, read kitty/cyberclaude-sessions.conf first
#   ./install.sh --no-kitty-sessions  turn them off again
#
# Safe to run again. Everything it changes is listed at the end, and ./uninstall.sh
# (or `cyber uninstall`) takes it all back out. Copies of the files it edits are kept
# in ~/.config/cyberclaude/before/.

set -u
CYBER_HOME="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}/cyberclaude"
BEFORE="$CONFIG/before"
PLUGINS="$HOME/.local/share/zsh-plugins"
DYNAMIC="$HOME/Library/Application Support/iTerm2/DynamicProfiles"
KITTY_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/kitty"
KITTY_CONF="$KITTY_DIR/kitty.conf"
MODE="install"
YES=0
SESSIONS=""   # kitty session tools: "" keep as is, 1 on, 0 off
for a in "$@"; do
  case "$a" in
    --yes|-y) YES=1 ;;
    --update) MODE="update"; YES=1 ;;
    --kitty-sessions) SESSIONS=1 ;;
    --no-kitty-sessions) SESSIONS=0 ;;
    -h|--help) sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "Unknown option: $a (try --help)"; exit 1 ;;
  esac
done

R=$'\e[0m'; RED=$'\e[38;2;197;0;60m'; CYAN=$'\e[38;2;85;234;212m'; YEL=$'\e[38;2;243;230;0m'
GREY=$'\e[38;2;122;127;144m'; DIM=$'\e[38;2;74;78;92m'
say()  { printf '%s▚%s %s\n' "$YEL" "$R" "$*"; }
ok()   { printf '  %s✓%s %s\n' "$CYAN" "$R" "$*"; }
skip() { printf '  %s·%s %s%s%s\n' "$DIM" "$R" "$GREY" "$*" "$R"; }
warn() { printf '  %s✘%s %s\n' "$RED" "$R" "$*"; }
ask() {  # ask "question" -> 0 for yes
  [ "$YES" = 1 ] && return 0
  [ -t 0 ] || return 1
  local reply
  printf '  %s?%s %s %s[y/N]%s ' "$YEL" "$R" "$1" "$DIM" "$R"
  read -r reply
  case "$reply" in y|Y|yes|YES) return 0 ;; *) return 1 ;; esac
}
have() { command -v "$1" >/dev/null 2>&1; }

if [ "$(uname)" != "Darwin" ]; then
  warn "CyberClaude is made for macOS (iTerm + zsh). The shell and Claude parts may work"
  warn "elsewhere, but nothing here is tested there."
  ask "Go on anyway?" || exit 1
fi

printf '\n%s▚ CYBERCLAUDE%s %s%s%s\n\n' "$YEL" "$R" "$GREY" "$( [ "$MODE" = update ] && echo update || echo install )" "$R"
mkdir -p "$CONFIG" "$BEFORE"

# ---- 1. copies of what gets edited (first run only) ---------------------------------
keep() {  # keep "file" "name": a copy of file as it was before CyberClaude, made once
  if [ -f "$1" ] && [ ! -f "$BEFORE/$2" ]; then cp -p "$1" "$BEFORE/$2"; fi
}
keep "$HOME/.zshrc" zshrc
keep "$HOME/.gitconfig" gitconfig
keep "$HOME/.claude/settings.json" claude-settings.json
keep "$KITTY_CONF" kitty.conf

# ---- 2. tools -------------------------------------------------------------------------
say "Tools"
missing=()
for t in starship lsd bat fzf jq; do have "$t" && ok "$t" || missing+=("$t"); done
if [ "${#missing[@]}" -gt 0 ] && [ "$MODE" = install ]; then
  if have brew && ask "Install ${missing[*]} with Homebrew?"; then
    brew install "${missing[@]}" && ok "installed ${missing[*]}" || warn "Homebrew couldn't install some of them"
  fi
  still=(); for t in "${missing[@]}"; do have "$t" || [ -x "$HOME/.local/bin/$t" ] || still+=("$t"); done
  if [ "${#still[@]}" -gt 0 ]; then
    if ask "Download ready-made ${still[*]} from their GitHub releases instead (no Homebrew needed)?"; then
      python3 "$CYBER_HOME/tools/fetch.py" "${still[@]}" || warn "some downloads failed: try  cyber fetch  later"
      export PATH="$HOME/.local/bin:$PATH"
    else
      skip "skipped: ${still[*]} (the parts that need them stay off; cyber fetch gets them later)"
    fi
  fi
fi
if ls "$HOME/Library/Fonts" /Library/Fonts 2>/dev/null | grep -qi 'nerd'; then
  ok "a Nerd Font"
elif [ "$MODE" = install ] && ask "Install the JetBrains Mono Nerd Font (the prompt's icons need it)?"; then
  if have brew; then brew install --cask font-jetbrains-mono-nerd-font && ok "JetBrains Mono Nerd Font"; fi
  ls "$HOME/Library/Fonts" 2>/dev/null | grep -qi 'nerd' || python3 "$CYBER_HOME/tools/fetch.py" font
else
  skip "no Nerd Font: icons in the prompt show as boxes (cyber fetch font gets it)"
fi
for p in zsh-autosuggestions zsh-syntax-highlighting; do
  if [ -d "$PLUGINS/$p" ]; then
    ok "$p"
  elif [ "$MODE" = install ] && have git && ask "Download $p (ghost suggestions / live colors) from GitHub?"; then
    mkdir -p "$PLUGINS" && git clone -q --depth 1 "https://github.com/zsh-users/$p" "$PLUGINS/$p" && ok "$p"
  else
    skip "$p not installed"
  fi
done

# ---- 3. settings --------------------------------------------------------------------
say "Settings"
if [ -f "$CONFIG/settings.conf" ]; then
  ok "kept your settings ($CONFIG/settings.conf)"
else
  python3 "$CYBER_HOME/bin/cyber" reset >/dev/null && ok "default settings written ($CONFIG/settings.conf)"
fi

# ---- 4. shell -----------------------------------------------------------------------
say "Shell"
ZSHRC="$HOME/.zshrc"
touch "$ZSHRC"
# drop an older CyberClaude block (and the pre-release "cyber-2077" one), then add the current one
python3 - "$ZSHRC" <<'PY'
import re, sys
p = sys.argv[1]
s = open(p).read()
for start, end in (("# >>> cyberclaude >>>", "# <<< cyberclaude <<<"),
                   ("# >>> cyber-2077 terminal", "# <<< cyber-2077 terminal <<<")):
    s = re.sub(r"\n?%s.*?%s\n?" % (re.escape(start), re.escape(end)), "\n", s, flags=re.S)
open(p, "w").write(s.rstrip("\n") + "\n")
PY
cat >> "$ZSHRC" <<EOF

# >>> cyberclaude >>>
# CyberClaude (Night City terminal skin). Settings: run \`cyber\`. Remove: \`cyber uninstall\`.
export CYBER_HOME="$CYBER_HOME"
[[ -r "\$CYBER_HOME/shell/init.zsh" ]] && source "\$CYBER_HOME/shell/init.zsh"
# <<< cyberclaude <<<
EOF
ok "~/.zshrc: one marked block at the end"
mkdir -p "$HOME/.local/bin"
ln -sfn "$CYBER_HOME/bin/cyber" "$HOME/.local/bin/cyber" && ok "the cyber command (also in ~/.local/bin)"
# lsd colors: link ~/.config/lsd unless you have your own
LSD_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/lsd"
if [ -L "$LSD_DIR" ] || [ ! -e "$LSD_DIR" ]; then
  ln -sfn "$CYBER_HOME/extras/lsd" "$LSD_DIR" && ok "lsd colors"
else
  skip "kept your own lsd config ($LSD_DIR)"
fi
# bat's color theme has to be compiled once into bat's cache
if have bat; then
  BAT_CONFIG_DIR="$CYBER_HOME/extras/bat" bat cache --build >/dev/null 2>&1 && ok "bat colors"
fi
# git colors: one [include] line in ~/.gitconfig
if have git; then
  for old in $(git config --global --get-all include.path 2>/dev/null | grep -E 'cyber\.gitconfig$' || true); do
    git config --global --fixed-value --unset-all include.path "$old" 2>/dev/null || true
  done
  git config --global --add include.path "$CYBER_HOME/extras/git/cyber.gitconfig" && ok "git colors"
fi

# ---- 5. iTerm -------------------------------------------------------------------------
say "iTerm"
python3 "$CYBER_HOME/iterm/make_theme.py" >/dev/null && ok "CyberClaude profile made"
if [ -d "$(dirname "$DYNAMIC")" ] || [ -d "/Applications/iTerm.app" ]; then
  mkdir -p "$DYNAMIC"
  rm -f "$DYNAMIC/Cyber2077.json"   # pre-release name, same profile
  cp "$CYBER_HOME/iterm/CyberClaude.json" "$DYNAMIC/CyberClaude.json" && ok "profile \"CyberClaude\" added to iTerm"
  if [ "$MODE" = install ] && ask "Make CyberClaude your default iTerm profile? (done when you next quit iTerm)"; then
    nohup python3 "$CYBER_HOME/iterm/make_default.py" >/dev/null 2>&1 &
    ok "default profile: switches when you quit iTerm (Cmd+Q)"
  else
    skip "pick it yourself: iTerm > Settings > Profiles > CyberClaude > Other Actions > Set as Default"
  fi
else
  skip "iTerm not found: the profile is in iterm/ if you install it later"
fi

# ---- 5b. kitty ------------------------------------------------------------------------
say "kitty"
if [ -d "/Applications/kitty.app" ] || have kitty; then
  python3 "$CYBER_HOME/kitty/make_kitty.py" >/dev/null && ok "kitty colors made"
  mkdir -p "$KITTY_DIR" && touch "$KITTY_CONF"
  # one marked block at the END of kitty.conf (so it wins over anything above it)
  [ "$SESSIONS" = 1 ] && touch "$CONFIG/kitty-sessions"
  [ "$SESSIONS" = 0 ] && rm -f "$CONFIG/kitty-sessions"
  WANT_SESSIONS=0; [ -f "$CONFIG/kitty-sessions" ] && WANT_SESSIONS=1
  python3 - "$KITTY_CONF" "$CYBER_HOME/kitty" "$WANT_SESSIONS" <<'PY'
import re, sys
p, d, sessions = sys.argv[1:4]
s = open(p).read()
s = re.sub(r"\n?# >>> cyberclaude >>>.*?# <<< cyberclaude <<<\n?", "\n", s, flags=re.S)
# the red-tab remote control is only added when you haven't set remote control yourself;
# the session tools (opt-in) bring their own socket setup instead
own_rc = re.search(r"^\s*(allow_remote_control|remote_control_password)\b", s, re.M)
block = "include %s/cyberclaude.conf\n" % d
if sessions == "1":
    block += "include %s/cyberclaude-sessions.conf\n" % d
elif not own_rc:
    block += "include %s/cyberclaude-tabcolor.conf\n" % d
s = s.rstrip("\n") + "\n\n# >>> cyberclaude >>>\n# CyberClaude (Night City skin). Remove: `cyber uninstall`.\n" + block + "# <<< cyberclaude <<<\n"
open(p, "w").write(s)
PY
  ok "kitty.conf: one marked block at the end"
  if [ "$WANT_SESSIONS" = 1 ]; then
    ok "kitty session tools on (socket remote control; --no-kitty-sessions turns them off)"
  elif grep -qE '^\s*(allow_remote_control|remote_control_password)\b' "$KITTY_CONF" 2>/dev/null; then
    skip "your kitty.conf has its own remote control setting: left alone, so the tab just won't turn red (the rest works)"
  fi
  # the tab title script (number, name, git branch, Claude status): linked as kitty's tab_bar.py unless you have your own
  TB="$KITTY_DIR/tab_bar.py"
  if [ -L "$TB" ] || [ ! -e "$TB" ]; then
    ln -sfn "$CYBER_HOME/kitty/tab_bar.py" "$TB" && ok "tab titles (git branch, Claude status)"
  else
    skip "kept your own tab_bar.py: the tabs will show their plain names"
  fi
  QA="$KITTY_DIR/quick-access-terminal.conf"
  if [ -L "$QA" ] || [ ! -e "$QA" ]; then
    ln -sfn "$CYBER_HOME/kitty/quick-access-terminal.conf" "$QA" && ok "drop-down terminal settings"
  else
    skip "kept your own quick-access-terminal.conf"
  fi
else
  skip "kitty not found: nothing to set up (run ./install.sh again after installing it)"
fi

# ---- 6. Claude Code ----------------------------------------------------------------
say "Claude Code"
if have claude; then
  mkdir -p "$HOME/.claude/themes"
  cp "$CYBER_HOME/claude/theme.json" "$HOME/.claude/themes/cyberclaude.json" && ok "color theme"
  if claude plugin marketplace list 2>/dev/null | grep -q 'cyberclaude'; then
    claude plugin marketplace update cyberclaude >/dev/null 2>&1
  else
    claude plugin marketplace add "$CYBER_HOME/claude/plugin" >/dev/null 2>&1
  fi
  if claude plugin list 2>/dev/null | grep -q 'cyberclaude@cyberclaude'; then
    claude plugin update cyberclaude@cyberclaude >/dev/null 2>&1; ok "mod updated"
  else
    claude plugin install cyberclaude@cyberclaude >/dev/null 2>&1 && ok "mod installed" || warn "couldn't install the mod: try  claude plugin install cyberclaude@cyberclaude"
  fi
  python3 "$CYBER_HOME/bin/cyber" apply >/dev/null && ok "status line and theme set (cyber off claude.statusline / claude.theme to undo)"
else
  skip "Claude Code not found: run ./install.sh again after installing it (https://claude.com/claude-code)"
fi

# ---- done ------------------------------------------------------------------------------
printf '\n%s▚%s Done. Open a new iTerm or kitty tab, then type %scyber%s for settings.\n' "$YEL" "$R" "$CYAN" "$R"
printf '  %sChanged: ~/.zshrc (one block), ~/.local/bin/cyber, ~/.config/cyberclaude, ~/.config/lsd,\n' "$DIM"
printf '  ~/.gitconfig (one include), the iTerm profile, ~/.config/kitty (one block), ~/.claude (theme, status line, mod).\n'
printf '  Undo all of it: cyber uninstall%s\n\n' "$R"
