// Street cred: every finished run that used tools is a gig. It pays eddies and cred, and cred
// adds up to levels. Kept in the mod's own store, so it carries over between sessions.

import type { EngineInterface } from 'claude-code'

export type Cred = { xp: number; eddies: number; gigs: number }
export type Gig = { tools: number; seconds: number; passed: boolean; committed: boolean }

const KEY = 'cred'
const TITLES = ['Street Kid', 'Gonk with a Deck', 'Script Runner', 'Back-Alley Merc', 'Chrome Junkie', 'Netrunner', 'Solo', "Fixer's Favorite", 'Afterlife Regular', 'Night City Legend']

const num = (x: unknown): number => (typeof x === 'number' && Number.isFinite(x) && x > 0 ? Math.floor(x) : 0)
const tidy = (v: unknown): Cred => {
  const c = (v && typeof v === 'object' ? v : {}) as Record<string, unknown>
  return { xp: num(c.xp), eddies: num(c.eddies), gigs: num(c.gigs) }
}

/** The cred a level starts at: 0, 100, 300, 600, 1000... */
export const startOf = (level: number): number => 50 * level * (level - 1)
export const levelOf = (xp: number): number => Math.floor((1 + Math.sqrt(1 + xp / 12.5)) / 2)
/** A new title every second level. */
export const titleOf = (level: number): string => TITLES[Math.min(Math.floor((level - 1) / 2), TITLES.length - 1)] ?? ''

/** What a gig pays. Time and tools are capped, so a long run isn't worth more than a good one. */
export const payout = (g: Gig): { eddies: number; xp: number } => {
  const tools = Math.min(g.tools, 30)
  return {
    eddies: 50 + tools * 20 + Math.min(Math.round(g.seconds), 300) + (g.passed ? 250 : 0) + (g.committed ? 150 : 0),
    xp: 5 + tools + (g.passed ? 25 : 0) + (g.committed ? 15 : 0),
  }
}

export async function load($: EngineInterface): Promise<Cred> {
  return tidy(await $.store.get(KEY))
}

/** Pays a gig. Another session may be paying too, so a write that lost the race is tried again. */
export async function pay($: EngineInterface, g: Gig): Promise<{ cred: Cred; eddies: number; xp: number; isLevelUp: boolean } | undefined> {
  const won = payout(g)
  for (let i = 0; i < 5; i++) {
    const held = await $.store.get(KEY, { isVersioned: true })
    const old = tidy(held.value)
    const cred = { xp: old.xp + won.xp, eddies: old.eddies + won.eddies, gigs: old.gigs + 1 }
    const { isSet } = await $.store.set(KEY, cred, { ifVersion: held.version })
    if (isSet) return { cred, ...won, isLevelUp: levelOf(cred.xp) > levelOf(old.xp) }
  }
  return undefined
}

export const money = (n: number): string => `€$${String(n).replace(/\B(?=(\d{3})+$)/g, ',')}`

/** What /cred shows. */
export const sheet = (c: Cred): string => {
  const level = levelOf(c.xp)
  const from = startOf(level)
  const to = startOf(level + 1)
  const filled = Math.floor(((c.xp - from) / (to - from)) * 20)
  return [
    `STREET CRED · LV ${level} · ${titleOf(level)}`,
    `${'█'.repeat(filled)}${'░'.repeat(20 - filled)} ${to - c.xp} cred to LV ${level + 1}`,
    '',
    `Gigs done: ${c.gigs}`,
    `Eddies:    ${money(c.eddies)}`,
    '',
    'A run that uses tools is a gig. Passing tests and commits pay extra.',
  ].join('\n')
}
