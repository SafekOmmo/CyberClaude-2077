# CyberClaude shell entry point, sourced from the `cyberclaude` block in ~/.zshrc.
# Everything here can be switched with the `cyber` command.
[[ -o interactive ]] || return 0
: ${CYBER_HOME:=${${(%):-%x}:A:h:h}}
export CYBER_HOME
path=("$CYBER_HOME/bin" $path)
# cyber fetch puts tools in ~/.local/bin: added at the end, so your own tools still come first
(( ${path[(Ie)$HOME/.local/bin]} )) || path+=("$HOME/.local/bin")

source "$CYBER_HOME/shell/settings.zsh"
source "$CYBER_HOME/shell/cyber.zsh"

# one line when a new window opens (iTerm or kitty, not inside Claude Code)
if [[ "$CYBER_WELCOME" != off && ( "$TERM_PROGRAM" == "iTerm.app" || -n "$KITTY_WINDOW_ID" ) && -z "$CLAUDECODE" && -t 1 ]]; then
  python3 "$CYBER_HOME/shell/welcome.py"
  # once a day, in the background: is there a newer version? (shown in the line above next time)
  [[ "$CYBER_UPDATE_CHECK" != off ]] && python3 -I "$CYBER_HOME/shell/update_check.py" &>/dev/null &!
fi

# two-line prompt
if [[ "$CYBER_PROMPT" != off ]] && (( $+commands[starship] )); then
  export STARSHIP_CONFIG="$CYBER_HOME/prompt/starship.toml"
  eval "$(starship init zsh)"
fi

# ghost suggestions + live command colors: must load last
source "$CYBER_HOME/shell/cyber-late.zsh"
