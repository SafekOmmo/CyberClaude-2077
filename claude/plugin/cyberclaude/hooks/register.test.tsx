import type { On } from 'claude-code'
import { type Engine, expect, mock, test } from 'claude-code/testing'

import { addLines, parents } from './settings'

const PROPS = {
  version: '2.1.353',
  model: 'Opus 5.5 (high)',
  plan: 'Claude Max',
  cwd: '~/Projects/TerminalDesign',
  agent: null,
  isLive: true,
}

for (const columns of [160, 158, 130, 104, 81, 60, 40]) {
  test(`start screen draws at ${columns} columns`, async $ => {
    const ui = await $.ui.mount({
      plugin: 'cyberclaude',
      surface: 'terminal',
      component: 'Welcome',
      requestId: 'site:welcome',
      viewport: { columns, rows: 50, isFullscreen: false },
      props: PROPS,
    })

    expect(await ui.find({ type: 'Text' })).toBeDefined()
    expect(await ui.keepsBeneath()).toBe(false)
    await ui.unmount()
  })
}

test('done line draws its own Night City row', async $ => {
  const ui = await $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'terminal',
    component: 'TurnDuration',
    props: { word: 'Baked', durationMs: 72000, isExpanded: false },
  })

  expect(await ui.keepsBeneath()).toBe(false)
  await ui.unmount()
})

test('prompt hint is rewritten, engine line kept', async $ => {
  const ui = await $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'terminal',
    component: 'Placeholder',
    props: { text: null, sessionId: 'abc', file: null },
  })

  expect(await ui.keepsBeneath()).toBe(true)
  await ui.unmount()
})

const cellsOf = (el: unknown): string => String((el as { props: { cells: unknown } }).props.cells)

// Raster cells -> the line's text (u32 triplets: glyph, fg, bg).
const lineText = (cells: string): string => {
  const bin = atob(cells)
  const bytes = new Uint8Array(bin.length)
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i)
  const words = new Uint32Array(bytes.buffer)
  let out = ''
  for (let i = 0; i < words.length; i += 3) out += String.fromCodePoint(words[i] ?? 32)
  return out.trimEnd()
}

test('working line: mod draws all of it, scanner + phrase + time + esc hint, and ticks', async ($, on) => {
  const clock = mock.clock(on, { now: 1_000_000 })
  const blits: string[] = []
  on('ui.blit', (_$, e) => {
    if ('cells' in e) blits.push(lineText(e.cells))
    return { value: {} }
  })
  const ui = await $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'terminal',
    component: 'Spinner',
    props: { word: 'Sauteing', message: null, suffix: '…', mode: 'thinking' },
  })

  expect(await ui.keepsBeneath()).toBe(false) // the engine line (and its red dot) is replaced
  const first = await ui.find({ type: 'Raster' })
  expect(first).toBeDefined()
  const text = lineText(cellsOf(first))
  expect(text).toContain('… (0s · esc to interrupt)')
  expect(text).not.toContain('Sauteing')
  await clock.advance(2000)
  expect(await ui.find({ type: 'Raster' })).toBeDefined()
  // ten repaints in 2s: the scanner moves and the time counts up in place
  expect(blits.length).toBe(10)
  expect(blits.at(-1)).toContain('(2s · esc to interrupt)')
  expect(new Set(blits.map(b => b.slice(0, 5))).size).toBeGreaterThan(1)
  await ui.unmount()
})

test('working line shows a message in place of the phrase', async ($, on) => {
  mock.clock(on)
  const ui = await $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'terminal',
    component: 'Spinner',
    props: { word: 'Sauteing', message: 'Compacting conversation', suffix: '…', mode: 'requesting' },
  })
  const r = await ui.find({ type: 'Raster' })
  expect(lineText(cellsOf(r))).toContain('Compacting conversation… (0s')
  await ui.unmount()
})

