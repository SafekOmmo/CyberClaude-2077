// The desktop app's working animations: one is picked per turn. Plain SVG with SMIL,
// so they move without any redraws. To add one, add it to SPINNERS.

import { C } from './palette'

const svg = (body: string): string =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="200" height="56" viewBox="0 0 200 56"><rect width="200" height="56" rx="8" fill="${C.ink}"/>${body}</svg>`

const many = (n: number, draw: (i: number) => string): string => Array.from({ length: n }, (_, i) => draw(i)).join('')

// Breach protocol: a code matrix with the selection box jumping between cells.
const HEX = ['1C', '55', 'BD', 'E9', '7A', 'FF']
const breach = svg(
  many(15, i => `<text x="${52 + (i % 5) * 24}" y="${15 + Math.floor(i / 5) * 16}" fill="${C.cyan}" font-family="monospace" font-size="12" text-anchor="middle">${HEX[(i * 5) % 6]}</text>`) +
    `<rect x="40" y="3" width="24" height="16" fill="none" stroke="${C.yellow}" stroke-width="2">` +
    `<animate attributeName="x" values="40;88;88;136;136;40" dur="3s" calcMode="discrete" repeatCount="indefinite"/>` +
    `<animate attributeName="y" values="3;3;19;19;35;3" dur="3s" calcMode="discrete" repeatCount="indefinite"/></rect>`,
)

// Daemon upload: twelve blocks filling one by one.
const daemon = svg(
  `<text x="100" y="20" fill="${C.yellow}" font-family="monospace" font-size="11" text-anchor="middle">UPLOADING DAEMON` +
    `<animate attributeName="opacity" values="1;0.4;1" dur="0.8s" repeatCount="indefinite"/></text>` +
    `<path d="M30 30H170V46H38L30 38Z" fill="none" stroke="${C.red}" stroke-width="1.5"/>` +
    many(12, i =>
      `<rect x="${40 + i * 10.5}" y="34" width="7" height="8" fill="${C.red}" opacity="0">` +
      `<animate attributeName="opacity" values="0;1;0" keyTimes="0;${((i + 1) / 14).toFixed(3)};0.95" dur="2.4s" calcMode="discrete" repeatCount="indefinite"/></rect>`),
)

// Cyberdeck boot: three log lines typing in, then a cursor.
const boot = svg(
  ['&gt; jack_in', '&gt; ice: bypassed', '&gt; daemon ready']
    .map((t, i) =>
      `<text x="30" y="${16 + i * 14}" fill="${i === 2 ? C.yellow : C.cyan}" font-family="monospace" font-size="11" opacity="0">${t}` +
      `<animate attributeName="opacity" values="0;1;0" keyTimes="0;${(i + 1) / 5};0.92" dur="3s" calcMode="discrete" repeatCount="indefinite"/></text>`)
    .join('') +
    `<rect x="30" y="49" width="8" height="3" fill="${C.red}"><animate attributeName="opacity" values="1;0" dur="0.6s" calcMode="discrete" repeatCount="indefinite"/></rect>`,
)

// ICE wall: the blocks break one by one, then the wall comes back.
const ice = svg(
  many(24, i => {
    const at = (i * 7) % 24
    return `<rect x="${40 + (i % 8) * 15}" y="${6 + Math.floor(i / 8) * 15}" width="13" height="13" fill="${C.cyan}">` +
      `<animate attributeName="opacity" values="0.9;0;0.9" keyTimes="0;${(0.1 + at / 32).toFixed(3)};0.96" dur="2.4s" calcMode="discrete" repeatCount="indefinite"/></rect>`
  }),
)

// Relic glitch: split red and cyan frames, flickering scan bars over the word.
const frame = (color: string, values: string, dur: string): string =>
  `<rect x="86" y="8" width="28" height="40" fill="none" stroke="${color}" stroke-width="3">` +
  `<animate attributeName="x" values="${values}" dur="${dur}" repeatCount="indefinite"/></rect>`
const relic = svg(
  frame(C.red, '86;80;94;86', '0.3s') +
    frame(C.cyan, '86;92;78;86', '0.4s') +
    many(5, i =>
      `<rect x="40" y="${6 + i * 10}" width="120" height="3" fill="${i % 2 ? C.red : C.cyan}" opacity="0">` +
      `<animate attributeName="opacity" values="0;0;0.9;0" dur="${(0.7 + i * 0.13).toFixed(2)}s" repeatCount="indefinite"/>` +
      `<animate attributeName="x" values="40;60;20;40" dur="${(0.5 + i * 0.09).toFixed(2)}s" repeatCount="indefinite"/></rect>`) +
    `<text x="100" y="33" fill="${C.yellow}" font-family="monospace" font-size="14" text-anchor="middle">RELIC` +
    `<animate attributeName="opacity" values="1;0.2;1;0.6;1" dur="0.9s" repeatCount="indefinite"/></text>`,
)

// Katana slash: a white cut and its red echo across two characters.
const cut = (d: string, color: string, width: number, begin: string): string =>
  `<path d="${d}" stroke="${color}" stroke-width="${width}" stroke-dasharray="160 160" stroke-dashoffset="160">` +
  `<animate attributeName="stroke-dashoffset" values="160;0;-160;-160" dur="1.4s" begin="${begin}" repeatCount="indefinite"/></path>`
const katana = svg(
  `<text x="100" y="36" fill="${C.grey}" font-family="monospace" font-size="22" text-anchor="middle">切断</text>` +
    cut('M30 50L170 6', '#FFFFFF', 3, '0s') +
    cut('M30 54L170 10', C.pink, 1.5, '0.08s'),
)

// Quickhack ring: an upload circle closing around the word.
const quickhack = svg(
  `<circle cx="100" cy="28" r="21" fill="none" stroke="${C.deep}" stroke-width="6"/>` +
    `<circle cx="100" cy="28" r="21" fill="none" stroke="${C.pink}" stroke-width="6" stroke-dasharray="132" transform="rotate(-90 100 28)">` +
    `<animate attributeName="stroke-dashoffset" values="132;0" dur="2s" repeatCount="indefinite"/></circle>` +
    `<text x="100" y="32" fill="${C.cyan}" font-family="monospace" font-size="11" text-anchor="middle">HACK` +
    `<animate attributeName="opacity" values="1;0.3;1" dur="0.5s" repeatCount="indefinite"/></text>`,
)

// Gig accepted: a job card, the stamp landing, a bar running under it.
const gig = svg(
  `<rect x="40" y="3" width="120" height="44" fill="none" stroke="${C.yellow}" stroke-width="2"/>` +
    `<rect x="40" y="3" width="120" height="14" fill="${C.yellow}"/>` +
    `<text x="100" y="14" fill="${C.ink}" font-family="monospace" font-size="11" text-anchor="middle">NEW GIG</text>` +
    `<text x="100" y="37" fill="${C.cyan}" font-family="monospace" font-size="14" text-anchor="middle">ACCEPTED` +
    `<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.3;0.35;0.9;1" dur="2.5s" repeatCount="indefinite"/></text>` +
    `<rect x="40" y="50" width="0" height="2" fill="${C.pink}"><animate attributeName="width" values="0;120" dur="2.5s" repeatCount="indefinite"/></rect>`,
)

