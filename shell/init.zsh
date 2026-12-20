# CyberClaude shell entry point, sourced from the `cyberclaude` block in ~/.zshrc.
# Everything here can be switched with the `cyber` command.
[[ -o interactive ]] || return 0
: ${CYBER_HOME:=${${(%):-%x}:A:h:h}}
export CYBER_HOME
path=("$CYBER_HOME/bin" $path)

source "$CYBER_HOME/shell/settings.zsh"
source "$CYBER_HOME/shell/cyber.zsh"

# one line when a new window opens (iTerm only, not inside Claude Code)
if [[ "$CYBER_WELCOME" != off && "$TERM_PROGRAM" == "iTerm.app" && -z "$CLAUDECODE" && -t 1 ]]; then
  python3 "$CYBER_HOME/shell/welcome.py"
fi

# two-line prompt
if [[ "$CYBER_PROMPT" != off ]] && (( $+commands[starship] )); then
  export STARSHIP_CONFIG="$CYBER_HOME/prompt/starship.toml"
  eval "$(starship init zsh)"
fi

# ghost suggestions + live command colors: must load last
source "$CYBER_HOME/shell/cyber-late.zsh"
