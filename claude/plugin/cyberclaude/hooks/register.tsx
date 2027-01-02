import type { Register } from 'claude-code'

import { CLAUDE, LETTERS_WIDTH, TITLE_B, TITLE_B_M, TITLE_B_S, type Picture, type Run } from './art'
import { levelOf, load, money, pay, sheet, titleOf, type Cred } from './cred'
import { desktop, happen, wear } from './desktop'
import { LINES } from './lines'
import { C } from './palette'
import { DAYS, fill, hash, hhmm, pick, welcomeLine } from './pick'
import { on as isOn, settings, type Settings } from './settings'
import { danger, isCommit, isTest, saysFailed } from './shellcmd'
import { HEIGHT, SPINNERS, WIDTH } from './spinners'
import { lineCells, SCAN_CELLS, SCAN_MS, SCAN_PATH, stats, TAIL, turn, work } from './workline'

// CyberClaude: a Night City skin for Claude Code. Each feature below has a switch,
// `claude.<name>` in ~/.config/cyberclaude/settings.conf (the `cyber` command writes it).

// Title sizes, largest first, each with the width of its letters: it is centred on the
// letters, and the 2077 box hangs off to the right.
const TITLES: Array<[Picture, number]> = [
  [TITLE_B, LETTERS_WIDTH.full],
  [TITLE_B_M, LETTERS_WIDTH.m],
  [TITLE_B_S, LETTERS_WIDTH.s],
]
const SEP = '\u{E0B0}' // powerline arrow (Nerd Font)

// ---- start screen reveal ----------------------------------------------------------
// Once per session the art glitches in, top to bottom, in under a second; then it is still.
// Each frame is a redraw ($.ui.invalidate), so nothing depends on repainting in place.

const REVEAL_FRAMES = 10
const REVEAL_MS = 80
const reveal: { frame: number; timer?: { cancel: () => void } } = { frame: -1 }

// Row y at frame f: blank (not reached yet), glitched (near the front, or a stray flicker),
// or as drawn. Blank rows keep their height, so nothing below jumps.
const glitchRows = (rows: Run[][], frame: number, salt: string): Run[][] => {
  if (frame < 0 || frame >= REVEAL_FRAMES) return rows
  const front = Math.ceil(((frame + 1) / (REVEAL_FRAMES - 2)) * rows.length)
  return rows.map((row, y) => {
    if (y >= front) return []
    const roll = hash(`${salt}${y}:${frame}`)
    const glitched = y >= front - 2 || (frame < REVEAL_FRAMES - 2 && roll % 6 === 0)
    if (!glitched) return row
    const shift = (roll % 5) - 2 // -2..2 columns
    const tint = roll % 2 === 0 ? C.cyan : C.red
    const out: Run[] = row.map(([text, fg, bg]) => [text, fg === null ? null : tint, bg === null ? null : C.deep])
    const lead = out[0]
    if (lead && lead[1] === null && lead[2] === null && /^ *$/.test(lead[0])) {
      out[0] = [' '.repeat(Math.max(0, lead[0].length + shift)), null, null]
    }
    return out
  })
}

// ---- limit warnings -------------------------------------------------------------------

const WARN_AT = 90
const warned = new Set<string>()
const resetText = (kind: string, iso?: string): string => {
  const d = iso ? new Date(iso) : undefined
  if (!d || Number.isNaN(d.getTime())) return 'later'
  return kind === 'seven_day' ? (DAYS[d.getDay()] ?? 'later') : hhmm(d)
}

// ---- the mod ------------------------------------------------------------------------

// First start screen after installing: three lines on where the switches are, then never again.
const TOUR: Run[][] = [
  [['▚ first run · ', C.yellow, null], ['three things worth knowing', C.grey, null]],
  [['cyber', C.cyan, null], [' in your shell: every switch (', C.dim, null], ['/cyber', C.cyan, null], [' here lists them)', C.dim, null]],
  [['cyber preset minimal', C.cyan, null], [': keep the colors, drop the jokes', C.dim, null]],
  [['touch .cyberquiet', C.cyan, null], [': no jokes in that folder (work, screen shares)', C.dim, null]],
]

