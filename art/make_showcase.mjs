// Writes the README's moving pictures from the mod's own drawings: node art/make_showcase.mjs
import { writeFileSync } from 'node:fs'
import { registerHooks } from 'node:module'

// The mod's files import each other without an extension, which Node needs spelled out.
registerHooks({ resolve: (name, from, next) => next(name === './palette' ? './palette.ts' : name, from) })
const hooks = '../claude/plugin/cyberclaude/hooks/'
const { SPINNERS, WIDTH, HEIGHT } = await import(hooks + 'spinners.ts')
const { city } = await import(hooks + 'scene.ts')
const { C } = await import(hooks + 'palette.ts')

const write = (name, text) => writeFileSync(new URL('../docs/screenshots/' + name, import.meta.url), text)

const W = 900, ROW = 92, SCALE = 2.6
const cards = SPINNERS.map(({ alt, source }, i) => {
  const x = 30 + (i % 2) * 435, y = 24 + Math.floor(i / 2) * ROW
  const strip = source.replace(`width="${WIDTH}" height="${HEIGHT}"`, `x="${x + 15}" y="${y + 24}" width="${WIDTH * SCALE}" height="${HEIGHT * SCALE}"`)
  return `<text x="${x + 15}" y="${y + 14}" fill="${C.grey}" font-family="monospace" font-size="14">${alt}</text>${strip}`
})
const H = 24 + Math.ceil(SPINNERS.length / 2) * ROW + 8
write('animations.svg', `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}"><rect width="${W}" height="${H}" fill="${C.ink}"/>${cards.join('')}</svg>\n`)

// The app lays this over the city so your words stay readable; the README shows it without.
const DIM = `<path fill="${C.ink}" opacity=".5" d="M0 0h1600v1000h-1600z"/>`
const bright = hour => {
  const scene = city(hour)
  if (!scene.includes(DIM)) throw new Error('the dimming layer in make_scene.py changed: update DIM')
  return scene.replace(DIM, '')
}
write('city.svg', bright(18))
for (const hour of [3, 7, 13, 21]) write(`sky-${String(hour).padStart(2, '0')}.svg`, bright(hour))
