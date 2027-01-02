import type { EngineInterface, On, ThemeMessageRule, ThemeSetArgs, ThemeSound, ThemeStyle } from 'claude-code'

import { makeColors } from './make-colors.js'
import { C } from './palette'
import { city, type CityEvent, type Sky } from './scene'
import { on as isOn, settings, type Settings } from './settings'

// The Claude desktop app: the same Night City, as the app's own theme. Colors for every
// surface, a moving city behind the chat, cut-corner message boxes and a few quiet sounds
// (the app plays those only after you press the speaker in the session's title bar).
// The terminal draws none of this. make-colors.js is a copy from Claude Code's
// plugin-authoring skill: copy it again when Claude Code changes its design system.

const SCENE_NAME = 'night-city'

// Dark only: there is no daytime version of Night City.
export const { theme: COLORS, problems: PROBLEMS } = makeColors({
  label: 'CyberClaude 2077',
  only: 'dark',
  roles: { accent: C.cyan, danger: C.pink, success: '#3DDC97', warning: C.yellow, pro: '#58B4F0' },
  dark: {
    gray: {
      anchors: {
        'surface-0': C.ink,
        'surface-1': '#12121A',
        'surface-2': C.panel,
        'surface-3': '#1E1E2A',
        'text-primary': C.text,
        'text-secondary': '#A9B0BF',
        'text-muted': '#8D93A6',
      },
    },
    git: { added: '#3DDC97', removed: C.pink, modified: C.yellow },
  },
})

// A box with two corners cut off, like the game's menus: fill, outline, and a bar down the left.
const chamfer = (fill: string, edge: string, bar: string): Pick<ThemeMessageRule, 'backgroundColor' | 'fill'> => ({
  backgroundColor: fill as `#${string}`, // what the words sit on: same as the drawing's middle
  fill: {
    vector: {
      viewBox: 48,
      slice: 16,
      paths: [
        { d: 'M0 0H36L48 12V48H12L0 36Z', color: edge as `#${string}` },
        { d: 'M1 1H35.6L47 12.4V47H12.4L1 35.6Z', color: fill as `#${string}` },
        { d: 'M0 0H3V39L0 36Z', color: bar as `#${string}` },
      ],
    },
  },
})

export const styleFor = (frames: boolean): ThemeStyle => ({
  Heading: { color: C.cyan as `#${string}`, fontFamily: ['code'], fontWeight: 'bold', letterSpacing: 0.5 },
  // Claude's words always get a solid panel: the city is behind them
  AssistantMessage: { ...chamfer('#0D0D14', '#2A1420', C.deep), color: C.text as `#${string}`, paddingX: 18, paddingY: 12 },
  ...(frames
    ? {
        UserMessage: { ...chamfer(C.panel, C.deep, C.red), color: C.text as `#${string}`, fontFamily: ['code'], paddingX: 18, paddingY: 12 },
        ToolUse: {
          color: '#A9B0BF',
          fontFamily: ['code'],
          backgroundColor: '#12121A',
          borderColor: '#4A0A1E',
          borderWidth: 1,
          radius: [0, 8, 0, 8],
          paddingX: 10,
          paddingY: 4,
        },
      }
    : {}),
})

