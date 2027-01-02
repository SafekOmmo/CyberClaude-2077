// CyberClaude settings, shared with the shell: ~/.config/cyberclaude/settings.conf,
// written by the `cyber` command. One `key = value` per line, `#` starts a comment.
// Every Claude feature is on unless the file says `off`. Read once per session, along with
// your own lines (~/.config/cyberclaude/lines.json, from `cyber lines add`) and whether the
// session's folder is a quiet one (a .cyberquiet file in it or above it: no jokes there).

import type { EngineInterface } from 'claude-code'

import { LINES } from './lines'

export type Settings = Readonly<Record<string, string>>

/** The Claude features that tell jokes: off in a .cyberquiet folder. */
export const JOKES = ['spinner', 'done', 'hint', 'tips', 'quips', 'cred'] as const

export const parse = (text: string): Settings => {
  const out: Record<string, string> = {}
  for (const raw of text.split('\n')) {
    const line = raw.replace(/#.*/, '').trim()
    const eq = line.indexOf('=')
    if (eq > 0) out[line.slice(0, eq).trim()] = line.slice(eq + 1).trim()
  }
  return out
}

const CONTROL = /[\u0000-\u001f\u007f-\u009f]/g

/** Adds your lines after the built-in ones. Keys are paths: "welcome", "timed.monday". */
export const addLines = (target: Record<string, unknown>, mine: unknown): void => {
  if (!mine || typeof mine !== 'object' || Array.isArray(mine)) return
  for (const [path, extra] of Object.entries(mine as Record<string, unknown>)) {
    if (!Array.isArray(extra)) continue
    const parts = path.split('.')
    const last = parts.pop() ?? ''
    let node: unknown = target
    for (const part of parts) node = node && typeof node === 'object' ? (node as Record<string, unknown>)[part] : undefined
    const list = node && typeof node === 'object' ? (node as Record<string, unknown>)[last] : undefined
    if (!Array.isArray(list)) continue
    for (const x of extra) {
      const text = typeof x === 'string' ? x.replace(CONTROL, '').trim() : ''
      if (text) list.push(text)
    }
  }
}

/** The folder and every folder above it, ending with the root. Windows paths (C:\\a\\b) come back with /. */
export const parents = (dir: string): string[] => {
  const out: string[] = []
  const windows = /^([A-Za-z]:)?\\|^[A-Za-z]:/.test(dir) // on a Mac a \ can be part of a folder's name
  let d = (windows ? dir.replace(/\\/g, '/') : dir).replace(/\/+$/, '')
  while (d) {
    out.push(d)
    d = d.slice(0, Math.max(0, d.lastIndexOf('/')))
  }
  return [...out, '']
}

async function quietFolder($: EngineInterface): Promise<boolean> {
  let cwd = ''
  try {
    cwd = await $.session.cwd()
  } catch {
    return false
  }
  for (const dir of parents(cwd).slice(0, 40)) {
    try {
      await $.fs.read(`${dir}/.cyberquiet`)
      return true
    } catch {
      // not here: keep walking up
    }
  }
  return false
}

let loaded: Promise<Settings> | undefined

async function read($: EngineInterface): Promise<Settings> {
  const xdg = await $.env.get('XDG_CONFIG_HOME').catch(() => undefined)
  // the `cyber` command uses the Windows home folder, so USERPROFILE goes first (Macs don't have it)
  const home =
    (await $.env.get('USERPROFILE').catch(() => undefined)) || (await $.env.get('HOME').catch(() => undefined))
  const dir = xdg || (home ? `${home}/.config` : '')
  const s: Record<string, string> = {}
  if (dir) {
    try {
      Object.assign(s, parse(String(await $.fs.read(`${dir}/cyberclaude/settings.conf`))))
    } catch {
      // no file yet (or it can't be read): everything on
    }
    try {
      addLines(LINES as unknown as Record<string, unknown>, JSON.parse(String(await $.fs.read(`${dir}/cyberclaude/lines.json`))))
    } catch {
      // no lines of your own
    }
  }
  if (await quietFolder($)) {
    s.quiet = 'folder'
    for (const j of JOKES) s[`claude.${j}`] = 'off'
  }
  return s
}

/** The session's settings (read on first use). */
export function settings($: EngineInterface): Promise<Settings> {
  return (loaded ??= read($))
}

/** Whether `claude.<feature>` is on. */
export const on = (s: Settings, feature: string): boolean => s[`claude.${feature}`] !== 'off'
