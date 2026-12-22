#!/bin/bash
# Claude Code status line, CyberClaude palette. Two lines:
#   Opus 5.5·high │  main*↑1          (+ the folder when the mod's red bar is off)
#   ctx ▰▰▱▱▱▱▱▱ 23% │ 5h ▰▱▱▱ 34% ↻14:00 │ 7d ▰▱▱▱ 12% ↻Mon │ $1.23 │ +120 −8 │ 12m
# Claude Code sends session info as JSON on stdin. A segment whose data is missing is left out.

input=$(cat)

# One jq pass: every field on its own line (empty when absent).
{
  read -r model; read -r effort; read -r dir; read -r pct
  read -r h5; read -r h5reset; read -r d7; read -r d7reset
  read -r cost; read -r added; read -r removed; read -r dur
} < <(LC_ALL=C jq -r '
  def t: if . == null then "" else . end;
  def resets(fmt): if . == null then ""
    else (if type == "number" then . else (sub("\\.[0-9]+"; "") | sub("\\+00:00$"; "Z") | fromdateiso8601) end
          | strflocaltime(fmt)) end;
  (.model.display_name | t),
  (.effort.level | t),
  ((.workspace.current_dir // .cwd) | t),
  (.context_window.used_percentage | t),
  (.rate_limits.five_hour.used_percentage | t),
  (.rate_limits.five_hour.resets_at | resets("%H:%M")),
  (.rate_limits.seven_day.used_percentage | t),
  (.rate_limits.seven_day.resets_at | resets("%a")),
  (.cost.total_cost_usd | t),
  (.cost.total_lines_added | t),
  (.cost.total_lines_removed | t),
  (.cost.total_duration_ms | t)
' <<<"$input" 2>/dev/null)

rgb() { printf '\033[%s38;2;%sm' "$1" "$2"; }
RED=$(rgb "1;" "197;0;60")
PINK=$(rgb "" "255;59;92")
DRED=$(rgb "" "136;4;37")
CYAN=$(rgb "" "85;234;212")
YELLOW=$(rgb "" "243;230;0")
WHITE=$(rgb "" "200;211;218")
GREY=$(rgb "" "122;127;144")
DIM=$(rgb "" "74;78;92")
R=$'\033[0m'
SEP=" ${DRED}│${R} "

# meter LABEL PERCENT CELLS [RESET]: grey label, thin bar (cyan / yellow from 70% / red from 90%), %
meter() {
  local label=$1 p=${2%.*} cells=$3 reset=$4 bar="" color=$CYAN filled i
  [ "$p" -ge 70 ] && color=$YELLOW
  [ "$p" -ge 90 ] && color=$PINK
  filled=$(( (p * cells + 50) / 100 ))
  [ "$p" -gt 0 ] && [ "$filled" -eq 0 ] && filled=1   # any use shows one cell
  [ "$filled" -gt "$cells" ] && filled=$cells
  for ((i = 0; i < cells; i++)); do
    if [ "$i" -lt "$filled" ]; then bar+="▰"; else bar+="▱"; fi
  done
  printf '%s%s%s %s%s%s %s%s%%%s' "$GREY" "$label" "$R" "$color" "$bar" "$R" "$GREY" "$p" "$R"
  [ -n "$reset" ] && printf ' %s↻%s%s' "$DIM" "$reset" "$R"
}

# ---- line 1: who and where ----------------------------------------------------
top="${RED}${model:-Claude}${R}"
[ -n "$effort" ] && top+="${DIM}·${R}${GREY}${effort}${R}"

if [ -n "$dir" ]; then
  # the folder name is on the mod's red bar right above; shown here only when that bar is off
  conf="${XDG_CONFIG_HOME:-$HOME/.config}/cyberclaude/settings.conf"
  if grep -Eq '^[[:space:]]*claude\.statusbar[[:space:]]*=[[:space:]]*off' "$conf" 2>/dev/null; then
    name=${dir##*/}
    [ "$dir" = "$HOME" ] && name="~"
    top+="${SEP}${YELLOW}${name}${R}"
  fi
  # git with a folder's own fsmonitor/hooks switched off, and no fetching (a "partial clone" can name a command
  # to fetch missing files with): a downloaded repo can't run code through the status bar
  g() { GIT_NO_LAZY_FETCH=1 GIT_ALLOW_PROTOCOL= git -c safe.bareRepository=explicit -c core.fsmonitor=false -c core.hooksPath=/dev/null -C "$dir" --no-optional-locks "$@"; }
  branch=$(g branch --show-current 2>/dev/null)
  if [ -n "$branch" ]; then
    seg="${DRED} ${R}${WHITE}${branch}${R}"
    # the * (unsaved changes) needs `git status`, which can run filter programs; a folder that sets up
    # its own filters (not your global ones, like git-lfs) is skipped instead of trusted
    # nested repos (submodules) are left out of the check; if git can't answer, skip rather than guess
    filters=$(g config --show-scope --get-regexp '^filter\.' 2>/dev/null); rc=$?
    if [ "$rc" -le 1 ] && ! printf '%s\n' "$filters" | grep -Eq '^(local|worktree)[[:space:]]'; then
      [ -n "$(g status --porcelain --untracked-files=no --ignore-submodules=all 2>/dev/null | head -1)" ] \
        && seg+="${PINK}*${R}"
    fi
    if counts=$(g rev-list --left-right --count '@{upstream}...HEAD' 2>/dev/null); then
      behind=${counts%%[[:space:]]*}; ahead=${counts##*[[:space:]]}
      [ "${ahead:-0}" -gt 0 ] && seg+="${CYAN}↑${ahead}${R}"
      [ "${behind:-0}" -gt 0 ] && seg+="${CYAN}↓${behind}${R}"
    fi
    top+="${SEP}${seg}"
  fi
fi

# ---- line 2: meters ----------------------------------------------------------
segs=()
[ -n "$pct" ] && segs+=("$(meter ctx "$pct" 8)")
[ -n "$h5" ] && segs+=("$(meter 5h "$h5" 4 "$h5reset")")
[ -n "$d7" ] && segs+=("$(meter 7d "$d7" 4 "$d7reset")")
[ -n "$cost" ] && segs+=("${WHITE}\$$(printf '%.2f' "$cost")${R}")
if [ "${added:-0}" != "0" ] || [ "${removed:-0}" != "0" ]; then
  segs+=("${CYAN}+${added:-0}${R} ${PINK}−${removed:-0}${R}")
fi
if [ -n "$dur" ]; then
  m=$(( ${dur%.*} / 60000 ))
  if [ "$m" -ge 60 ]; then t="$((m / 60))h$(printf '%02d' $((m % 60)))m"; else t="${m}m"; fi
  segs+=("${GREY}${t}${R}")
fi

printf '%s\n' "$top"
if [ ${#segs[@]} -gt 0 ]; then
  bottom=${segs[0]}
  for s in "${segs[@]:1}"; do bottom+="${SEP}${s}"; done
  printf '%s' "$bottom"
fi
