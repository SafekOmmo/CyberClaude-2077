// The working line, drawn whole by the mod (Claude Code's red dot goes with it):
//   ░▓█▒░ Firing up the Sandy… (12s · ↓ 1.2k tokens · esc to interrupt)
// A Raster repainted on a calm clock. Time counts from the turn's start; tokens are the
// real output count of finished steps plus an estimate (4 characters a token) for the
// step still streaming.

import { C } from './palette'

// ---- cells ------------------------------------------------------------------
// A Raster's cells are u32 triplets (glyph, fg 0xRRGGBB, bg) in base64.
// 0x01000000 is the terminal's default color; a space on it is left unpainted.

export type Cell = [number, number]
const DEFAULT = 0x01000000
const BLANK: Cell = [0x20, DEFAULT]
const B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'

const base64 = (bytes: Uint8Array): string => {
  let out = ''
  for (let i = 0; i < bytes.length; i += 3) {
    const n = ((bytes[i] ?? 0) << 16) | ((bytes[i + 1] ?? 0) << 8) | (bytes[i + 2] ?? 0)
    out += B64[(n >> 18) & 63]! + B64[(n >> 12) & 63]!
    out += i + 1 < bytes.length ? B64[(n >> 6) & 63]! : '='
    out += i + 2 < bytes.length ? B64[n & 63]! : '='
  }
  return out
}

const hex = (c: string): number => parseInt(c.slice(1), 16)
const text = (s: string, color: string): Cell[] => Array.from(s, ch => [ch.codePointAt(0) ?? 0x20, hex(color)])

const encode = (cells: Cell[], columns: number): string => {
  const words = new Uint32Array(columns * 3)
  for (let i = 0; i < columns; i++) {
    const [glyph, fg] = cells[i] ?? BLANK
    words[i * 3] = glyph
    words[i * 3 + 1] = fg
    words[i * 3 + 2] = DEFAULT
  }
  return base64(new Uint8Array(words.buffer))
}

// ---- scanner: a bright head sweeps 5 cells with a fading 2-cell trail -----------

export const SCAN_CELLS = 5
export const SCAN_MS = 200 // calm: five steps a second
export const SCAN_PATH = [0, 1, 2, 3, 4, 3, 2, 1]
const TRACK: Cell = [0x2591, 0x14635e] // ░
const HEAD: Cell = [0x2588, 0x55ead4] // █
const TRAIL: Cell[] = [
  [0x2593, 0x2a9f92], // ▓
  [0x2592, 0x1e7d73], // ▒
]

const scanner = (step: number): Cell[] => {
  const pos = SCAN_PATH[step % SCAN_PATH.length] ?? 0
  const prev = SCAN_PATH[(step + SCAN_PATH.length - 1) % SCAN_PATH.length] ?? 0
  const dir = pos > prev ? 1 : -1 // the trail follows where the head came from
  const cells: Cell[] = Array.from({ length: SCAN_CELLS }, () => TRACK)
  TRAIL.forEach((t, i) => {
    const at = pos - dir * (i + 1)
    if (at >= 0 && at < SCAN_CELLS) cells[at] = t
  })
  cells[pos] = HEAD
  return cells
}

// ---- time and tokens ------------------------------------------------------------

export const TAIL = 52 // room for " (59m 59s · ↓ 999.9k tokens · esc to interrupt)"

const fmtTime = (ms: number): string => {
  const s = Math.max(0, Math.floor(ms / 1000))
  if (s < 60) return `${s}s`
  if (s < 3600) return `${Math.floor(s / 60)}m ${s % 60}s`
  return `${Math.floor(s / 3600)}h ${Math.floor((s % 3600) / 60)}m`
}
const fmtTokens = (n: number): string => (n < 1000 ? `${n}` : `${(n / 1000).toFixed(1)}k`)

/** The main loop's current turn (subagents' turns are not counted). */
export const turn = { id: '', start: 0, doneTokens: 0, stepChars: 0, thinkMs: 0, thinkSince: 0 }

/** The desktop app's numbers: "1m 4s · 1.2k tokens · thought for 8s". */
export const stats = (now: number): string => {
  const tokens = turn.doneTokens + Math.round(turn.stepChars / 4)
  const thinking = turn.thinkMs + (turn.thinkSince ? now - turn.thinkSince : 0)
  return [
    fmtTime(now - turn.start),
    ...(tokens > 0 ? [`${fmtTokens(tokens)} tokens`] : []),
    ...(thinking >= 1000 ? [`${turn.thinkSince ? 'thinking' : 'thought'} for ${fmtTime(thinking)}`] : []),
  ].join(' · ')
}

/** What the line shows now: the render hook sets it, the clock repaints from it. */
export const work: {
  timer?: { cancel: () => void }
  requestId?: string
  fallback?: boolean // the site refused repaints in place: redraw instead
  blitOk?: boolean
  drawnAt: number
  step: number
  ticks: number
  text: string
  mode: string
  columns: number
  since: number
} = { step: 0, ticks: 0, drawnAt: 0, text: '', mode: 'requesting', columns: 0, since: 0 }

export const lineCells = (now: number): string => {
  const tokens = turn.doneTokens + Math.round(turn.stepChars / 4)
  const cells: Cell[] = [...scanner(work.step), BLANK, ...text(work.text, C.red), BLANK]
  cells.push(...text('(', C.grey), ...text(fmtTime(now - (turn.start || work.since)), C.cyan))
  if (tokens > 0) {
    const arrow = work.mode === 'requesting' ? '↑' : '↓'
    cells.push(...text(' · ', C.dim), ...text(`${arrow} ${fmtTokens(tokens)} tokens`, C.grey))
  }
  cells.push(...text(' · ', C.dim), ...text('esc to interrupt', C.grey), ...text(')', C.grey))
  return encode(cells, work.columns)
}