// Rain on a roof, a far-off hum, and blips from an old cyberdeck.
export const SOUND: ThemeSound = {
  ambience: {
    reverb: 0.4,
    layers: [
      { wave: 'brown', drone: true, gain: 0.22, filter: { type: 'lowpass', hz: 420 } },
      { wave: 'pink', drone: true, gain: 0.07, filter: { type: 'highpass', hz: 1800 } },
      { wave: 'crackle', scatter: 3, gain: 0.06, release: 0.05, filter: { type: 'bandpass', hz: 2600 } },
      { wave: 'sine', drone: true, notes: ['D2', 'A2'], gain: 0.07, tremolo: { hz: 0.07, depth: 0.5 } },
    ],
  },
  cues: {
    send: { layers: [{ wave: 'square', notes: ['D5', 'A5'], step: 0.05, gain: 0.1, release: 0.06, filter: { type: 'lowpass', hz: 2400 } }] },
    tool: { layers: [{ wave: 'triangle', notes: ['A5'], gain: 0.07, release: 0.04 }] },
    compact: { reverb: 0.3, layers: [{ wave: 'saw', notes: ['D4'], glide: -12, gain: 0.1, release: 0.6, filter: { type: 'lowpass', hz: 1600, to: 200 } }] },
    done: { reverb: 0.3, layers: [{ wave: 'triangle', notes: ['D5', 'F5', 'A5'], step: 0.08, gain: 0.2, release: 0.3 }] },
    ask: { reverb: 0.2, layers: [{ wave: 'triangle', notes: ['A4', 'E5'], step: 0.14, gain: 0.2, release: 0.25 }] },
    error: { layers: [{ wave: 'saw', notes: ['E3', 'D#3'], step: 0.12, gain: 0.14, release: 0.2, filter: { type: 'lowpass', hz: 900 } }] },
  },
}

/** The theme for these settings. */
export const lookFor = (s: Settings): ThemeSetArgs => ({
  colors: COLORS,
  backdrop: isOn(s, 'scene')
    ? { scene: SCENE_NAME, glass: { blur: 14, tint: C.ink, opacity: 0.72 } }
    : { color: 'surface-0' },
  style: styleFor(isOn(s, 'frames')),
  ...(s.sound === 'off' ? {} : { sound: SOUND }),
})

/** Puts the look on, from register.tsx's session.start (a mod gets one such hook). Never throws. */
export async function wear($: EngineInterface): Promise<void> {
  const s = await settings($)
  if (!isOn(s, 'desktop')) return
  const look = lookFor(s)
  try {
    await $.theme.set(look)
  } catch {
    try {
      // a build without message styles or sounds refuses the whole theme: colors and city alone
      await $.theme.set({ colors: look.colors, backdrop: look.backdrop })
    } catch {
      // no themes in this build: the app keeps its own look
    }
  }
}

// The living city: the sky follows the clock, and tests set off fireworks or sirens for a while.
// A redraw swaps the drawing and restarts its motion, so it happens only when one of them changes.
const HOLD_MS: Record<CityEvent, number> = { fireworks: 20_000, police: 40_000 }
const living: { isDrawn: boolean; sky: Sky; event?: CityEvent; end?: { cancel: () => void } } = { isDrawn: false, sky: 'night' }

export const skyAt = (hour: number): Sky => (hour < 5 || hour >= 20 ? 'night' : hour < 8 ? 'dawn' : hour < 17 ? 'day' : 'dusk')
async function skyNow($: EngineInterface): Promise<Sky> {
  return skyAt(new Date(await $.clock.now()).getHours())
}

/** Something happened in the city. Nothing to do where the living city isn't drawn. */
export function happen($: EngineInterface, event: CityEvent): void {
  if (!living.isDrawn) return
  living.end?.cancel()
  living.end = $.clock.after(HOLD_MS[event], () => {
    living.event = undefined
    $.ui.invalidate('ui.render')
  })
  if (living.event === event) return
  living.event = event
  $.ui.invalidate('ui.render')
}

/** Draws the city behind the chat. */
export function desktop(on: On): void {
  on('ui.render', { component: 'Backdrop' }, async ($, e, next) => {
    if (e.props.scene !== SCENE_NAME || (e.surface !== 'desktop' && e.surface !== 'mobile')) return next(e)
    const { Svg } = $.ui.resolve(e)
    if (isOn(await settings($), 'living')) {
      living.sky = await skyNow($)
      if (!living.isDrawn) {
        living.isDrawn = true
        $.clock.every(60_000, async () => {
          if ((await skyNow($)) !== living.sky) $.ui.invalidate('ui.render')
        })
      }
    }
    return <Svg source={city(living.sky, living.event)} alt="Night City in the rain, with a pixel-art Claude on a roof" isInteractive />
  })
}