// Overheat meter: fourteen bars climbing from cyan through yellow to red.
const overheat = svg(
  many(14, i =>
    `<rect x="${30 + i * 10}" y="12" width="7" height="32" fill="${i < 7 ? C.cyan : i < 11 ? C.yellow : C.pink}" opacity="0.15">` +
    `<animate attributeName="opacity" values="0.15;1;0.15" keyTimes="0;${((i + 1) / 20).toFixed(3)};0.85" dur="2.2s" calcMode="discrete" repeatCount="indefinite"/></rect>`),
)

// Blackwall: a breathing red barrier, a scan line, and something pushing through.
const blackwall = svg(
  many(20, i =>
    `<rect x="${i * 10}" y="0" width="9" height="56" fill="${i % 3 ? C.deep : C.pink}" opacity="0.2">` +
    `<animate attributeName="opacity" values="0.2;0.9;0.4;0.7;0.2" dur="${(1 + ((i * 7) % 9) * 0.15).toFixed(2)}s" begin="${(i * 0.05).toFixed(2)}s" repeatCount="indefinite"/></rect>`) +
    `<rect x="0" y="26" width="200" height="2" fill="#FFFFFF"><animate attributeName="y" values="3;51;14;42;3" dur="3s" repeatCount="indefinite"/></rect>` +
    `<circle cx="100" cy="28" r="5" fill="${C.ink}"><animate attributeName="r" values="3;12;3" dur="2s" repeatCount="indefinite"/></circle>`,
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
