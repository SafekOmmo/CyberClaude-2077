# CyberClaude shell extras that must load LAST (after the prompt is set up),
# sourced at the end of shell/init.zsh.
#   - ghost suggestions from your history (press → to accept)
#   - live command colors while you type (cyan = known command, red = unknown)
# Add-ons live in ~/.local/share/zsh-plugins. Switch: cyber off typing.

[[ "$CYBER_TYPING" == off ]] && return

_cyber_plugins="${CYBER_PLUGINS:-$HOME/.local/share/zsh-plugins}"

# --- ghost suggestions -----------------------------------------------------------
if [[ -r "$_cyber_plugins/zsh-autosuggestions/zsh-autosuggestions.zsh" ]]; then
  ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#4A4E5C'
  ZSH_AUTOSUGGEST_STRATEGY=(history completion)
  ZSH_AUTOSUGGEST_BUFFER_MAX_SIZE=200
  source "$_cyber_plugins/zsh-autosuggestions/zsh-autosuggestions.zsh"
fi

# --- live command colors (must be the very last add-on) ---------------------------
if [[ -r "$_cyber_plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh" ]]; then
  ZSH_HIGHLIGHT_HIGHLIGHTERS=(main brackets)
  typeset -gA ZSH_HIGHLIGHT_STYLES
  _c='fg=#55EAD4'
  ZSH_HIGHLIGHT_STYLES[command]=$_c
  ZSH_HIGHLIGHT_STYLES[builtin]=$_c
  ZSH_HIGHLIGHT_STYLES[alias]=$_c
  ZSH_HIGHLIGHT_STYLES[suffix-alias]=$_c
  ZSH_HIGHLIGHT_STYLES[global-alias]=$_c
  ZSH_HIGHLIGHT_STYLES[function]=$_c
  ZSH_HIGHLIGHT_STYLES[hashed-command]=$_c
  ZSH_HIGHLIGHT_STYLES[precommand]='fg=#55EAD4,italic'
  ZSH_HIGHLIGHT_STYLES[reserved-word]='fg=#C5003C'
  ZSH_HIGHLIGHT_STYLES[unknown-token]='fg=#FF3B5C,bold'
  ZSH_HIGHLIGHT_STYLES[single-hyphen-option]='fg=#C5003C'
  ZSH_HIGHLIGHT_STYLES[double-hyphen-option]='fg=#C5003C'
  ZSH_HIGHLIGHT_STYLES[single-quoted-argument]='fg=#8FF5E6'
  ZSH_HIGHLIGHT_STYLES[double-quoted-argument]='fg=#8FF5E6'
  ZSH_HIGHLIGHT_STYLES[dollar-quoted-argument]='fg=#8FF5E6'
  ZSH_HIGHLIGHT_STYLES[back-quoted-argument]='fg=#C5003C'
  ZSH_HIGHLIGHT_STYLES[dollar-double-quoted-argument]='fg=#FF3B5C'
  ZSH_HIGHLIGHT_STYLES[path]='fg=#D6E2E8,underline'
  ZSH_HIGHLIGHT_STYLES[globbing]='fg=#FF3B5C'
  ZSH_HIGHLIGHT_STYLES[history-expansion]='fg=#FF3B5C'
  ZSH_HIGHLIGHT_STYLES[commandseparator]='fg=#880425'
  ZSH_HIGHLIGHT_STYLES[redirection]='fg=#C5003C'
  ZSH_HIGHLIGHT_STYLES[comment]='fg=#4A4E5C,italic'
  ZSH_HIGHLIGHT_STYLES[assign]='fg=#D6E2E8'
  ZSH_HIGHLIGHT_STYLES[bracket-error]='fg=#FF3B5C,bold'
  ZSH_HIGHLIGHT_STYLES[bracket-level-1]='fg=#55EAD4'
  ZSH_HIGHLIGHT_STYLES[bracket-level-2]='fg=#C5003C'
  ZSH_HIGHLIGHT_STYLES[bracket-level-3]='fg=#8FF5E6'
  ZSH_HIGHLIGHT_STYLES[cursor-matchingbracket]='fg=#0B0B10,bg=#55EAD4'
  unset _c
  source "$_cyber_plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh"
fi

unset _cyber_plugins
