// The desktop app's working animations: one is picked per run. The app's running line is one
// row high, so each is a 120 x 20 strip with next to no text. Plain SVG with SMIL, so they move
// without any redraws. To add one, add it to SPINNERS.

import { C } from './palette'

export const WIDTH = 120
export const HEIGHT = 20

const svg = (body: string): string =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${WIDTH}" height="${HEIGHT}" viewBox="0 0 ${WIDTH} ${HEIGHT}">${body}</svg>`

const many = (n: number, draw: (i: number) => string): string => Array.from({ length: n }, (_, i) => draw(i)).join('')
const rect = (x: number, y: number, w: number, h: number, look: string, inside = ''): string =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" ${look}>${inside}</rect>`
const move = (attribute: string, values: string, seconds: number, more = ''): string =>
  `<animate attributeName="${attribute}" values="${values}" dur="${seconds}s" ${more} repeatCount="indefinite"/>`
const word = (x: number, text: string, color: string, inside = ''): string =>
  `<text x="${x}" y="14.5" fill="${color}" font-family="monospace" font-size="12" font-weight="bold">${text}${inside}</text>`

// Breach protocol: a row of code, the selection box jumping along it.
const breach = svg(
  many(5, i => word(3 + i * 24, ['1C', '55', 'BD', 'E9', '7A'][i] ?? '', C.cyan)) +
    rect(1, 2, 19, 16, `fill="none" stroke="${C.yellow}" stroke-width="2"`, move('x', '1;49;25;97;73', 3, 'calcMode="discrete"')),
)

// Daemon upload: twelve blocks filling one by one.
const daemon = svg(
  `<path d="M1 2H119V18H7L1 12Z" fill="none" stroke="${C.red}" stroke-width="1.5"/>` +
    many(12, i => rect(9 + i * 9, 6, 6, 8, `fill="${C.pink}"`, move('opacity', '0;1;0', 2.4, `keyTimes="0;${((i + 1) / 14).toFixed(3)};0.95" calcMode="discrete"`))),
)

// Cyberdeck boot: a command typing in behind a prompt, then a cursor.
const boot = svg(
  word(2, '&gt;', C.yellow) +
    many(7, i => word(16 + i * 9, 'jack_in'[i] ?? '', C.cyan, move('opacity', '0;1;0', 3, `keyTimes="0;${((i + 1) / 12).toFixed(3)};0.94" calcMode="discrete"`))) +
    rect(84, 5, 7, 11, `fill="${C.pink}"`, move('opacity', '1;0', 1, 'calcMode="discrete"')),
)

// ICE wall: the blocks break one by one, then the wall comes back.
const ice = svg(
  many(24, i => rect(1 + (i % 12) * 10, 1 + Math.floor(i / 12) * 9.5, 8, 8, `fill="${C.cyan}"`,
    move('opacity', '0.9;0.08;0.9', 3, `keyTimes="0;${(0.1 + ((i * 7) % 24) / 32).toFixed(3)};0.96" calcMode="discrete"`))),
)

// Relic glitch: the word with red and cyan ghosts sliding apart.
const relic = svg(
  word(39, 'RELIC', C.red, move('x', '39;34;42;39', 1.7)) +
    word(39, 'RELIC', C.cyan, move('x', '39;45;36;39', 2.1)) +
    word(39, 'RELIC', C.text) +
    many(3, i => rect(6, 3 + i * 6, 108, 1.5, `fill="${i % 2 ? C.cyan : C.pink}"`, move('opacity', '0;0.8;0', 1.3 + i * 0.4))),
)

// Katana slash: a white cut and its red echo.
const cut = (d: string, color: string, width: number, begin: string): string =>
  `<path d="${d}" fill="none" stroke="${color}" stroke-width="${width}" stroke-dasharray="120 120" stroke-dashoffset="120">` +
  `${move('stroke-dashoffset', '120;0;-120;-120', 1.8, `begin="${begin}"`)}</path>`
const katana = svg(
  `<path d="M2 10H118" stroke="${C.dim}" stroke-width="1"/>` + cut('M4 17L116 3', '#FFFFFF', 2.5, '0s') + cut('M4 19L116 6', C.pink, 1.5, '0.1s'),
)

// Quickhack: an upload ring closing, and its bar.
const quickhack = svg(
  `<circle cx="10" cy="10" r="7.5" fill="none" stroke="${C.deep}" stroke-width="4"/>` +
    `<circle cx="10" cy="10" r="7.5" fill="none" stroke="${C.pink}" stroke-width="4" stroke-dasharray="47.2" transform="rotate(-90 10 10)">${move('stroke-dashoffset', '47.2;0', 2)}</circle>` +
    rect(26, 8, 92, 4, `fill="${C.deep}"`) +
    rect(26, 8, 92, 4, `fill="${C.cyan}"`, move('width', '0;92', 2)),
)

// Gig accepted: the stamp lands on the job card.
const gig = svg(
  rect(1, 1, 118, 18, `fill="none" stroke="${C.yellow}" stroke-width="1.5"`) +
    rect(1, 1, 36, 18, `fill="${C.yellow}"`) +
    word(8, 'GIG', C.ink) +
    word(45, 'ACCEPTED', C.cyan, move('opacity', '0;0;1;1;0', 2.8, 'keyTimes="0;0.3;0.35;0.9;1"')),
)

// Overheat meter: twelve bars climbing from cyan through yellow to red.
const overheat = svg(
  many(12, i => {
    const h = 6 + i * 1.1
    return rect(1 + i * 10, 19 - h, 7, h, `fill="${i < 6 ? C.cyan : i < 9 ? C.yellow : C.pink}"`,
      move('opacity', '0.18;1;0.18', 2.4, `keyTimes="0;${((i + 1) / 16).toFixed(3)};0.88" calcMode="discrete"`))
  }),
)

// Blackwall: a breathing red barrier with something pushing along behind it.
const blackwall = svg(
  many(12, i => rect(i * 10, 1, 8, 18, `fill="${i % 3 ? C.red : C.pink}"`, move('opacity', '0.2;0.9;0.4;0.7;0.2', 1.8 + ((i * 7) % 9) * 0.15))) +
    `<circle cx="60" cy="10" r="6" fill="${C.ink}">${move('cx', '12;108;12', 5)}</circle>`,
)

export const SPINNERS = [
  { alt: 'Breach protocol', source: breach },
  { alt: 'Daemon upload', source: daemon },
  { alt: 'Cyberdeck boot', source: boot },
  { alt: 'ICE wall', source: ice },
  { alt: 'Relic glitch', source: relic },
  { alt: 'Katana slash', source: katana },
  { alt: 'Quickhack ring', source: quickhack },
  { alt: 'Gig accepted', source: gig },
  { alt: 'Overheat meter', source: overheat },
  { alt: 'Blackwall', source: blackwall },
]
