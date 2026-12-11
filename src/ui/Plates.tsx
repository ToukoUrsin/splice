// Path-traced plates (Blender Cycles), one lit 1962 world. The Mulvaneys were painted into the kitchen plates
// with Gemini image editing (Nano Banana Pro), from the set's own renders, so each keeps the room's light.
import React, { useMemo } from 'react'
// plate URLs carry a version so a changed plate is never served stale from a day-old cache
const PV = '3'
const P = (n: string) => '/plates/' + n + '.webp?v=' + PV
type Snow = { x: number; y: number; w: number; h: number; n: number }
function Flakes({ s, seed = 3 }: { s: Snow; seed?: number }) {
  const f = useMemo(() => { let r0 = seed; const r = () => (r0 = (r0 * 9301 + 49297) % 233280) / 233280; return Array.from({ length: s.n }, () => ({ x: s.x + r() * s.w, d: 5 + r() * 8, del: -r() * 12, sz: 1.4 + r() * 2.6, o: 0.35 + r() * 0.5 })) }, [s, seed])
  return <div className="plate-fxbox"><svg className="plate-fx" viewBox="0 0 1920 1080" preserveAspectRatio="none" aria-hidden>
    <defs><clipPath id={'sc' + seed}><rect x={s.x} y={s.y} width={s.w} height={s.h} /></clipPath></defs>
    <g clipPath={'url(#sc' + seed + ')'}>{f.map((k, i) => <circle key={i} className="flake" cx={k.x} cy={s.y - 10} r={k.sz} fill="#e9eef3" opacity={k.o} style={{ animationDuration: k.d + 's', animationDelay: k.del + 's', ['--fall' as any]: s.h + 30 + 'px' }} />)}</g>
  </svg></div>
}
// every plate of a scene stays mounted; the current one fades in over the last
function Stack({ names, cur, over, overOp = 0, overF, cls, push = false, children }: { names: string[]; cur: string; over?: string; overOp?: number; overF?: string; cls: string; push?: boolean; children?: React.ReactNode }) {
  return <div className={'art plate ' + cls} aria-hidden>
    <div className={'plate-move' + (push ? ' push' : '')}>
      {names.map(n => <img key={n} src={P(n)} alt="" draggable={false} className="plate-img" style={{ opacity: n === cur ? 1 : 0 }} />)}
      {over && <img src={P(over)} alt="" draggable={false} className="plate-img plate-over" style={{ opacity: overOp, filter: overF }} />}
      {children}
    </div>
  </div>
}
const KN = ['kitchen-1', 'kitchen-2', 'kitchen-4', 'kitchen-6']
export type Mood = 'shock' | 'relief' | 'bitter'
export function Kitchen({ glow = 0, on = false, heard = false, day = false, who = ['frank', 'dorothy', 'eddie'], recorder = false, mood = 'shock' }: { glow?: number; on?: boolean; heard?: boolean; day?: boolean; who?: string[]; recorder?: boolean; top?: boolean; talk?: string; mood?: Mood }) {
  const frank = who.includes('frank')
  const cur = day ? 'kitchen-6' : recorder ? 'kitchen-1' : frank ? 'kitchen-2' : 'kitchen-4'
  // once the piece has aired (not before): how the family takes what they heard at six, held through their reaction (the true piece, a bent one, or the company statement)
  const over = day || recorder ? undefined : frank ? (mood === 'relief' ? 'kitchen-3t' : mood === 'bitter' ? 'kitchen-3e' : 'kitchen-3') : 'kitchen-5'
  return <>
    <Stack names={KN} cur={cur} push={frank && heard && !day} over={over} overOp={(frank ? heard : on) ? 1 : 0} overF={on ? `brightness(${(0.94 + 0.08 * glow).toFixed(3)})` : undefined} cls="kitchen">{!day && <Flakes s={{ x: 1150, y: 0, w: 460, h: 235, n: 26 }} seed={3} />}</Stack>
  </>
}
const BN = ['booth-1', 'booth-2', 'booth-3', 'booth-4', 'booth-5']
export function Booth({ lamp = false, t = '11' }: { lamp?: boolean; t?: '5' | '6' | '11' | '1' }) {
  const cur = t === '5' ? 'booth-1' : t === '6' ? 'booth-5' : t === '1' ? 'booth-4' : lamp ? 'booth-3' : 'booth-2'
  return <Stack names={BN} cur={cur} cls="booth" />
}
export function Door({ open = true }: { open?: boolean }) {
  return <>
    <Stack names={['door-1', 'door-2']} cur={open ? 'door-2' : 'door-1'} cls="door">{open && <Flakes s={{ x: 700, y: 0, w: 520, h: 560, n: 40 }} seed={9} />}</Stack>
  </>
}
export const PLATES = [...KN, 'kitchen-3', 'kitchen-3t', 'kitchen-3e', 'kitchen-5', ...BN, 'door-1', 'door-2', 'frank-press', 'kessler-press'].map(P)
