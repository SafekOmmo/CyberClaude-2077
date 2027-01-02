import type { On, ThemeSetArgs } from 'claude-code'
import { type Engine, expect, mock, test } from 'claude-code/testing'

import { PROBLEMS } from './desktop'
import { checkColors } from './make-colors.js'
import { stats, turn } from './workline'

// What a session start sets, with these settings; `refuse` stands in for a build without styles.
const start = async ($: Engine, on: On, conf: string, refuse = false): Promise<ThemeSetArgs[]> => {
  const sets: ThemeSetArgs[] = []
  mock.env(on, { HOME: '/home/merc' })
  on('fs.read', (_$, e) =>
    String(e.path).replace(/\\/g, '/').endsWith('/cyberclaude/settings.conf') ? { value: conf } : { deny: 'no such file' })
  on('command.register', () => ({ value: { command: 'cyber' } }))
  on('session.cwd', () => ({ value: '/home/merc' }))
  on('session.start', (_$, e) => ({ cwd: e.cwd }))
  on('theme.set', (_$, e) => {
    const args = e as unknown as ThemeSetArgs
    sets.push(args)
    if (refuse && args.style) return { deny: 'style: not known here' }
    return { value: { isDrawn: true as const, requestId: 'theme' } }
  })
  await $.session.start({ cwd: '/home/merc', surface: 'desktop', isInteractive: true })
  return sets
}

test('the desktop app paints the colors', async () => {
  expect(PROBLEMS.filter(p => p.startsWith("Desktop won't paint"))).toEqual([])
})

test('a session start sets colors, city, message style and sound', async ($, on) => {
  const sets = await start($, on, '')
  expect(sets.length).toBe(1)
  const look = sets[0]
  // contrast notes ("1.28:1 ... it needs 1.3:1") still paint; anything else is a wrong name or value
  expect(checkColors(look?.colors).filter(p => !/it needs [\d.]+:1/.test(p))).toEqual([])
  expect(look?.backdrop?.scene).toBe('night-city')
  expect(look?.style?.UserMessage).toBeDefined()
  expect(look?.sound?.cues?.done).toBeDefined()
})

test('claude.desktop off leaves the app alone', async ($, on) => {
  expect(await start($, on, 'claude.desktop = off\n')).toEqual([])
})

test('claude.scene, claude.frames and sound off each drop their part', async ($, on) => {
  const [look] = await start($, on, 'claude.scene = off\nclaude.frames = off\nsound = off\n')
  expect(look?.backdrop).toEqual({ color: 'surface-0' })
  expect(look?.style?.UserMessage).toBeUndefined()
  expect(look?.style?.AssistantMessage).toBeDefined()
  expect(look?.sound).toBeUndefined()
})

test('a build that refuses styles still gets the colors and the city', async ($, on) => {
  const sets = await start($, on, '', true)
  expect(sets.length).toBe(2)
  expect(sets[1]?.style).toBeUndefined()
  expect(sets[1]?.sound).toBeUndefined()
  expect(sets[1]?.colors).toBeDefined()
  expect(sets[1]?.backdrop?.scene).toBe('night-city')
})

for (const surface of ['desktop', 'mobile'] as const) {
  test(`the city draws on ${surface}`, async ($, on) => {
    mock.clock(on, { now: 0 })
    const ui = await $.ui.mount({
      plugin: 'cyberclaude',
      surface,
      component: 'Backdrop',
      requestId: 'backdrop',
      props: { scene: 'night-city', plugin: 'cyberclaude', glass: false },
    })
    expect(await ui.find({ type: 'Svg' })).toBeDefined()
    await ui.unmount()
  })
}

const TOOL = { name: 'Bash', input: { command: 'ls' }, isErrored: false, isRunning: false }

test('tool rows: framed on the terminal, left to the theme on the desktop', async $ => {
  for (const [surface, boxes] of [['terminal', true], ['desktop', false]] as const) {
    const ui = await $.ui.mount({ plugin: 'cyberclaude', surface, component: 'ToolUse', props: TOOL as never })
    expect((await ui.find({ type: 'Box' })) !== undefined).toBe(boxes)
    expect(await ui.keepsBeneath()).toBe(true)
    await ui.unmount()
  }
})

test('the desktop running line: one-row animation, the line of the app, and a running time', async ($, on) => {
  mock.env(on, { HOME: '/home/merc' })
  const clock = mock.clock(on, { now: 1000 })
  on('fs.read', () => ({ deny: 'no such file' }))
  const ui = await $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'desktop',
    component: 'Spinner',
    props: { word: 'Working', message: null, suffix: '…', mode: 'thinking' },
  })
  const first = (await ui.find({ type: 'Svg' })) as { props?: { height?: number } } | undefined
  expect(first?.props?.height).toBe(20)
  expect(await ui.find({ type: 'Text', text: /^0s/ })).toBeDefined()
  await clock.advance(1000)
  await clock.advance(1000)
  expect(await ui.find({ type: 'Text', text: /^2s/ })).toBeDefined()
  expect(await ui.find({ type: 'Svg' })).toEqual(first as never) // same animation, not restarted by a new drawing
  expect(await ui.keepsBeneath()).toBe(true)
  await ui.unmount()
})

test('the numbers: time, tokens and thinking', async () => {
  Object.assign(turn, { start: 1000, doneTokens: 1200, stepChars: 400, thinkMs: 5000, thinkSince: 62_000 })
  expect(stats(65_000)).toBe('1m 4s · 1.3k tokens · thinking for 8s')
  Object.assign(turn, { doneTokens: 0, stepChars: 0, thinkMs: 0, thinkSince: 0 })
  expect(stats(4000)).toBe('3s')
})
