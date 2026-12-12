// The editing deck: the tape as word strips, a razor, a trim bin, the clock and the budget.
import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { engine, pieceTimeline, type Unit, type PieceHandle, type Handle, type MusicState } from '../audio/engine'
import { FX, NAMES, type Tape } from '../game/content'
import { fmt, lenShown } from '../game/logic'
import { Reel } from './Art'

export type Trim = { key: number; ids: string[] }
export type DeckProps = {
  tape: Tape; label: string; sub: string; sendLabel: string; hint: string
  budget: { min: number; max: number }
  clock: { start: number; end: number; real: number }
  cues: { at: number; scene: string }[]
  check: (dur: number, us: Unit[]) => { note: string; scene?: string } | null
  // an edit the budget lets through anyway (the whole tape, uncut)
  allow?: (us: Unit[]) => boolean
  musicFor: (us: Unit[]) => MusicState
  say: (id: string) => void
  onSend: (us: Unit[], auto: boolean) => void
  onEdit?: (kind: string, n: number) => void
  // resume: the piece as it stood, and a callback on every change
  initial?: string[]
  elapsed0?: number
  onChange?: (ids: string[]) => void
  onClock?: (elapsed: number) => void
  // shown in the last seconds when the piece is out of budget
  lateNote?: string
  // the clock stops while a cut-scene covers the bench
  paused?: boolean
}
let trimKey = 1
const MUS = 0.2
const hm = (m: number) => { const h = Math.floor(m / 60) % 24, mm = Math.floor(m % 60); return { t: (((h + 11) % 12) + 1) + ':' + String(mm).padStart(2, '0'), ap: h >= 12 ? 'PM' : 'AM' } }
export const fitTo = (us: Unit[], max: number) => { const { tl } = pieceTimeline(us); return us.filter((_, i) => tl[i].b <= max + 0.01) }

function Wave({ pk }: { pk?: number[] }) {
  if (!pk || !pk.length) return null
  const n = pk.length
  return <svg className="wv" viewBox={`0 0 ${n} 20`} preserveAspectRatio="none" aria-hidden>{pk.map((v, i) => { const h = Math.min(1, v * 1.3) * 19; return h < 1.2 ? null : <rect key={i} x={i + 0.3} y={10 - h / 2} width="0.4" height={h} fill="currentColor" /> })}</svg>
}

