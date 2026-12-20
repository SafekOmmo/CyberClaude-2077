// CyberClaude settings, shared with the shell: ~/.config/cyberclaude/settings.conf,
// written by the `cyber` command. One `key = value` per line, `#` starts a comment.
// Every Claude feature is on unless the file says `off`. Read once per session.

import type { EngineInterface } from 'claude-code'

export type Settings = Readonly<Record<string, string>>

export const parse = (text: string): Settings => {
  const out: Record<string, string> = {}
  for (const raw of text.split('\n')) {
    const line = raw.replace(/#.*/, '').trim()
    const eq = line.indexOf('=')
    if (eq > 0) out[line.slice(0, eq).trim()] = line.slice(eq + 1).trim()
  }
  return out
}

let loaded: Promise<Settings> | undefined

async function read($: EngineInterface): Promise<Settings> {
  try {
    const xdg = await $.env.get('XDG_CONFIG_HOME')
    const home = await $.env.get('HOME')
    const dir = xdg || (home ? `${home}/.config` : '')
    return dir ? parse(String(await $.fs.read(`${dir}/cyberclaude/settings.conf`))) : {}
  } catch {
    return {} // no file yet (or it can't be read): everything on
  }
}

/** The session's settings (read on first use). */
export function settings($: EngineInterface): Promise<Settings> {
  return (loaded ??= read($))
}

/** Whether `claude.<feature>` is on. */
export const on = (s: Settings, feature: string): boolean => s[`claude.${feature}`] !== 'off'
