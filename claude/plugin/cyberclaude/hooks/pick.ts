// Picking lines: random, stable-by-hash, time-aware, with {placeholders} filled.

import { LINES } from './lines'

export const pick = (list: readonly string[]): string => list[Math.floor(Math.random() * list.length)] ?? ''

/** FNV-1a: the same input always gives the same number (stable picks). */
export const hash = (s: string): number => {
  let h = 2166136261
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i)
    h = Math.imul(h, 16777619)
  }
  return h >>> 0
}

export const fill = (template: string, vars: Readonly<Record<string, string>>): string =>
  template.replace(/\{(\w+)\}/g, (all, key: string) => vars[key] ?? all)

const pad2 = (n: number): string => String(n).padStart(2, '0')
export const hhmm = (d: Date): string => `${pad2(d.getHours())}:${pad2(d.getMinutes())}`
export const DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']

/** Which set of time-aware lines fits this moment, if any (same rules as shell/welcome.py). */
export const timedSet = (d: Date): string | undefined => {
  const h = d.getHours()
  const day = d.getDay()
  if (h < 5) return 'late_night'
  if (h < 8) return 'early'
  if (day === 1 && h < 12) return 'monday'
  if (day === 5 && h >= 15) return 'friday'
  if (day === 0 || day === 6) return 'weekend'
  return undefined
}

/** One welcome line: a time-aware one 60% of the time when one fits, else a random one. */
export const welcomeLine = (d: Date, timed: boolean): string => {
  const set = timed ? timedSet(d) : undefined
  const list = set ? (LINES.timed as Record<string, unknown>)[set] : undefined
  const lines = Array.isArray(list) && Math.random() < 0.6 ? (list as string[]) : LINES.welcome
  return fill(pick(lines), { time: hhmm(d) })
}
