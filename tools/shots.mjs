// Screenshots of a build: node tools/shots.mjs URL OUTDIR (playwright chromium)
import { chromium } from 'playwright-core'
import fs from 'fs'
const [url, out] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true })
const b = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/chromium', args: ['--autoplay-policy=no-user-gesture-required'] })
for (const [w, h] of [[1440, 900], [390, 844]]) {
  const p = await b.newPage({ viewport: { width: w, height: h } })
  p.on('pageerror', e => console.log('pageerror', e.message))
  await p.goto(url, { waitUntil: 'networkidle' }); await p.waitForTimeout(1500)
  await p.screenshot({ path: out + '/' + w + '_01_title.png' })
  await p.getByRole('button', { name: /BEGIN/ }).click()
  for (const [t, n] of [[4000, '02_prologue'], [14000, '03_booth'], [30000, '04_edit1']]) { await p.waitForTimeout(t); await p.screenshot({ path: out + '/' + w + '_' + n + '.png' }) }
  if (process.env.FULL) {
    await p.locator('.strip').nth(3).click(); await p.waitForTimeout(800); await p.screenshot({ path: out + '/' + w + '_05_selected.png' })
    const ca = p.locator('.cutall').first(); if (await ca.count()) await ca.click({ force: true }); await p.waitForTimeout(600)
    await p.locator('button.send').first().click({ force: true })
    for (let i = 0; i < 16; i++) { await p.waitForTimeout(9000); await p.screenshot({ path: out + '/' + w + '_1' + String(i).padStart(2, '0') + '.png' }) }
  }
  await p.close()
}
await b.close()