test('limit warnings: past 90% each meter toasts once, with its number and reset', async ($, on) => {
  const toasts: string[] = []
  on('ui.toast', (_$, e) => {
    if (typeof e.text === 'string') toasts.push(e.text)
    return { value: undefined }
  })
  on('session.measure', (_$, e) => ({ changed: e.changed })) // stands in for the engine
  const measure = (ctx: number, h5: number) =>
    ($ as unknown as { session: { measure: (i: unknown) => Promise<unknown> } }).session.measure({
      context: { window: 200000, tokens: ctx * 2000, percent: ctx },
      rateLimits: [
        { kind: 'five_hour', percentUsed: h5, resetsAt: '2026-12-20T14:10:00' },
        { kind: 'seven_day', percentUsed: 40, resetsAt: '2026-12-24T09:00:00' },
      ],
      changed: ['context', 'rateLimits'],
    })
  await measure(50, 60)
  expect(toasts.length).toBe(0)
  await measure(91, 93)
  await measure(95, 97) // still over: no repeat
  expect(toasts.length).toBe(2)
  expect(toasts.some(t => t.startsWith('Context at 91%'))).toBe(true)
  expect(toasts.some(t => t.includes('5-hour limit at 93%') && t.includes('14:10'))).toBe(true)
})

test('start screen glitches in once, then shows everything and stays still', async ($, on) => {
  const clock = mock.clock(on)
  const ui = await $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'terminal',
    component: 'Welcome',
    requestId: 'site:welcome',
    viewport: { columns: 158, rows: 50, isFullscreen: false },
    props: PROPS,
  })
  expect(await ui.find({ type: 'Text', text: /WAKE UP SAMURAI/ })).toBeUndefined() // still glitching in
  await clock.advance(1000) // the whole reveal is 10 × 80 ms
  expect(await ui.find({ type: 'Text', text: /WAKE UP SAMURAI/ })).toBeDefined()
  const settled = JSON.stringify(await ui.findAll({ type: 'Text' }))
  await clock.advance(1000)
  expect(JSON.stringify(await ui.findAll({ type: 'Text' }))).toBe(settled) // no more motion
  await ui.unmount()
})

test('working line falls back to redraws where repainting in place is refused', async ($, on) => {
  const clock = mock.clock(on, { now: 5_000 })
  let blits = 0
  on('ui.blit', () => {
    blits += 1
    return { deny: 'not here' }
  })
  const ui = await $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'terminal',
    component: 'Spinner',
    props: { word: 'Sauteing', message: null, suffix: '…', mode: 'responding' },
  })
  await clock.advance(3000)
  expect(blits).toBe(1) // asked once, then redraws only
  const r = await ui.find({ type: 'Raster' })
  expect(lineText(cellsOf(r))).toContain('(3s · esc to interrupt)')
  await ui.unmount()
})

// Settings: a switch set to off in ~/.config/cyberclaude/settings.conf gives back
// Claude Code's own drawing.
// On Windows the engine hands paths over as C:\\home\\merc: compare them the Mac way.
const posix = (path: unknown): string => String(path).replace(/\\/g, '/').replace(/^[A-Za-z]:/, '')

const withSettings = (on: On, conf: string, env: Record<string, string> = { HOME: '/home/merc' }) => {
  mock.env(on, env)
  on('fs.read', (_$, e) => (posix(e.path).endsWith('/cyberclaude/settings.conf') ? { value: conf } : { deny: 'no such file' }))
}

test('switches: claude.workline off keeps the engine line, claude.startscreen off keeps the logo', async ($, on) => {
  withSettings(on, 'claude.workline = off\nclaude.startscreen = off  # plain logo\n')
  const spin = await $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'terminal',
    component: 'Spinner',
    props: { word: 'Sauteing', message: null, suffix: '…', mode: 'thinking' },
  })
  expect(await spin.keepsBeneath()).toBe(true)
  await spin.unmount()
  const logo = await $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'terminal',
    component: 'Welcome',
    requestId: 'site:welcome',
    viewport: { columns: 158, rows: 50, isFullscreen: false },
    props: PROPS,
  })
  expect(await logo.keepsBeneath()).toBe(true)
  await logo.unmount()
})