export const register: Register = on => {
  desktop(on) // the desktop app's look, in desktop.tsx

  let line = '' // the start screen's line: one per session, stable while it redraws
  let tour: boolean | undefined // shows the tour this session (decided once)

  // Status bar state (see the StatusLine hook at the end).
  let cwd = ''
  let startedAt = 0
  let tools = 0
  let lastSeconds = 0

  // Street cred: what this gig has earned so far, and the totals (read on first use).
  let gig = { tools: 0, passed: false, committed: false }
  let cred: Cred | undefined

  // Session start: the /cyber and /cred commands, the folder for the status bar, and the desktop look.
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'cyber', description: 'CyberClaude: which features are on, and how to change them' })
    await $.command.register({ name: 'cred', description: 'CyberClaude: your street cred, level and eddies' })
    cwd = await $.session.cwd()
    await wear($)
    return next(e)
  })

  on('command.run', { command: 'cyber' }, async $ => {
    const s = await settings($)
    const rows = FEATURES.map(([key, what]) => `  ${isOn(s, key) ? '●' : '○'} ${key.padEnd(12)} ${what}`)
    return {
      text: [
        'CyberClaude features in Claude Code (● on, ○ off):',
        ...rows,
        ...(s.quiet === 'folder' ? ['', 'This folder has a .cyberquiet file (here or above), so the jokes are off.'] : []),
        '',
        'Change them with the `cyber` command in your shell, e.g. `cyber off claude.glitch`,',
        'or run `cyber` alone for the full menu. Presets: `cyber preset minimal` (colors, no',
        'jokes), `quiet` (no sounds, pings or pop-ups), `full`. Your own lines: `cyber lines`.',
        'Changes show in the next Claude session.',
      ].join('\n'),
    }
  })

  on('command.run', { command: 'cred' }, async $ => ({
    text: isOn(await settings($), 'cred') ? sheet(await load($)) : 'Street cred is off here. Switch it on with `cyber on claude.cred`.',
  }))

  // Black ICE: a command that destroys work for good is put to you first, in auto mode too.
  // Where nobody can be asked (claude -p) an ask would be a refusal, so the verdict stands.
  for (const tool of ['Bash', 'PowerShell']) {
    on('tool.check', { tool }, async ($, e, next) => {
      const verdict = await next(e)
      if (verdict.decision === 'deny' || e.approver === undefined || !isOn(await settings($), 'ice')) return verdict
      const why = danger(String((e.input as { command?: unknown } | null)?.command ?? ''))
      return why ? { decision: 'ask', reason: `BLACK ICE: ${why}` } : verdict
    })
  }

  // Start screen: Claude centred, the largest CYBERCLAUDE title that fits, then the
  // slogan, the info line, a (time-aware) line and where the settings are.
  on('ui.render', { component: 'Welcome' }, async ($, e, next) => {
    const s = await settings($)
    if (!isOn(s, 'startscreen')) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    const p = e.props
    const cols = e.viewport?.columns ?? 120
    if (!line) line = s.quiet === 'folder' ? 'Jacked in.' : welcomeLine(new Date(), s['welcome.timed'] !== 'off')
    if (tour === undefined) {
      tour = false
      try {
        if (!(await $.store.get('toured'))) {
          tour = true
          await $.store.set('toured', true)
        }
      } catch {
        // no store here: skip the tour
      }
    }

    const blank = (n: number): Run => [' '.repeat(Math.max(0, n)), null, null]
    const widthOf = (row: Run[]) => row.reduce((w, [text]) => w + text.length, 0)
    const draw = (rows: Run[][], key: string) =>
      rows.map((row, y) => (
        <Text key={`${key}${y}`} wrap="truncate">
          {row.length === 0
            ? ' '
            : row.map(([text, fg, bg], i) => (
                <Text key={`c${i}`} color={fg ?? undefined} backgroundColor={bg ?? undefined}>
                  {text}
                </Text>
              ))}
        </Text>
      ))
    const centred = (runs: Run[], key: string) => draw([[blank(Math.floor((cols - widthOf(runs)) / 2)), ...runs]], key)

    // the first live draw starts the reveal; each frame asks for a redraw
    if (p.isLive && reveal.frame < 0 && isOn(s, 'glitch')) {
      reveal.frame = 0
      reveal.timer = $.clock.every(REVEAL_MS, () => {
        reveal.frame += 1
        if (reveal.frame >= REVEAL_FRAMES) reveal.timer?.cancel()
        $.ui.invalidate('ui.render')
      })
    }
    const frame = p.isLive && reveal.frame >= 0 ? reveal.frame : REVEAL_FRAMES
    const textShown = frame >= REVEAL_FRAMES - 2

    const left = Math.max(0, Math.floor((cols - CLAUDE.width) / 2))
    const hero = glitchRows(cols >= CLAUDE.width ? CLAUDE.rows.map(row => [blank(left), ...row]) : [], frame, 'h')
    const fit = TITLES.find(([pic]) => pic.width <= cols)
    const title: Run[][] = fit
      ? fit[0].rows.map(row => [blank(Math.min(Math.floor((cols - fit[1]) / 2), cols - fit[0].width)), ...row])
      : [[blank(Math.floor((cols - 18) / 2)), ['▚ CYBERCLAUDE ', C.yellow, null], ['2077', C.cyan, null]]]

    // info line: version ◆ model ◆ plan ◆ folder (◆ agent)
    const dot: Run = ['  ◆  ', C.deep, null]
    let info: Run[] = [
      [`v${p.version}`, C.dim, null],
      dot,
      [p.model || 'booting…', C.yellow, null],
      ...(p.plan ? [dot, [p.plan, C.text, null] as Run] : []),
      ...(p.cwd ? [dot, [p.cwd, C.text, null] as Run] : []),
      ...(p.agent ? [dot, [p.agent, C.red, null] as Run] : []),
    ]
    if (widthOf(info) > cols - 2) info = info.slice(0, 3)
    const rule = Math.max(0, Math.min(cols - 2, Math.max(widthOf(info), line.length) + 4))
    const help: Run[] = [['settings: ', C.dim, null], ['cyber', C.cyan, null], [' in your shell · ', C.dim, null], ['/cyber', C.cyan, null], [' here', C.dim, null]]

    return (
      <Box flexDirection="column" paddingTop={1}>
        {draw(hero, 'h')}
        <Text> </Text>
        {draw(glitchRows(title, frame + 2, 't'), 't')}
        <Text> </Text>
        {centred(textShown ? [[`▸ ${LINES.slogan}`, C.cyan, null]] : [], 's')}
        {centred(textShown ? [['━'.repeat(rule), C.deep, null]] : [], 'r')}
        {centred(textShown ? info : [], 'i')}
        {centred(textShown ? [[line, C.grey, null]] : [], 'l')}
        {tour ? (
          <Box flexDirection="column" paddingTop={1}>
            {TOUR.map((row, i) => centred(textShown ? row : [], `tour${i}`))}
          </Box>
        ) : (
          centred(textShown ? help : [], 'k')
        )}
      </Box>
    )
  })

  // Count the main turn's time and tokens for the working line.
  on('turn.start', async ($, e, next) => {
    if (e.agentId === undefined) {
      Object.assign(turn, { id: e.turnId, start: await $.clock.now(), doneTokens: 0, stepChars: 0, thinkMs: 0, thinkSince: 0 })
    }
    return next(e)
  })

  on('turn.step', async function* ($, e, next) {
    const stream = next(e)
    if (e.agentId !== undefined || e.turnId !== turn.id) {
      return yield* stream
    }
    turn.stepChars = 0
    const thought = async () => {
      if (turn.thinkSince) turn.thinkMs += (await $.clock.now()) - turn.thinkSince
      turn.thinkSince = 0
    }
    for await (const c of stream) {
      if (c.kind === 'thinking') turn.thinkSince ||= await $.clock.now()
      else if (c.kind === 'text' || c.kind === 'input') await thought()
      if (c.kind === 'text' || c.kind === 'thinking') turn.stepChars += c.text.length
      else if (c.kind === 'input') turn.stepChars += c.json.length
      yield c
    }
    const r = await stream.result
    await thought()
    turn.doneTokens += r.usage?.output_tokens ?? Math.round(turn.stepChars / 4)
    turn.stepChars = 0
    return r
  })

  // Working line: Night City words (claude.spinner); on the terminal the mod draws the
  // whole line with the scanner (claude.workline), repainted on a calm clock.
  let spinner: number | undefined // the desktop app's animation: one per run
  let ticker: { cancel: () => void } | undefined // redraws its numbers once a second
  let idle = 0 // seconds since it was last drawn
  on('ui.render', { component: 'Spinner' }, async ($, e, next) => {
    const s = await settings($)
    const word = isOn(s, 'spinner') ? (LINES.spinner[hash(e.props.word) % LINES.spinner.length] ?? e.props.word) : e.props.word
    if (e.surface !== 'terminal' || !isOn(s, 'workline')) {
      const line = await next(e.props.message !== null ? e : { ...e, props: { ...e.props, word } })
      if (e.surface !== 'desktop' || !isOn(s, 'desktop') || !isOn(s, 'workline')) return line
      // Beside the app's own words, and no taller than its one row: anything taller breaks the
      // running panel. The app leaves its time and tokens out there, so they are drawn here.
      const { Box, Svg, Text } = $.ui.resolve(e)
      const now = await $.clock.now()
      turn.start ||= now
      idle = 0
      ticker ??= $.clock.every(1000, () => {
        idle += 1
        if (idle <= 3) return $.ui.invalidate('ui.render')
        ticker?.cancel() // not drawn for a while: the run is over
        ticker = undefined
      })
      spinner ??= Math.floor(Math.random() * SPINNERS.length)
      const spin = SPINNERS[spinner]!
      return (
        <Box flexDirection="row" alignItems="center" gap={1}>
          <Box flexShrink={0}>
            <Svg source={spin.source} alt={spin.alt} width={WIDTH} height={HEIGHT} />
          </Box>
          {line}
          <Text color={C.grey} wrap="truncate">{stats(now)}</Text>
        </Box>
      )
    }

    const { Box, Raster } = $.ui.resolve(e)
    const requestId = e.requestId
    const now = await $.clock.now()
    const text = (e.props.message ?? word) + e.props.suffix
    Object.assign(work, { text, mode: e.props.mode, columns: SCAN_CELLS + 1 + text.length + TAIL, drawnAt: work.ticks })

    if (work.timer === undefined || work.requestId !== requestId) {
      work.timer?.cancel()
      work.requestId = requestId
      work.since = now
      work.timer = $.clock.every(SCAN_MS, async () => {
        work.step = (work.step + 1) % SCAN_PATH.length
        work.ticks += 1
        const stop = () => {
          work.timer?.cancel()
          work.timer = undefined
        }
        if (work.fallback) {
          // Repainting in place was refused here: redraw once a second instead (the time
          // still counts). No redraw for 2s means the line is gone: stop.
          if (work.ticks - work.drawnAt > 10) return stop()
          if (work.ticks % 5 === 0) $.ui.invalidate('ui.render')
          return
        }
        const cells = lineCells(await $.clock.now())
        // A refusal can come back as { deny } or as a thrown error: both count.
        const r = await $.ui
          .blit({ requestId, key: 'cyber-work', cells, columns: work.columns, rows: 1 })
          .catch((err: unknown) => ({ deny: String(err) }))
        if (work.requestId !== requestId) return
        if (r.deny === undefined) work.blitOk = true
        else if (work.blitOk) stop() // it worked before, so the line is gone
        else work.fallback = true // refused from the start: this site takes redraws only
      })
    }

    // marginTop: Claude Code's own line keeps one blank row above it; so does this one.
    return (
      <Box marginTop={1}>
        <Raster key="cyber-work" columns={work.columns} rows={1} cells={lineCells(now)} />
      </Box>
    )
  })

  // Empty prompt hint: same pick for the whole session.
  on('ui.render', { component: 'Placeholder' }, async ($, e, next) => {
    if (!isOn(await settings($), 'hint')) return next(e)
    return next({ ...e, props: { ...e.props, text: LINES.hints[hash(e.props.sessionId) % LINES.hints.length] ?? null } })
  })

  // Line after each reply: "✓ Gig done in 12s".
  on('ui.render', { component: 'TurnDuration' }, async ($, e, next) => {
    if (e.props.isExpanded || e.props.waitingFor || !isOn(await settings($), 'done')) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    const total = Math.round(e.props.durationMs / 1000)
    const time = total >= 60 ? `${Math.floor(total / 60)}m ${total % 60}s` : `${total}s`
    return (
      <Box>
        <Text color={C.cyan}>{'✓ '}</Text>
        <Text color={C.yellow}>{LINES.done[hash(e.props.word) % LINES.done.length] ?? e.props.word}</Text>
        <Text color={C.grey}>{` in ${time}`}</Text>
      </Box>
    )
  })

  // Tips under the spinner: same advice, street voice.
  on('ui.tip', async ($, e, next) => {
    if (!isOn(await settings($), 'tips')) return next(e)
    const i = Math.floor(Math.random() * LINES.tips.length)
    return { id: `cyber-tip-${i}`, text: LINES.tips[i] ?? '', label: 'Intel' }
  })

  // Limit warnings: past 90%, each meter toasts once per session.
  on('session.measure', async ($, e, next) => {
    if (isOn(await settings($), 'warnings')) {
      const warn = (key: 'ctx' | 'five_hour' | 'seven_day', percent: number | undefined, at: string) => {
        if (percent === undefined || percent < WARN_AT || warned.has(key)) return
        warned.add(key)
        $.ui.toast(fill(pick(LINES.warnings[key]), { p: String(Math.round(percent)), at }), { timeoutMs: 8000 })
      }
      warn('ctx', e.context.percent, '')
      for (const r of e.rateLimits) {
        if (r.kind === 'five_hour' || r.kind === 'seven_day') warn(r.kind, r.percentUsed, resetText(r.kind, r.resetsAt))
      }
    }
    return next(e)
  })

  // Memory-wipe quips after /compact and /clear.
  on('session.compact', async ($, e, next) => {
    const r = await next(e)
    if (e.agentId === undefined && e.trigger !== 'precompute' && isOn(await settings($), 'quips')) {
      $.ui.toast(pick(LINES.wipe.compact))
    }
    return r
  })

  on('session.load', async ($, e, next) => {
    const r = await next(e)
    const cleared = e.id === undefined && (e.messages?.length ?? -1) === 0
    if (cleared && r.skip === undefined && isOn(await settings($), 'quips')) $.ui.toast(pick(LINES.wipe.clear))
    return r
  })

  // Code blocks: a dark-red bar down the left and a cyan language tag on top.
  on('ui.render', { component: 'CodeBlock' }, async ($, e, next) => {
    if (!e.props.isClosed || e.surface !== 'terminal' || !isOn(await settings($), 'codeframes')) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    const block = await next(e)
    return (
      <Box flexDirection="column">
        <Text color={C.cyan}>{`▚ ${(e.props.language || '').replace(/[\u0000-\u001f\u007f-\u009f]/g, '').slice(0, 24) || 'code'}`}</Text>
        <Box flexDirection="row">
          <Box width={1} flexShrink={0} backgroundColor={C.deep} />
          <Box paddingLeft={1} flexDirection="column" flexGrow={1}>
            {block}
          </Box>
        </Box>
      </Box>
    )
  })

  // Frames: your prompts in a rounded dark-red box, tool calls in a quieter one.
  // The desktop look styles the app's own rows instead, so these stay out of its way there.
  const styled = (surface: string, s: Settings) => surface === 'desktop' && isOn(s, 'desktop')

  on('ui.render', { component: 'UserMessage' }, async ($, e, next) => {
    const s = await settings($)
    if (e.props.origin.kind !== 'composer' || e.props.isExpanded || !isOn(s, 'frames') || styled(e.surface, s)) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box borderStyle="round" borderColor={C.deep} backgroundColor={C.panel} paddingX={1}>
        <Text color={C.cyan} bold>{'◈ '}</Text>
        <Text color={C.text}>{e.props.text}</Text>
      </Box>
    )
  })

  on('ui.render', { component: 'ToolUse' }, async ($, e, next) => {
    const s = await settings($)
    if (!isOn(s, 'frames') || styled(e.surface, s)) return next(e)
    const { Box } = $.ui.resolve(e)
    const row = await next(e)
    const color = e.props.isErrored ? C.pink : e.props.isRunning ? C.cyan : C.deep
    return (
      <Box borderStyle="round" borderColor={color} backgroundColor={C.panel} paddingX={1}>
        {row}
      </Box>
    )
  })

  // Status bar: folder + ready/working powerline above the status line's own rows.
  on('prompt.submit', async ($, e, next) => {
    startedAt = await $.clock.now()
    tools = 0
    return next(e)
  })
  on('tool.call', async ($, e, next) => {
    tools += 1
    gig.tools += 1
    const r = await next(e)
    // Tests and commits pay extra, and the desktop city reacts to tests.
    const line = e.tool === 'Bash' || e.tool === 'PowerShell' ? String((e as { command?: unknown }).command ?? '') : ''
    const inBackground = (r.result as { backgroundTaskId?: string } | null | undefined)?.backgroundTaskId !== undefined
    if (!line || r.deny !== undefined || inBackground) return r
    const text = r.text ?? ''
    if (!r.isError && isCommit(line)) gig.committed = true
    if (isTest(line)) {
      // an error without an exit code is a run that was stopped or refused, not a failed test
      if (saysFailed(text) || (r.isError && /exit code/i.test(text))) {
        gig.passed = false
        happen($, 'police')
      } else if (!r.isError) {
        gig.passed = true
        happen($, 'fireworks')
      }
    }
    return r
  })
  on('turn.complete', async ($, e, next) => {
    lastSeconds = Math.round(((await $.clock.now()) - startedAt) / 1000)
    if (e.agentId !== undefined) return next(e)
    spinner = undefined
    const done = gig
    gig = { tools: 0, passed: false, committed: false }
    if (e.reason === 'error') happen($, 'police')
    if (e.reason === 'answer' && done.tools > 0 && isOn(await settings($), 'cred')) {
      try {
        const won = await pay($, { ...done, seconds: e.durationMs / 1000 })
        if (won) {
          cred = won.cred
          const level = levelOf(cred.xp)
          $.ui.toast(`Gig done · +${money(won.eddies)} · +${won.xp} cred${won.isLevelUp ? ` · LEVEL ${level}: ${titleOf(level)}` : ''}`)
        }
      } catch {
        // no store here: this gig goes unpaid
      }
    }
    return next(e)
  })
  on('ui.render', { component: 'StatusLine' }, async ($, e, next) => {
    const s = await settings($)
    if (e.props.isManaged || !isOn(s, 'statusbar')) return next(e)
    if (isOn(s, 'cred')) cred ??= await load($).catch(() => undefined)
    const { Box, Text } = $.ui.resolve(e)
    const folder = cwd.split(/^[A-Za-z]:|^\\\\/.test(cwd) ? /[\\/]/ : '/').filter(Boolean).pop() ?? '~'
    const busy = e.props.isWorking
    const state = busy
      ? { bg: C.deep, fg: C.text, label: tools > 0 ? ` working · ${tools} ${tools === 1 ? 'tool' : 'tools'} ` : ' working ' }
      : { bg: C.cyan, fg: C.ink, label: lastSeconds > 0 ? ` ready · last ${lastSeconds}s ` : ' ready ' }
    // the status command's own lines (with their colors) go under the bar
    const command = e.props.text ? await next(e) : null
    return (
      <Box flexDirection="column">
        <Box>
          <Text backgroundColor={C.red} color={C.text} bold>{` ${folder} `}</Text>
          <Text backgroundColor={state.bg} color={C.red}>{SEP}</Text>
          <Text backgroundColor={state.bg} color={state.fg} bold>{state.label}</Text>
          <Text color={state.bg}>{SEP}</Text>
          {cred ? <Text color={C.yellow}>{` LV ${levelOf(cred.xp)} `}</Text> : null}
        </Box>
        {command}
      </Box>
    )
  })
}

// What /cyber lists: each Claude feature's switch and what it does.
const FEATURES: Array<[string, string]> = [
  ['startscreen', 'pixel-art start screen'],
  ['glitch', 'start screen glitches in'],
  ['spinner', 'Night City words while working'],
  ['workline', 'scanner working line (time, tokens)'],
  ['done', '"Gig done in 12s" after each reply'],
  ['hint', 'Night City hint in the empty prompt'],
  ['tips', 'tips in street voice'],
  ['warnings', 'pop-up past 90% of a limit'],
  ['quips', 'pop-up after /compact and /clear'],
  ['codeframes', 'bar and language tag on code blocks'],
  ['frames', 'boxes around prompts and tool calls'],
  ['statusbar', 'folder + ready/working bar'],
  ['cred', 'street cred and eddies for finished gigs (/cred)'],
  ['ice', 'asks you before commands that destroy work'],
  ['desktop', 'desktop app: colors, message boxes, sounds'],
  ['scene', 'desktop app: moving Night City behind the chat'],
  ['living', 'desktop app: the city follows the time and your tests'],
]
