# CyberClaude settings for the shell: ~/.config/cyberclaude/settings.conf -> CYBER_* variables.
# `welcome.timed = off` becomes CYBER_WELCOME_TIMED=off. A variable you set yourself before this
# runs wins (CYBER_SOUND=off zsh). Anything missing counts as on. Edit with `cyber`.
() {
  local conf="${XDG_CONFIG_HOME:-$HOME/.config}/cyberclaude/settings.conf"
  [[ -r "$conf" ]] || return 0
  local line key value var
  while IFS= read -r line || [[ -n "$line" ]]; do
    line="${line%%\#*}"
    [[ "$line" == *=* ]] || continue
    key="${${line%%=*}//[[:space:]]/}"
    value="${${line#*=}//[[:space:]]/}"
    [[ -z "$key" || "$key" == claude.* ]] && continue   # claude.* is read by the Claude mod
    var="CYBER_${${(U)key}//./_}"
    [[ -z "${(P)var}" ]] && typeset -gx "$var=$value"
  done < "$conf"
}
