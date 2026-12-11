import React, { useEffect, useState } from 'react'
import { engine, pieceTimeline, type Unit } from '../audio/engine'
import type { Tape } from '../game/content'
import { stats, madeTexts, heardLies, fmt, lenShown } from '../game/logic'

function bars(buf: AudioBuffer, tape: Tape, us: Unit[], n: number) {
  const d = buf.getChannelData(0), sr = buf.sampleRate
  const amp = (t: number, w: number) => { let m = 0; const a = Math.max(0, Math.floor((t - w / 2) * sr)), b = Math.min(d.length, Math.floor((t + w / 2) * sr)); for (let j = a; j < b; j += 8) m = Math.max(m, Math.abs(d[j])); return m }
  const aired = new Set(us.map(u => u.id))
  const bw = tape.dur / n
  const said = Array.from({ length: n }, (_, i) => { const t = (i + 0.5) * bw; const u = tape.units.find(x => t >= x.t0 && t <= x.t1); return { v: amp(t, bw), on: !!u && aired.has(u.id) } })
  const { tl, dur } = pieceTimeline(us), na = Math.max(1, Math.round(dur / bw))
  const heard = Array.from({ length: na }, (_, i) => { const t = (i + 0.5) * bw; const s = tl.find(x => t >= x.a && t < x.b); return { v: s ? amp(us[s.i].t0 + (t - s.a), bw) : 0, on: true } })
  const mx = Math.max(0.05, ...said.map(x => x.v))
  return { said: said.map(x => ({ ...x, v: x.v / mx })), heard: heard.map(x => ({ ...x, v: x.v / mx })) }
}
function Bars({ b, n }: { b: { v: number; on: boolean }[]; n: number }) {
  return <svg viewBox={`0 0 ${Math.max(1, b.length)} 40`} preserveAspectRatio="none" className="bars" style={{ width: (b.length / n) * 100 + '%' }} aria-hidden>
    {b.map((x, i) => <rect key={i} x={i + 0.15} width="0.7" y={20 - Math.max(0.6, x.v * 19)} height={Math.max(1.2, x.v * 38)} fill={x.on ? '#c2361f' : '#1c1a17'} opacity={x.on ? 1 : 0.28} />)}
  </svg>
}
export function Compare({ tape, us, n, label, min, max }: { tape: Tape; us: Unit[]; n: number; label: string; min: number; max: number }) {
  const whole = us.length === tape.units.length && us.every((u, i) => u.id === tape.units[i].id), all = !!tape.units.length && min < 10
  const [b, setB] = useState<ReturnType<typeof bars> | null>(null)
  useEffect(() => { engine.load(tape.url).then(buf => setB(bars(buf, tape, us, n))).catch(() => {}) }, [tape, us])
  const dur = pieceTimeline(us).dur
  return <div className="compare">
    <div className="crow"><span className="cl">{label} · SAID <i>{fmt(lenShown(pieceTimeline(tape.units).dur, min, max, all))}</i></span>{b && <Bars b={b.said} n={n} />}</div>
    <div className="crow"><span className="cl">AIRED <i>{fmt(lenShown(dur, min, max, whole && min < 10))}</i></span>{b && (b.heard.length ? <Bars b={b.heard} n={n} /> : <span className="nil">nothing</span>)}</div>
  </div>
}
const times = (n: number) => n === 1 ? <b>once</b> : n === 2 ? <b>twice</b> : <><b>{n}</b> times</>
// your night among all of them: what aired at six, at eleven-thirty, the door, the ending
function NightMap({ s1, out2, door, title, s3 }: { s1: string; out2: 'straight' | 'bent' | 'none'; door: string; title: string; s3: string }) {
  const cols: [string, [string, string][]][] = [
    ['6:00 PM', [['true', 'The truth'], ['smear', 'A smear'], ['accuse', 'His family'], ['scab', 'Go back in'], ['empty', 'The statement']]],
    ['11:30 PM', [['straight', 'As he said it'], ['bent', 'Cut again'], ['none', 'Nothing']]],
    ['12:10 AM', [['spliced', 'Spliced back'], ['refused', 'Station property'], ['signoff', 'Sign-off']]],
    ['Ending', [['THE SMEAR', 'The Smear'], ['THE STATEMENT', 'The Statement'], ['LOCKED REEL', 'Locked Reel'], ['SPLICED BACK', 'Spliced Back'], ['SIGN-OFF', 'Sign-off']]],
    ['Thu 6:00 PM', [['straight', 'As he said it'], ['confess', 'A confession'], ['cave', 'A new contract'], ['threat', 'A threat'], ['bent', 'Cut again'], ['empty', 'Read in full'], ['fired', 'Not asked back']]],
  ]
  const on = [s1, out2, door, title, s3]
  return <div className="nmap" aria-label="Your two days"><p className="nh">{s3 === 'fired' ? 'Your night · one of 195 · five endings; Hollis did not ask you back for Thursday' : 'Your two days · one of 195 · five endings, six Thursdays'}</p>
    <div className="ncols">{cols.map(([h, xs], c) => <div className="nc" key={h}><i>{h}</i>{xs.map(([k, l]) => <span key={k} className={on[c] === k ? 'on' : ''}>{l}</span>)}</div>)}</div></div>
}
export function EndCard(p: { tape3?: Tape | null; p3?: Unit[]; s3?: string | null; title3?: string; line3?: string; title: string; line: string; tape1: Tape; p1: Unit[]; tape2: Tape | null; p2: Unit[]; uncut?: boolean; bent2?: boolean; stateLine: string; s1?: string; door?: string; onAgain: () => void; onAbout: () => void }) {
  const s = stats(p.p1, p.tape1.units), s2 = p.tape2 && p.p2.length ? stats(p.p2, p.tape2.units) : null
  const q1 = heardLies(p.p1, p.tape1.units), m2 = p.tape2 && p.p2.length ? madeTexts(p.p2, p.tape2.units) : []
  // a bent 11:30 built from whole one-word lines ("I. Did. Throw.") is one sentence he never said
  const q2 = m2.length || !p.bent2 || !p.p2.length ? m2 : [p.p2.filter(u => u.spk === 'frank').map(u => u.text).join(' ')]
  const made = q1.length + q2.length
  const k3 = p.tape3 ? stats(p.p3 ?? [], p.tape3.units, 'kessler') : null, q3 = p.tape3 && p.p3?.length ? madeTexts(p.p3, p.tape3.units, 'kessler') : []
  // every made sentence is listed (up to six), so the count above always matches the list
  const allQ = [...q1.map(t => ({ at: '6:00 PM', t })), ...q2.map(t => ({ at: '11:30 PM', t })), ...q3.map(t => ({ at: 'THU 6:00', t }))], quotes = allQ.slice(0, 6)
  return <div className="end">
    <div className="endin">
      <p className="kicker">{p.tape3 ? 'ASHFORD · 14–15 NOVEMBER 1962' : 'ASHFORD · THE NIGHT OF 14 NOVEMBER 1962'}</p>
      <h1 className="etitle">{p.title}</h1>
      <p className="eline">{p.line}</p>
      {p.title3 && <><p className="ethu">THURSDAY · {p.title3}</p><p className="eline">{p.line3}</p></>}
      <Compare tape={p.tape1} us={p.p1} n={180} label="TAPE 1" min={25} max={60} />
      {p.tape2 && p.p2.length > 0 && <Compare tape={p.tape2} us={p.p2} n={180} label="TAPE 2" min={3} max={15} />}
      {p.tape2 && !p.p2.length && <p className="nil2">TAPE 2 · nothing of his went out at eleven-thirty.</p>}
      {p.tape3 && (p.p3?.length ? <Compare tape={p.tape3} us={p.p3} n={180} label="TAPE 3" min={20} max={40} /> : <p className="nil2">TAPE 3 · Hollis aired Kessler’s statement whole.</p>)}
      <ul className="stats">
        <li><b>{s.said}</b> words he said on the kitchen tape. <b>{s.heard}</b>{'\u00a0'}went out at six{p.uncut ? <>, and all <b>{s.said}</b> at one in the morning</> : ''}.</li>
        <li>He said “not” {times(s.notSaid)}. {s.notHeard ? <>Ashford heard it {times(s.notHeard)} at six</> : <>At six Ashford <b>never</b> heard it</>}{p.uncut ? <>, and {times(s.notSaid)} at one</> : ''}.</li>
        {s2 && <li><b>{s2.heard}</b>{'\u00a0'}of the <b>{s2.said}</b> words on his second tape went out at eleven-thirty{p.bent2 ? <>, cut into something he did not say</> : <>, as he said them</>}.</li>}
        <li>{made ? <>You built <b>{made}</b> {made === 1 ? 'sentence' : 'sentences'} Frank never said.</> : <>Every sentence of Frank’s that aired was one he said.</>}</li>
        {k3 && <li>{p.p3?.length ? <><b>{k3.heard}</b>{'\u00a0'}of Kessler’s <b>{k3.said}</b> words went out on Thursday{q3.length ? <>, and <b>{q3.length}</b> {q3.length === 1 ? 'sentence' : 'sentences'} he never said</> : <>, as he said them</>}.</> : <>All <b>{k3.said}</b> of Kessler’s words went out on Thursday.</>}</li>}
      </ul>
      {quotes.length > 0 && <div className="quotes"><p className="qh">Sentences never said, as Ashford heard them</p>{quotes.map((x, i) => <p key={i} className="q"><i>{x.at}</i><q>{x.t}</q></p>)}{allQ.length > quotes.length && <p className="q more">and {allQ.length - quotes.length} more</p>}</div>}
      <NightMap s1={p.s1 ?? 'empty'} out2={!p.p2.length ? 'none' : p.bent2 ? 'bent' : 'straight'} door={p.door ?? 'refused'} title={p.title} s3={p.s3 ?? (p.door === 'signoff' ? 'fired' : '')} />
      <p className="motto">Every word is his. The sentence is yours.</p>
      <div className="ebtns"><button className="send" onClick={p.onAgain}>CUT IT AGAIN</button><button className="ghost" onClick={p.onAbout}>HOW IT WAS MADE</button></div>
      <p className="small">{p.stateLine}</p>
    </div>
  </div>
}
