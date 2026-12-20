# CyberClaude shell extras, sourced by shell/init.zsh. Each part has a switch (`cyber`):
#   ls  cat  fzf  titles  tabcolor  alert  errors  notfound  sound  jackout  quiet.hours  quiet.focus
zmodload zsh/datetime

# --- lines (from claude/plugin/cyberclaude/hooks/lines.ts, cached as zsh) ----------
() {
  local src="$CYBER_HOME/claude/plugin/cyberclaude/hooks/lines.ts"
  local cache="${XDG_CACHE_HOME:-$HOME/.cache}/cyberclaude/lines.zsh"
  local mine="${XDG_CONFIG_HOME:-$HOME/.config}/cyberclaude/lines.json"   # your own (cyber lines add)
  if [[ ! -r "$cache" || "$src" -nt "$cache" || "$mine" -nt "$cache" ]]; then
    mkdir -p "${cache:h}" && python3 "$CYBER_HOME/shell/lines.py" --zsh >| "$cache" 2>/dev/null
  fi
  [[ -r "$cache" ]] && source "$cache"
}
(( ${#_cyber_err_lines} )) || _cyber_err_lines=("Flatlined.")
(( ${#_cyber_cnf_lines} )) || _cyber_cnf_lines=("Not in your cyberdeck, choom.")
(( ${#_cyber_jackout_lines} )) || _cyber_jackout_lines=("Jacked out after {time}. Stay preem, choom.")

# --- file-name colors and a colorful ls (lsd) -------------------------------------
# cyan folders, red code, bright-red executables, grey junk, dark-red archives
if [[ "$CYBER_LS" != off ]]; then
  () {
    local cyan='38;2;85;234;212' cyan2='38;2;143;245;230' red='38;2;197;0;60'
    local red2='38;2;255;59;92' dred='38;2;136;4;37' white='38;2;200;211;218'
    local grey='38;2;74;78;92'
    local -a c=(
      "di=1;$cyan" "ln=$cyan2" "or=$red2" "mi=$red2" "ex=1;$red2"
      "pi=$grey" "so=$grey" "bd=$grey" "cd=$grey"
    )
    local e
    for e in py js mjs cjs ts tsx jsx go rs c h cc cpp hpp swift java kt rb php \
             sh zsh bash fish lua gd cs html css scss vue svelte sql; do
      c+=("*.$e=$red")
    done
    for e in md txt json jsonc toml yaml yml ini cfg conf plist xml csv env; do
      c+=("*.$e=$white")
    done
    for e in png jpg jpeg gif svg webp ico psd aseprite mp3 wav ogg flac mp4 mov mkv; do
      c+=("*.$e=$cyan2")
    done
    for e in zip tar gz tgz bz2 xz 7z rar dmg pkg iso; do
      c+=("*.$e=$dred")
    done
    for e in DS_Store pyc log lock tmp bak swp '~'; do
      c+=("*$([[ $e == '~' ]] || print -n .)$e=$grey")
    done
    export LS_COLORS="${(j.:.)c}"
  }
  if (( $+commands[lsd] )); then   # lsd reads its colors from ~/.config/lsd (linked by install.sh)
    alias ls='lsd'
    alias ll='lsd -l'
    alias la='lsd -lA'
    alias lt='lsd --tree --depth 2'
  fi
fi

# --- cat: on screen, `cat file` shows bat's colored view ----------------------------
# Piped or redirected (cat a > b, cat a | grep x) and with any option (cat -n ...) it is
# plain cat, so scripts and pipes behave as always. `command cat` is always plain cat.
export BAT_CONFIG_DIR="$CYBER_HOME/extras/bat"
if [[ "$CYBER_CAT" != off ]]; then
  cat() {
    local a
    for a in "$@"; do
      [[ "$a" == -?* ]] && { command cat "$@"; return }
    done
    if [[ -t 1 ]] && (( $+commands[bat] )); then
      bat --paging=never "$@"
    else
      command cat "$@"
    fi
  }
fi

# --- fzf: Ctrl-R history search, Ctrl-T file search, in the palette ----------------
if [[ "$CYBER_FZF" != off ]] && (( $+commands[fzf] )); then
  export FZF_DEFAULT_OPTS="--height=40% --layout=reverse --border=rounded --info=inline \
--prompt='❯ ' --pointer='▌' --marker='▍' \
--color=bg+:#1A1A24,bg:-1,fg:#C8D3DA,fg+:#F2F6F8,hl:#C5003C,hl+:#FF3B5C \
--color=border:#880425,prompt:#55EAD4,pointer:#F3E600,marker:#55EAD4,spinner:#55EAD4 \
--color=info:#4A4E5C,header:#55EAD4,gutter:-1,query:#F2F6F8"
  export FZF_CTRL_T_OPTS="--preview 'bat --color=always --style=numbers --line-range=:200 {} 2>/dev/null'"
  export FZF_ALT_C_COMMAND=""   # only Ctrl-R and Ctrl-T, no Alt-C
  source <(fzf --zsh)
fi

# --- helpers -------------------------------------------------------------------------
# Text inside a terminal escape is printed as data (printf %s) with control characters
# removed, so a folder name or command can't smuggle escape codes of its own.
_cyber_osc_text() { REPLY=${1//[[:cntrl:]]/} }
_cyber_iterm() { [[ "$TERM_PROGRAM" == "iTerm.app" ]] }
_cyber_kitty() { [[ -n "$KITTY_WINDOW_ID" ]] }
_cyber_kitty_tab() {   # color the tab this shell is in (NONE = back to normal): over the socket if kitty has one, else the locked password
  if [[ -n "$KITTY_LISTEN_ON" ]]; then
    kitten @ --to "$KITTY_LISTEN_ON" set-tab-color --self active_bg=$1 inactive_bg=$1
  else
    kitten @ --password cyberclaude-tab set-tab-color --self active_bg=$1 inactive_bg=$1
  fi
}
_cyber_term() { _cyber_iterm || _cyber_kitty }     # a terminal CyberClaude knows how to talk to
_cyber_here() { REPLY="${${PWD:t}:-/}"; [[ "$PWD" == "$HOME" ]] && REPLY="~" }
_cyber_title() {   # iTerm reads the "icon" title for its tab, kitty the window title
  _cyber_osc_text "$1"
  if _cyber_kitty; then printf '\e]2;%s\a' "$REPLY"; else printf '\e]1;%s\a' "$REPLY"; fi
}
_cyber_ago() {   # seconds -> 35s / 42m / 1h 05m
  local s=$1
  if (( s < 60 )); then REPLY="${s}s"
  elif (( s < 3600 )); then REPLY="$(( s / 60 ))m"
  else REPLY="$(( s / 3600 ))h $(printf '%02d' $(( s % 3600 / 60 )))m"
  fi
}

# quiet hours (quiet.hours = 23-08) or a Mac Focus mode (quiet.focus): no sounds, no pings
_cyber_quiet() {
  if [[ "$CYBER_QUIET_HOURS" == <->-<-> ]]; then
    local from=$(( 10#${CYBER_QUIET_HOURS%-*} )) to=$(( 10#${CYBER_QUIET_HOURS#*-} ))
    local now=$(( 10#$(strftime %H $EPOCHSECONDS) ))
    if (( from < to )); then (( now >= from && now < to )) && return 0
    else (( now >= from || now < to )) && return 0
    fi
  fi
  [[ "$CYBER_QUIET_FOCUS" != off ]] && python3 -I "$CYBER_HOME/shell/focus.py" 2>/dev/null
}
# a .cyberquiet file here or in any folder above: no jokes (the colors stay)
_cyber_quiet_dir() {
  local d=$PWD
  while true; do
    [[ -e "$d/.cyberquiet" ]] && return 0
    [[ "$d" == / || -z "$d" ]] && return 1
    d=${d:h}
  done
}

# programs that stay open on purpose: no done alert or busy tab for these
_cyber_no_alert=(rain vim nvim vi nano less more man top htop btop ssh claude tmux watch fzf bat yazi python3 python node irb)

# --- iTerm badge: the current folder name (the profile shows \(user.dir)) ----------
if [[ "$CYBER_TITLES" != off ]] && _cyber_iterm; then
  _cyber_badge() {
    _cyber_here
    printf '\e]1337;SetUserVar=dir=%s\a' "$(print -rn -- "$REPLY" | base64)"
  }
  autoload -Uz add-zsh-hook
  add-zsh-hook chpwd _cyber_badge
  _cyber_badge
fi

# --- busy tab: bright red while a command runs longer than 3 seconds ---------------
_cyber_busy_pid=""
_cyber_busy_start() {
  [[ "$CYBER_TABCOLOR" == off ]] || ! _cyber_term && return
  (( ${_cyber_no_alert[(Ie)${${(z)1}[1]}]} )) && return
  local tty=$TTY
  if _cyber_kitty; then
    # kitty: its remote-control password only allows set-tab-color (see kitty/cyberclaude.conf)
    { sleep 3 && _cyber_kitty_tab '#C5003C' >/dev/null 2>&1 </dev/null } &!
  else
    { sleep 3 && printf '\e]6;1;bg;red;brightness;197\a\e]6;1;bg;green;brightness;0\a\e]6;1;bg;blue;brightness;60\a' > $tty } &!
  fi
  _cyber_busy_pid=$!
}
_cyber_busy_stop() {
  [[ -z "$_cyber_busy_pid" ]] && return
  kill $_cyber_busy_pid 2>/dev/null
  _cyber_busy_pid=""
  if _cyber_kitty; then
    # only undo the red if it had time to appear (the helper starts a small program)
    (( EPOCHSECONDS - ${_cyber_start:-$EPOCHSECONDS} >= 3 )) &&
      _cyber_kitty_tab NONE >/dev/null 2>&1 </dev/null
  else
    printf '\e]6;1;bg;*;default\a'
  fi
}

# --- per command: tab title, busy tab, error line, done alert, jack-out line --------
_cyber_preexec() {
  _cyber_cmd="$1"
  _cyber_start=$EPOCHSECONDS
  if [[ "$CYBER_TITLES" != off ]]; then
    _cyber_here
    local cmd="${1%%$'\n'*}"
    (( ${#cmd} > 30 )) && cmd="${cmd[1,29]}…"
    _cyber_title "$REPLY · $cmd"
  fi
  _cyber_busy_start "$1"
}

_cyber_precmd() {
  local ex=$?
  if [[ "$CYBER_TITLES" != off ]]; then _cyber_here; _cyber_title "$REPLY"; fi
  _cyber_busy_stop
  [[ -z "$_cyber_cmd" ]] && return $ex          # empty Enter: nothing ran
  local cmd="$_cyber_cmd" took=$(( EPOCHSECONDS - _cyber_start ))
  local first="${${(z)cmd}[1]}"
  _cyber_cmd=""

  # jack-out line after a Claude session (20 s or longer)
  if [[ "$CYBER_JACKOUT" != off && "${first:t}" == claude ]] && (( took >= 20 )) && ! _cyber_quiet_dir; then
    _cyber_ago $took
    local line=${_cyber_jackout_lines[RANDOM % ${#_cyber_jackout_lines} + 1]}
    print -r -- $'\e[38;2;122;127;144m'"▚ ${line//\{time\}/$REPLY}"$'\e[0m'
    return $ex
  fi

  # sarcastic line on failure (not for Ctrl-C / Ctrl-Z)
  if (( ex != 0 && ex != 127 && ex != 130 && ex != 146 && ex != 148 )) && [[ "$CYBER_ERRORS" != off ]] && ! _cyber_quiet_dir; then
    print -r -- $'\e[38;2;197;0;60m✘\e[0m \e[38;2;74;78;92m'"exit $ex · ${_cyber_err_lines[RANDOM % ${#_cyber_err_lines} + 1]}"$'\e[0m'
  fi

  # small ping when a long command ends while you're in another app
  if (( took >= ${CYBER_ALERT_AFTER:-30} )) && [[ "$CYBER_ALERT" != off ]] && _cyber_term \
     && (( ! ${_cyber_no_alert[(Ie)$first]} )) && ! _cyber_quiet; then
    local front
    front=$(lsappinfo info -only name "$(lsappinfo front)" 2>/dev/null)
    if [[ "$front" != *iTerm* && "$front" != *kitty* ]]; then
      local word="Job done, choom"; (( ex != 0 )) && word="Flatlined, choom"
      local c="${cmd%%$'\n'*}"; (( ${#c} > 40 )) && c="${c[1,39]}…"
      _cyber_osc_text "$word · $c · ${took}s"
      if _cyber_kitty; then printf '\e]99;;%s\e\\' "$REPLY"   # kitty's notification code
      else printf '\e]9;%s\a' "$REPLY"; fi                       # iTerm posts the notification
      [[ "$CYBER_SOUND" != off ]] && afplay -v 0.25 "$CYBER_HOME/sounds/done.wav" &!   # very quiet blip
    fi
  fi
  return $ex
}

autoload -Uz add-zsh-hook
add-zsh-hook preexec _cyber_preexec
add-zsh-hook precmd _cyber_precmd

# --- command not found: a Night City line + "did you mean" --------------------------
if [[ "$CYBER_NOTFOUND" != off ]]; then
  command_not_found_handler() {
    local line=" · ${_cyber_cnf_lines[RANDOM % ${#_cyber_cnf_lines} + 1]}"
    _cyber_quiet_dir && line=""
    _cyber_osc_text "$1"
    print -r -- $'\e[38;2;197;0;60m✘\e[0m \e[38;2;214;226;232m'"$REPLY"$'\e[38;2;74;78;92m'": command not found$line"$'\e[0m' >&2
    local hit
    hit=$(print -rl -- ${(k)commands} ${(k)aliases} ${(k)functions} ${(k)builtins} \
          | python3 "$CYBER_HOME/shell/didyoumean.py" "$1" 2>/dev/null)
    [[ -n "$hit" ]] && print -r -- $'\e[38;2;74;78;92m  did you mean \e[38;2;243;230;0m'"$hit"$'\e[38;2;74;78;92m?\e[0m' >&2
    return 127
  }
fi

# --- rain screensaver and background switch (also: cyber rain, cyber set backdrop) ---
rain() { python3 "$CYBER_HOME/shell/rain.py" }
backdrop() { python3 "$CYBER_HOME/iterm/backdrop.py" "$@" }

# --- "jack in" blip when a new iTerm tab or window opens -----------------------------
# Only for the first shell in a tab (not nested shells, not Claude Code's own shells).
if [[ "$CYBER_SOUND" != off && -z "$CLAUDECODE" && "${SHLVL:-1}" -le 1 && -t 1 ]] && _cyber_term; then
  { _cyber_quiet || afplay -v 0.2 "$CYBER_HOME/sounds/jackin.wav" } &!
fi

# --- kitty only: show pictures in the terminal with `icat photo.png` ---------------------
_cyber_kitty && alias icat='kitten icat'

# --- Yazi (optional file browser: `cyber fetch yazi`): type y, quit and your shell lands where you browsed ---
if (( $+commands[yazi] )); then
  [[ -d "${XDG_CONFIG_HOME:-$HOME/.config}/yazi" ]] || export YAZI_CONFIG_HOME="$CYBER_HOME/extras/yazi"
  y() {
    local tmp cwd
    tmp=$(mktemp -t yazi-cwd.XXXXXX) || return
    yazi "$@" --cwd-file="$tmp"
    cwd=$(<"$tmp")
    [[ -n "$cwd" && "$cwd" != "$PWD" ]] && builtin cd -- "$cwd"
    command rm -f -- "$tmp"
  }
fi