export function Deck(p: DeckProps) {
  const byId = useMemo(() => Object.fromEntries(p.tape.units.map(u => [u.id, u])) as Record<string, Unit>, [p.tape])
  const [piece, setPiece] = useState<string[]>(() => p.initial ?? p.tape.units.map(u => u.id))
  const [bin, setBin] = useState<Trim[]>(() => {
    if (!p.initial) return []
    const on = new Set(p.initial), out: Trim[] = []; let run: string[] = []
    p.tape.units.forEach(u => { if (on.has(u.id)) { if (run.length) out.push({ key: trimKey++, ids: run }); run = [] } else run.push(u.id) })
    if (run.length) out.push({ key: trimKey++, ids: run })
    return out
  })
  const [hist, setHist] = useState<{ piece: string[]; bin: Trim[] }[]>([])
  const [sel, setSel] = useState<number | null>(null)
  const [held, setHeld] = useState<number | null>(null)
  const heldRef = useRef(held); heldRef.current = held
  const [play, setPlay] = useState<{ id: string | null; pos: number | null } | null>(null)
  const [peaks, setPeaks] = useState<Record<string, number[]>>({})
  const [elapsed, setElapsed] = useState(0)
  const [note, setNote] = useState('')
  const [binOpen, setBinOpen] = useState(false)
  const coarse = useMemo(() => typeof matchMedia !== 'undefined' && matchMedia('(pointer: coarse)').matches, [])
  const ph = useRef<PieceHandle | null>(null), raf = useRef(0), loopH = useRef<Handle | null>(null), sent = useRef(false), joinT = useRef(0)
  const units = useMemo(() => piece.map(id => byId[id]), [piece, byId])
  const firsts = useMemo(() => new Set(p.tape.units.filter((u, i) => !i || p.tape.units[i - 1].ans !== u.ans).map(u => u.id)), [p.tape])
  useEffect(() => { p.onChange?.(piece) }, [piece])
  const tl = useMemo(() => pieceTimeline(units), [units])
  const pRef = useRef(p); pRef.current = p
  const unitsRef = useRef(units); unitsRef.current = units

  useEffect(() => {
    let live = true
    engine.load(p.tape.url).then(buf => { if (!live) return; const o: Record<string, number[]> = {}; for (const u of p.tape.units) o[u.id] = engine.peaks(buf, u.t0, u.t1, Math.max(5, Math.round((u.t1 - u.t0) * 15))); setPeaks(o) }).catch(() => {})
    return () => { live = false }
  }, [p.tape])

  const stopPlay = useCallback(() => {
    ph.current?.stop(0.04); ph.current = null; cancelAnimationFrame(raf.current); setPlay(null)
    loopH.current?.stop(0.25); loopH.current = null; if (engine.ready) engine.duck(MUS, 0.5)
  }, [])
  const startPlay = useCallback(async (us: Unit[], from = 0, to?: number, preview = false) => {
    stopPlay(); if (!us.length) return
    engine.duck(0.03, 0.15)
    const h = await engine.playPiece(pRef.current.tape.url, us, { from, to }); ph.current = h
    const end = Math.min(to ?? h.dur, h.dur)
    engine.play(FX('reel_loop'), { loop: true, gain: 0.1 }).then(x => { if (ph.current === h && !loopH.current) loopH.current = x; else x.stop(0) }).catch(() => {})
    const tick = () => {
      if (ph.current !== h) return
      const pos = from + engine.now() - h.start
      if (pos >= end + 0.05) { stopPlay(); return }
      let id: string | null = null
      for (const s of h.timeline) if (pos >= s.a - 0.02 && pos < s.b + 0.05) id = us[s.i].id
      setPlay({ id, pos: preview ? null : pos }); raf.current = requestAnimationFrame(tick)
    }
    raf.current = requestAnimationFrame(tick)
  }, [stopPlay])
  useEffect(() => () => { stopPlay() }, [stopPlay])

  // live score: the music bends as he does
  const ms = p.musicFor(units)
  useEffect(() => { engine.setMusicState(ms) }, [ms])

  // clock, Hollis on the intercom, auto-send at the deadline
  useEffect(() => {
    // the clock runs on while you work; it stops only while a cut-scene covers the bench
    let t0 = performance.now() - (pRef.current.elapsed0 ?? 0) * 1000, last = performance.now(); const fired = new Set<number>(); let lastSave = 0
    const iv = window.setInterval(() => {
      const now = performance.now(); if (pRef.current.paused) t0 += now - last; last = now
      const el = (now - t0) / 1000; setElapsed(el)
      if (el - lastSave > 2) { lastSave = el; pRef.current.onClock?.(el) }
      const P = pRef.current, gm = P.clock.start + (P.clock.end - P.clock.start) * Math.min(1, el / P.clock.real)
      P.cues.forEach((c, i) => { if (gm >= c.at && !fired.has(i)) { fired.add(i); P.say(c.scene) } })
      if (el >= P.clock.real && !sent.current) send(true)
    }, 250)
    return () => clearInterval(iv)
  }, [])

  const commit = (np: string[], nb: Trim[]) => { setHist(h => [...h.slice(-60), { piece, bin }]); setPiece(np); setBin(nb); setNote('') }
  const joinReplay = (np: string[], i: number, k = 0) => {
    const us = np.map(id => byId[id]); if (!us.length) { stopPlay(); return }
    const { tl: t, dur } = pieceTimeline(us)
    const a = i < us.length ? t[i].a : dur, b = k ? t[Math.min(i + k - 1, us.length - 1)].b : a
    const from = Math.max(0, a - 1.6), to = Math.min(dur, Math.max(b + 1.4, from + 2.8), from + 7)
    const my = ++joinT.current
    setTimeout(() => { if (my === joinT.current) startPlay(us, from, to) }, 230)
  }
  const cutAt = (i: number, n = 1) => {
    const ids = piece.slice(i, i + n), np = [...piece.slice(0, i), ...piece.slice(i + n)]
    commit(np, [...bin, { key: trimKey++, ids }]); setSel(null); setHeld(null)
    engine.play(FX('razor'), { gain: 0.9 }); p.onEdit?.('cut', n); joinReplay(np, i)
  }
  const insertAt = (i: number) => {
    const t = bin.find(b => b.key === held); if (!t) return
    const np = [...piece.slice(0, i), ...t.ids, ...piece.slice(i)]
    commit(np, bin.filter(b => b.key !== held)); setHeld(null); setSel(null)
    engine.play(FX('splice'), { gain: 0.9 }); p.onEdit?.('splice', t.ids.length); joinReplay(np, i, t.ids.length)
  }
  const undo = () => {
    const last = hist[hist.length - 1]; if (!last) return
    setHist(h => h.slice(0, -1)); setPiece(last.piece); setBin(last.bin); setSel(null); setHeld(null); stopPlay()
    engine.play(FX('sliver'), { gain: 0.6 }); p.onEdit?.('undo', 1)
  }
  const send = (auto: boolean) => {
    if (sent.current) return
    const P = pRef.current, us = unitsRef.current, d = pieceTimeline(us).dur
    if (!auto && !P.allow?.(us)) { const r = P.check(d, us); if (r) { setNote(r.note); if (r.scene) P.say(r.scene); return } }
    sent.current = true; stopPlay()
    // out of time and out of bounds: Hollis pulls the fader and nothing of yours airs
    const ok = P.allow?.(us), out = (d > P.budget.max || (d > 0 && d < P.budget.min)) && !ok
    P.onSend(out ? (auto ? [] : fitTo(us, P.budget.max)) : us, auto)
  }
  const toggle = () => { if (play) stopPlay(); else if (units.length) startPlay(units, sel != null && tl.tl[sel] ? tl.tl[sel].a : 0) }
  // an empty reel has nothing to play: the transport goes back to PLAY
  useEffect(() => { if (!units.length && play) stopPlay() }, [units.length])

  // keys: space play, x/delete cut, z undo, esc drop, arrows move
  const keyRef = useRef<(e: KeyboardEvent) => void>(() => {})
  keyRef.current = (e: KeyboardEvent) => {
    if ((e.target as HTMLElement)?.tagName === 'INPUT') return
    const k = e.key
    if (k === ' ') { e.preventDefault(); toggle() }
    else if ((k === 'x' || k === 'X' || k === 'Delete' || k === 'Backspace') && sel != null) { e.preventDefault(); cutAt(sel) }
    else if (k === 'z' || k === 'Z') { e.preventDefault(); undo() }
    else if (k === 'Escape') { setSel(null); setHeld(null) }
    else if (k === 'ArrowRight' || k === 'ArrowLeft') {
      e.preventDefault(); const n = sel == null ? 0 : Math.max(0, Math.min(piece.length - 1, sel + (k === 'ArrowRight' ? 1 : -1)))
      if (piece.length) { setSel(n); startPlay([units[n]], 0, undefined, true) }
    }
  }
  useEffect(() => { const h = (e: KeyboardEvent) => keyRef.current(e); window.addEventListener('keydown', h); return () => window.removeEventListener('keydown', h) }, [])

  const gm = p.clock.start + (p.clock.end - p.clock.start) * Math.min(1, elapsed / p.clock.real)
  const clk = hm(gm), left = p.clock.real - elapsed
  const d = tl.dur, whole = !!p.allow?.(units), over = d > p.budget.max && !whole, under = d < p.budget.min && d > 0
  const scale = Math.max(d, p.budget.max * 1.3)
  const holding = held != null

  // group the piece into runs by answer: a new block where another voice starts, where an answer ends, or where one begins (a trim spliced into the middle of an answer stays in it), so "cut all" never takes two answers
  const groups: { start: number; ids: string[] }[] = []
  piece.forEach((id, i) => { const u = byId[id], prev = i ? byId[piece[i - 1]] : null; if (!prev || prev.spk !== u.spk || (prev.ans !== u.ans && (prev.last || firsts.has(id)))) groups.push({ start: i, ids: [] }); groups[groups.length - 1].ids.push(id) })
  const slot = (i: number, end = false) => <span key={'s' + i + (end ? 'e' : '')} className="slot" role={holding ? 'button' : undefined} aria-label={holding ? (end && i > 0 ? 'Splice here, after “' + byId[piece[i - 1]].text + '”' : i < piece.length ? 'Splice here, before “' + byId[piece[i]].text + '”' : 'Splice here, at the end') : undefined} onClick={e => { e.stopPropagation(); if (holding) insertAt(i) }} />

  return <div className={'deck' + (holding ? ' holding' : '') + (left < 30 ? ' late' : '') + (p.budget.max < 30 ? ' short' : '')} onClick={() => { setSel(null) }}>
    <header className="deck-top">
      <div className="slug"><b>{p.label}</b><span>{p.sub}</span></div>
      <div className="clock" aria-label="station clock"><span className="hm">{clk.t}</span><span className="ap">{clk.ap}</span></div>
      <div className="sendbox">
        <div className={'len' + (over ? ' over' : under ? ' under' : ' ok')} aria-live="polite">{fmt(lenShown(d, p.budget.min, p.budget.max, whole))}<small> / {fmt(p.budget.max)}</small></div>
        <button className={'send' + (over || under ? ' off' : '')} aria-label={p.sendLabel + (over ? ': too long, cut more first' : under ? ': too short, splice something back first' : '')} title={over ? 'Too long: cut more first' : under ? 'Too short: splice something back first' : undefined} onClick={e => { e.stopPropagation(); send(false) }}>{p.sendLabel}</button>
      </div>
    </header>
    <div className="transport" onClick={e => e.stopPropagation()}>
      <Reel spin={!!play} size={64} dur={1.6} />
      <div className="tbtns">
        <button className="tb" onClick={toggle} aria-label={play ? 'Stop' : 'Play the piece'}>{play ? '■ STOP' : '▶ PLAY'}</button>
        <button className="tb" onClick={undo} disabled={!hist.length}>↶ UNDO</button>
        <span className={'score ' + ms} title="The music follows what you make him say">SCORE · {ms === 'true' ? 'STRAIGHT' : ms === 'bent' ? 'BENT' : 'BROKEN'}</span>
      </div>
      <Reel spin={!!play} size={64} dur={1.6} />
      <svg className="meter" viewBox={`0 0 ${scale} 10`} preserveAspectRatio="none" aria-hidden onClick={e => { const r = (e.currentTarget as SVGSVGElement).getBoundingClientRect(); startPlay(units, Math.min(d, ((e.clientX - r.left) / r.width) * scale)) }}>
        <rect x="0" y="0" width={scale} height="10" fill="#0e0c0a" />
        {tl.tl.map((s, i) => <rect key={i} x={s.a} y={units[i].spk === 'frank' ? 1.5 : 3} width={Math.max(0.05, s.b - s.a)} height={units[i].spk === 'frank' ? 7 : 4} fill={play?.id === units[i].id ? '#e6a03a' : units[i].spk === 'frank' ? '#8b6440' : units[i].offmic ? '#a88f5a' : '#6d665c'} />)}
        <rect x={p.budget.min} y="0" width={scale * 0.002} height="10" fill="#ede4d055" />
        <rect x={p.budget.max} y="0" width={scale * 0.004} height="10" fill="#c2361f" />
        {play?.pos != null && <rect x={play.pos} y="0" width={scale * 0.003} height="10" fill="#ede4d0" />}
      </svg>
    </div>
    <div className={'hint' + (note ? ' warn' : '') + (sel != null && !holding && piece[sel] ? ' picked' : '')} onClick={e => e.stopPropagation()}>
      <span aria-live="polite">{note || (left < 20 && (over || under) && p.lateNote ? p.lateNote : holding ? (coarse ? 'Now tap a gap in the tape to splice the trim in.' : 'Now click a gap in the tape to splice the trim in. Esc to put it back.') : sel != null && piece[sel] ? <>Selected: <q>{byId[piece[sel]].text}</q></> : (coarse ? p.hint.replace(/^Click/, 'Tap') : p.hint))}</span>
      {sel != null && !holding && piece[sel] && <span className="tools">
        <button onClick={e => { e.stopPropagation(); startPlay(units, tl.tl[sel].a) }}>▶ FROM HERE</button>
        <button className="cut" onClick={e => { e.stopPropagation(); cutAt(sel) }}>✂ CUT</button>
      </span>}
    </div>
    <div className={'bench' + (bin.length ? '' : ' nobin')}>
      <div className="tape" role="list">
        {groups.map(g => {
          const u0 = byId[g.ids[0]]
          return <div className="grp" key={g.start + ':' + g.ids[0]} role="listitem">
            <span className="tag"><span>{NAMES[u0.spk]}{u0.offmic ? ' · off mic' : ''}</span>
              {<button className="cutall" title={g.ids.length > 1 ? 'Cut this whole answer' : 'Cut this line'} aria-label={'Cut all of ' + NAMES[u0.spk] + "'s answer"} onClick={e => { e.stopPropagation(); cutAt(g.start, g.ids.length) }}>✂</button>}</span>
            {g.ids.map((id, k) => {
              const i = g.start + k, u = byId[id], dur = u.t1 - u.t0
              return <React.Fragment key={id}>{slot(i)}
                <span className={'strip ' + u.spk + (u.offmic ? ' off' : '') + (sel === i ? ' sel' : '') + (play?.id === id ? ' on' : '') + (k > 0 && byId[g.ids[k - 1]].ans !== u.ans ? ' spl' : '')} style={{ minWidth: `calc(${dur.toFixed(2)} * var(--pps))` }}
                  tabIndex={0} role="button" aria-label={u.text}
                  onClick={e => { e.stopPropagation(); if (holding) return; setSel(i); startPlay([u], 0, undefined, true) }}>
                  <Wave pk={peaks[id]} /><span className="w">{u.text}</span>
                </span></React.Fragment>
            })}{slot(g.start + g.ids.length, true)}
          </div>
        })}
        {!piece.length && slot(0)}
        {!piece.length && <p className="emptytape">The tape is empty. Splice trims back in from the bin.</p>}
      </div>
      <aside className={'bin' + (binOpen ? ' open' : '')} onClick={e => e.stopPropagation()}>
        <h3><button className="binbtn" data-saved={bin.length ? Math.max(0, pieceTimeline(p.tape.units).dur - d).toFixed(1) + ' s saved' : ''} onClick={() => setBinOpen(o => !o)} aria-expanded={binOpen}>TRIMS <small>{bin.length ? bin.length : ''}</small><i aria-hidden>{binOpen ? '▾' : '▴'}</i></button></h3>
        {!bin.length && <div className="binempty"><div className="ghosts" aria-hidden><i /><i /><i /></div><p>0 cuts · 0.0 s saved</p><p className="sub">Cut strips hang here. Pick one up to splice it back anywhere.</p></div>}
        {[...bin].reverse().map((t, j) => {
          const txt = t.ids.map(id => byId[id].text).join(' '), du = pieceTimeline(t.ids.map(id => byId[id])).dur
          return <div key={t.key} className={'trim' + (held === t.key ? ' held' : '')} style={{ ['--r' as any]: ((t.key * 37) % 3 - 1) * 0.4 + 'deg' }}
            role="button" tabIndex={0} title={txt} onClick={() => { setHeld(held === t.key ? null : t.key); setSel(null); setBinOpen(false); engine.play(FX('sliver'), { gain: 0.5 }) }}>
            <span className="tt"><span className="tx">{txt.length > 64 ? txt.slice(0, 64).replace(/\s+\S*$/, '').replace(/[.,;:!?…]+$/, '') + '…' : txt}</span><small>{du.toFixed(1)} s</small></span>
            <button className="pv" aria-label="Listen to this trim" onClick={e => { e.stopPropagation(); startPlay(t.ids.map(id => byId[id]), 0, undefined, true) }}>▶</button>
          </div>
        })}
      </aside>
    </div>
  </div>
}