test('code blocks get a language tag and keep the code', async ($, on) => {
  mock.clock(on)
  const ui = await $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'terminal',
    component: 'CodeBlock',
    props: { language: 'python', source: 'print("preem")\n', isClosed: true },
  })
  expect(await ui.find({ type: 'Text', text: /▚ python/ })).toBeDefined()
  expect(await ui.keepsBeneath()).toBe(true)
  await ui.unmount()
})

test('start screen tells where the settings are', async ($, on) => {
  const clock = mock.clock(on)
  const ui = await $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'terminal',
    component: 'Welcome',
    requestId: 'site:welcome',
    viewport: { columns: 81, rows: 50, isFullscreen: false },
    props: PROPS,
  })
  await clock.advance(1000)
  expect(await ui.find({ type: 'Text', text: /\/cyber/ })).toBeDefined()
  await ui.unmount()
})

const welcome = ($: Engine, columns = 120) =>
  $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'terminal',
    component: 'Welcome',
    requestId: 'site:welcome',
    viewport: { columns, rows: 50, isFullscreen: false },
    props: PROPS,
  })

test('first start screen (nothing in the store yet) shows the tour', async ($, on) => {
  const clock = mock.clock(on)
  mock.store(on)
  const ui = await welcome($)
  await clock.advance(1000)
  expect(await ui.find({ type: 'Text', text: /first run/ })).toBeDefined()
  expect(await ui.find({ type: 'Text', text: /cyber preset minimal/ })).toBeDefined()
  await ui.unmount()
})

test('after the tour: the usual settings line, no tour', async ($, on) => {
  const clock = mock.clock(on)
  mock.store(on, { toured: true })
  const ui = await welcome($)
  await clock.advance(1000)
  expect(await ui.find({ type: 'Text', text: /first run/ })).toBeUndefined()
  expect(await ui.find({ type: 'Text', text: /in your shell/ })).toBeDefined()
  await ui.unmount()
})

test('a .cyberquiet folder (or one above) switches the jokes off', async ($, on) => {
  const clock = mock.clock(on)
  mock.store(on, { toured: true })
  mock.env(on, { HOME: '/home/merc' })
  on('session.cwd', () => ({ value: '/home/merc/work/app' }))
  on('fs.read', (_$, e) => (posix(e.path) === '/home/merc/work/.cyberquiet' ? { value: '' } : { deny: 'no such file' }))
  const done = await $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'terminal',
    component: 'TurnDuration',
    props: { word: 'Baked', durationMs: 72000, isExpanded: false },
  })
  expect(await done.keepsBeneath()).toBe(true) // the engine's own plain line
  await done.unmount()
  const ui = await welcome($)
  await clock.advance(1000)
  expect(await ui.find({ type: 'Text', text: /Jacked in\./ })).toBeDefined()
  await ui.unmount()
})

test('Windows: settings are found through USERPROFILE', async ($, on) => {
  withSettings(on, 'claude.workline = off\n', { USERPROFILE: 'C:\\Users\\merc' })
  const spin = await $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'terminal',
    component: 'Spinner',
    props: { word: 'Sauteing', message: null, suffix: '…', mode: 'thinking' },
  })
  expect(await spin.keepsBeneath()).toBe(true)
  await spin.unmount()
})

test('folders above: Mac and Windows paths', async () => {
  expect(parents('/home/merc/work')).toEqual(['/home/merc/work', '/home/merc', '/home', ''])
  expect(parents('C:\\Users\\merc')).toEqual(['C:/Users/merc', 'C:/Users', 'C:', ''])
})

test('your own lines (cyber lines add) are added after the built-in ones', async () => {
  const target = { welcome: ['built-in'], timed: { monday: ['m'] }, slogan: 'x' }
  addLines(target, { welcome: ['Mine\u001b[31m', '  ', 7], 'timed.monday': ['Mine too'], slogan: ['no'], 'nope.x': ['no'] })
  expect(target.welcome).toEqual(['built-in', 'Mine[31m'])
  expect(target.timed.monday).toEqual(['m', 'Mine too'])
  expect(target.slogan).toBe('x')
})
