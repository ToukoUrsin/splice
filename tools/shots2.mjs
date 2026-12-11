// Night walk-through screenshots: node tools/shots2.mjs URL OUTDIR
import { chromium } from 'playwright-core'
import fs from 'fs'
const [url, out] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true })
const b = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/chromium', args: ['--autoplay-policy=no-user-gesture-required'] })
const shot = (p, n) => p.screenshot({ path: out + '/' + n + '.png' })
async function door(w, h) {
  const p = await b.newPage({ viewport: { width: w, height: h } })
  await p.goto(url, { waitUntil: 'networkidle' })
  await p.evaluate(() => localStorage.setItem('splice.ck.v1', JSON.stringify({ stage: 'door', round: 0, p1: [], p2: [] })))
  await p.reload({ waitUntil: 'networkidle' }); await p.waitForTimeout(1200)
  await p.getByRole('button', { name: /CONTINUE/ }).click()
  await p.waitForTimeout(2600); await shot(p, w + '_door_card'); await p.waitForTimeout(2500); await shot(p, w + '_door')
  await p.getByRole('button', { name: /SIGN-OFF/ }).click()
  for (let i = 0; i < 6; i++) { await p.waitForTimeout(4000); await shot(p, w + '_signoff_' + i) }
  await p.close()
}
async function night() {
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } })
  await p.goto(url, { waitUntil: 'networkidle' }); await p.waitForTimeout(1000)
  await p.getByRole('button', { name: /BEGIN/ }).click(); await p.waitForTimeout(48000)
  await p.locator('button.send').first().click({ force: true })
  for (let i = 0; i < 30; i++) { await p.waitForTimeout(10000); await shot(p, 'night_' + String(i).padStart(2, '0')) }
  await p.close()
}
await Promise.all([door(1440, 900).then(() => door(390, 844)), night()])
await b.close()
