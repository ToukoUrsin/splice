// Path-traced plates (Blender Cycles), one lit 1962 world. The family is in the kitchen.
import React, { useEffect, useMemo, useState } from 'react'
const P = (n: string) => '/plates/' + n + '.webp'
type Snow = { x: number; y: number; w: number; h: number; n: number }
function Flakes({ s, seed = 3 }: { s: Snow; seed?: number }) {
  const f = useMemo(() => { let r0 = seed; const r = () => (r0 = (r0 * 9301 + 49297) % 233280) / 233280; return Array.from({ length: s.n }, () => ({ x: s.x + r() * s.w, d: 5 + r() * 8, del: -r() * 12, sz: 1.4 + r() * 2.6, o: 0.35 + r() * 0.5 })) }, [s, seed])
  return <div className="plate-fxbox"><svg className="plate-fx" viewBox="0 0 1920 1080" preserveAspectRatio="none" aria-hidden>
    <defs><clipPath id={'sc' + seed}><rect x={s.x} y={s.y} width={s.w} height={s.h} /></clipPath></defs>
    <g clipPath={'url(#sc' + seed + ')'}>{f.map((k, i) => <circle key={i} className="flake" cx={k.x} cy={s.y - 10} r={k.sz} fill="#e9eef3" opacity={k.o} style={{ animationDuration: k.d + 's', animationDelay: k.del + 's', ['--fall' as any]: s.h + 30 + 'px' }} />)}</g>
  </svg></div>
}
// every plate of a scene stays mounted; the current one fades in over the last
function Stack({ names, cur, over, overOp = 0, cls, children }: { names: string[]; cur: string; over?: string; overOp?: number; cls: string; children?: React.ReactNode }) {
  return <div className={'art plate ' + cls} aria-hidden>
    <div className="plate-move">
      {names.map(n => <img key={n} src={P(n)} alt="" draggable={false} className="plate-img" style={{ opacity: n === cur ? 1 : 0 }} />)}
      {over && <img src={P(over)} alt="" draggable={false} className="plate-img plate-over" style={{ opacity: overOp }} />}
      {children}
    </div>
  </div>
}
const KN = ['kitchen-1', 'kitchen-2', 'kitchen-4', 'kitchen-6']
// the six o'clock news lands: the one moving shot of the family (rendered with the plates, same scene)
function Clip({ play }: { play: boolean }) {
  const [done, setDone] = useState(false)
  useEffect(() => { if (play) setDone(false) }, [play])
  if (!play) return null
  return <video className="plate-img plate-clip" autoPlay muted playsInline preload="auto" onEnded={() => setDone(true)} onError={() => setDone(true)} style={{ opacity: done ? 0 : 1 }}>
    <source src="/clips/kitchen6.webm" type="video/webm" /><source src="/clips/kitchen6.mp4" type="video/mp4" />
  </video>
}
export function Kitchen({ glow = 0, on = false, day = false, who = ['frank', 'dorothy', 'eddie'], recorder = false, clip = false }: { glow?: number; on?: boolean; day?: boolean; who?: string[]; recorder?: boolean; top?: boolean; talk?: string; clip?: boolean }) {
  const frank = who.includes('frank')
  const cur = day ? 'kitchen-6' : recorder ? 'kitchen-1' : frank ? 'kitchen-2' : 'kitchen-4'
  const over = day || recorder ? undefined : frank ? 'kitchen-3' : 'kitchen-5'
  return <>
    <Stack names={KN} cur={cur} over={over} overOp={on ? 0.72 + 0.28 * glow : 0} cls="kitchen">{!day && <Flakes s={{ x: 1150, y: 0, w: 460, h: 235, n: 26 }} seed={3} />}<Clip play={clip && frank} /></Stack>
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
export const PLATES = [...KN, 'kitchen-3', 'kitchen-5', ...BN, 'door-1', 'door-2'].map(P)
