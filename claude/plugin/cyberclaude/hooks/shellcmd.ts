// Reading shell command lines, for street cred (tests, commits) and the ICE warning.
// shortcut: a pattern match, not a shell parser, so a respelled command gets past it and quoted
// text can trip it. A reminder, never a security barrier; use permission rules for that.

const LEAD = /^(?:(?:\w+=\S*|sudo|time|xargs|npx|bunx|uv run|poetry run|pnpm exec|(?:python3?|py)(?:\s+-\d\S*)?\s+-m)\s+)+/

/** The single commands in a line: split at ; & | and new lines, heredoc bodies left out. */
export const commands = (line: string): string[] =>
  line
    .replace(/<<-?\s*['"]?(\w+)['"]?([^\n]*)\n[\s\S]*?\n\s*\1(?=\s|$)/g, '$2')
    .replace(/\s-(?:l?c|Command)\s+["']/g, '\n') // bash -c "..."
    .split(/[;&|\n]+/)
    .map(c => c.trim().replace(/^[({]\s*/, '').replace(LEAD, ''))
    .filter(Boolean)

const TEST = /^(?:(?:npm|pnpm|yarn|bun)\s+(?:run\s+)?test\b|(?:pytest|vitest|jest|rspec|phpunit|ctest|unittest)(?:\s|$)|(?:go|cargo|dotnet|deno|mvn|gradle|\.\/gradlew|claude plugin)\s+test\b)/
const COMMIT = /^git(?:\s+-[cC]\s+\S+)*\s+commit\b/
const FAILED = /\b[1-9]\d*\s+(?:tests?\s+)?(?:fail(?:ed|ures?|ing)?|errors?)\b|^(?:FAILED?|ERROR)\b|\bfailures?:\s*[1-9]/im

export const isTest = (line: string): boolean => commands(line).some(c => TEST.test(c))
export const isCommit = (line: string): boolean => commands(line).some(c => COMMIT.test(c) && !/--dry-run/.test(c))
/** Test output that reports failures: `npm test | tail` exits 0 even when tests fail. */
export const saysFailed = (output: string): boolean => FAILED.test(output)

// ---- ICE: commands that destroy work for good -------------------------------------------

// Folders every build makes again: clearing these is routine.
const THROWAWAY = new Set(['node_modules', 'dist', 'build', 'out', 'target', 'coverage', '__pycache__', '.next', '.cache', '.turbo', '.pytest_cache', '.venv'])
const isThrowaway = (target: string): boolean => {
  const parts = target.replace(/["']/g, '').replace(/\\/g, '/').replace(/\/\*?$/, '').split('/')
  const isTemp = parts[0] === '' && parts[1] === 'tmp' && parts.length > 2
  return !parts.includes('..') && (isTemp || THROWAWAY.has(parts[parts.length - 1] ?? ''))
}

const wipes = (c: string): boolean => {
  const args = c.replace(/-ErrorAction\s+\S+/gi, '').split(/\s+/).slice(1)
  const flags = args.filter(a => /^-/.test(a) || /^\/[a-z]$/i.test(a))
  const short = flags.filter(f => /^-[a-z]+$/i.test(f) && f.length < 6).join('')
  const unix = /^(?:\S*\/)?rm\s/.test(c) && (/r/i.test(short) || flags.includes('--recursive')) && (/f/.test(short) || flags.includes('--force'))
  const powershell = /^(?:remove-item|ri|rm|rmdir|rd|del)\s/i.test(c) && flags.some(f => /^-r/i.test(f)) && flags.some(f => /^-fo/i.test(f))
  const cmd = /^(?:rmdir|rd|del)\s/i.test(c) && flags.some(f => /^\/s$/i.test(f))
  if (!unix && !powershell && !cmd) return false
  const targets = args.filter(a => !flags.includes(a) && !/^\d?>/.test(a))
  return targets.length === 0 || !targets.every(isThrowaway)
}

const gitDanger = (c: string): string | undefined => {
  const [, verb, rest = ''] = /^git(?:\s+-[cC]\s+\S+)*\s+(\S+)(.*)/.exec(c) ?? []
  if (verb === 'push' && /\s(?:--force(?=\s|$)|-[a-z]*f[a-z]*(?=\s|$)|--mirror|\+\S)/.test(rest)) return 'This force push overwrites history on the remote.'
  if (verb === 'reset' && /\s--hard\b/.test(rest)) return 'This reset throws away every uncommitted change.'
  if (verb === 'clean' && /\s(?:-[a-z]*f|--force)/i.test(rest) && !/\s(?:-[a-z]*n|--dry-run)/i.test(rest)) return 'This deletes untracked files, and git has no copy of them.'
  if ((verb === 'checkout' || verb === 'restore') && /\s\.\s*$/.test(rest) && !/--staged/.test(rest)) return 'This throws away uncommitted changes in the whole folder.'
  if (verb === 'stash' && /^\s+(?:clear|drop)\b/.test(rest)) return 'This deletes stashed work.'
  return undefined
}

/** Why a command line is dangerous, in one sentence, or undefined when it isn't. */
export const danger = (line: string): string | undefined => {
  if (/\b(?:psql|mysql|mariadb|sqlite3|sqlcmd|duckdb)\b/i.test(line) && /\b(?:drop\s+(?:table|database|schema)|truncate\s+table)\b/i.test(line)) {
    return 'This deletes database tables and everything in them.'
  }
  for (const c of commands(line)) {
    if (wipes(c)) return 'This deletes files for good: no trash, no undo.'
    if (/^(?:mkfs\S*|diskpart|format-volume|clear-disk|format\s+[a-z]:)(?:\s|$)|^dd\s.*\bof=\/dev\/(?!null)/i.test(c)) return 'This wipes a whole disk.'
    const why = gitDanger(c)
    if (why) return why
  }
  return undefined
}
