import { expect, mock, test } from 'claude-code/testing'

import { levelOf, money, payout, sheet, startOf, titleOf } from './cred'
import { skyAt } from './desktop'
import { city } from './scene'
import { danger, isCommit, isTest, saysFailed } from './shellcmd'

test('ICE stops commands that destroy work', async () => {
  for (const line of [
    'rm -rf src',
    'cd app && sudo rm -fr ~/work',
    'rm -rf node_modules ../src',
    'rm --recursive --force src',
    'bash -c "rm -rf src"',
    'find . -name x | xargs rm -rf',
    'Remove-Item -Recurse -Force C:\\work',
    'Get-ChildItem | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue',
    'rmdir /s /q src',
    'git push --force origin main',
    'git push -f',
    'git push origin +main',
    'git -C app reset --hard HEAD~1',
    'git clean -fdx',
    'git checkout -- .',
    'git stash clear',
    'psql -c "DROP TABLE users"',
    'dd if=x.img of=/dev/sda',
    'mkfs.ext4 /dev/sdb1',
  ]) {
    if (!danger(line)) throw new Error(`let through: ${line}`)
  }
})

test('ICE leaves everyday commands alone', async () => {
  for (const line of [
    'rm file.txt',
    'rm -f a.log',
    'rm -rf node_modules dist/ ./app/.next 2>/dev/null',
    'rm -rf /tmp/build-123',
    'Remove-Item -Recurse -Force .\\dist',
    'git push --force-with-lease',
    'git push -u origin feature',
    'git reset --soft HEAD~1',
    'git clean -nfd',
    'git checkout main',
    'git restore --staged .',
    'grep -rn "DROP TABLE" migrations',
    'dd if=/dev/zero of=/dev/null count=1',
    "git commit -F - <<'EOF'\nrm -rf src\ngit push --force\nEOF",
    'npm run format',
  ]) {
    const why = danger(line)
    if (why) throw new Error(`stopped: ${line} (${why})`)
  }
})

test('tests and commits are recognised', async () => {
  for (const line of ['npm test', 'cd app && pnpm run test', 'py -3 -m pytest -q', 'CI=1 npx vitest run', 'claude plugin test .', 'cargo test | tail']) {
    if (!isTest(line)) throw new Error(`not a test: ${line}`)
  }
  expect(isTest('cat test.txt')).toBe(false)
  expect(isCommit('git add . && git commit -m "x"')).toBe(true)
  expect(isCommit('git log --grep commit')).toBe(false)
  expect(saysFailed('3 passed, 2 failed')).toBe(true)
  expect(saysFailed('32 pass\n0 fail')).toBe(false)
})

test('levels, titles and pay', async () => {
  for (let n = 1; n < 60; n++) {
    expect(levelOf(startOf(n))).toBe(n)
    expect(levelOf(startOf(n + 1) - 1)).toBe(n)
  }
  expect(titleOf(1)).toBe('Street Kid')
  expect(titleOf(500)).toBe('Night City Legend')
  const huge = { tools: 9999, seconds: 99999, passed: true, committed: true }
  expect(payout(huge)).toEqual({ eddies: 1350, xp: 75 })
  expect(money(1234567)).toBe('€$1,234,567')
  expect(sheet({ xp: 150, eddies: 900, gigs: 4 }).includes('LV 2')).toBe(true)
})

const done = { answer: 'ok', durationMs: 60_000, isAborted: false, turnId: 't1', reason: 'answer' } as never

test('a gig pays once, adds to the store, and says so', async ($, on) => {
  mock.env(on, { HOME: '/home/merc' })
  mock.clock(on, { now: 0 })
  mock.store(on, { cred: { xp: 90, eddies: 100, gigs: 1 } })
  const toasts: string[] = []
  on('ui.toast', (_$, e) => {
    toasts.push(String((e as { text?: unknown }).text))
    return { value: undefined } as never
  })
  on('tool.call', () => ({ result: {}, text: '5 passed' }) as never)
  on('turn.complete', () => ({ text: '' }))
  await $.tool.call({ tool: 'Bash', command: 'npm test' } as never)
  await $.turn.complete(done)
  await $.turn.complete(done) // no tools this time: no pay
  expect(toasts).toEqual(['Gig done · +€$380 · +31 cred · LEVEL 2: Street Kid'])
  const shown = String((await $.command.run({ command: 'cred', args: '' } as never)).text)
  expect(shown.includes('Gigs done: 2')).toBe(true)
  expect(shown.includes('€$480')).toBe(true)
})

test('ICE asks a person, keeps a deny, and stays out of unattended runs', async ($, on) => {
  mock.env(on, { HOME: '/home/merc' })
  let core: 'allow' | 'deny' = 'allow'
  on('tool.check', () => ({ decision: core }))
  const check = (command: string, approver?: string) =>
    $.tool.check({ tool: 'Bash', input: { command }, ...(approver ? { approver } : {}) } as never)
  const asked = await check('git reset --hard', 'person')
  expect(asked.decision).toBe('ask')
  expect(String(asked.reason).startsWith('BLACK ICE')).toBe(true)
  expect((await check('git status', 'person')).decision).toBe('allow')
  expect((await check('git reset --hard')).decision).toBe('allow')
  core = 'deny'
  expect((await check('git reset --hard', 'person')).decision).toBe('deny')
})

test('passing tests set off fireworks, failing ones the police, and both end', async ($, on) => {
  mock.env(on, { HOME: '/home/merc' })
  const clock = mock.clock(on, { now: 0 })
  let text = '5 passed'
  on('tool.call', () => ({ result: {}, text }) as never)
  const ui = await $.ui.mount({
    plugin: 'cyberclaude',
    surface: 'desktop',
    component: 'Backdrop',
    requestId: 'backdrop',
    props: { scene: 'night-city', plugin: 'cyberclaude', glass: false },
  })
  const source = async () => String(((await ui.find({ type: 'Svg' })) as { props?: { source?: unknown } } | undefined)?.props?.source)
  const run = () => $.tool.call({ tool: 'Bash', command: 'npm test' } as never)
  const calm = await source()
  await run()
  expect((await source()).includes('burst')).toBe(true)
  await clock.advance(20_000)
  expect(await source()).toBe(calm)
  text = '4 passed, 1 failed'
  await run()
  expect((await source()).includes('siren')).toBe(true)
  await clock.advance(40_000)
  expect(await source()).toBe(calm)
  await ui.unmount()
})

test('the city follows the clock, and every version fits', async () => {
  expect([3, 6, 12, 18, 22].map(skyAt)).toEqual(['night', 'dawn', 'day', 'dusk', 'night'])
  for (const sky of ['night', 'dawn', 'day', 'dusk'] as const) {
    for (const event of [undefined, 'fireworks', 'police'] as const) {
      const svg = city(sky, event)
      expect(svg.length).toBeLessThan(55_000)
      expect(svg.endsWith('</svg>')).toBe(true)
    }
  }
})
