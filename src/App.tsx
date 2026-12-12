import React, { useCallback, useEffect, useRef, useState } from 'react'
import { engine, pieceTimeline, type Unit, type Handle } from './audio/engine'
import { TAPE1, TAPE2, TAPE3, SCENES, sceneUrl, FX, MUSIC, NAMES, type Tape } from './game/content'
import { classify1, classify2, ending, madeTexts, heardLies, touchedAnswers, rebuilt, type Verdict1, type Door as DoorChoice, variantOf, kitchenOf, hollisOf, classify3, ending3, TITLE3, type State3 } from './game/logic'
// resume: where the night stands, saved at each stage and on every edit
type Ck = { stage: 'edit1' | 'edit2' | 'door' | 'edit3'; round: number; p1?: string[]; auto1?: boolean; p2?: string[]; door?: DoorChoice; deck?: string[]; el?: number; pre?: boolean }
// the station clock where a saved deck stood (start and end in minutes, real seconds for the whole edit)
const clockAt = (start: number, end: number, real: number, el = 0) => { const m = start + (end - start) * Math.min(1, el / real), h = Math.floor(m / 60) % 24; return (((h + 11) % 12) + 1) + ':' + String(Math.floor(m % 60)).padStart(2, '0') + (h >= 12 ? ' PM' : ' AM') }
const CK = 'splice.ck.v1'
// this tab's own save first (a reload resumes this tab even when another tab is playing), then the last save from any tab
const loadCk = (): Ck | null => { try { return JSON.parse(sessionStorage.getItem(CK) || localStorage.getItem(CK) || 'null') } catch { return null } }
const saveCk = (c: Ck | null) => { try { for (const s of [sessionStorage, localStorage]) c ? s.setItem(CK, JSON.stringify(c)) : s.removeItem(CK) } catch {} }
import { type Mood, Kitchen, Booth, Door, PLATES } from './ui/Plates'
import { Deck } from './ui/Deck'
import { EndCard } from './ui/EndCard'
import { About } from './ui/About'
import { Paper, type PaperP } from './ui/Paper'
import { log } from './game/log'

type Art = { k: 'kitchen'; day?: boolean; who?: string[]; recorder?: boolean } | { k: 'booth'; lamp?: boolean; t?: '5' | '6' | '11' | '1' } | { k: 'door'; open?: boolean } | { k: 'none' }
type Mode = 'title' | 'scene' | 'edit1' | 'edit2' | 'door' | 'rebuild' | 'memo' | 'edit3' | 'end'
type G = { p1: Unit[]; v1: Verdict1 | null; variant: string; p2: Unit[]; bent2: boolean; door: DoorChoice; auto1: boolean; auto2: boolean; t0: number; edits: number; byFrank: boolean; p3: Unit[]; s3: State3 | null; made3: string[] }
const fresh = (): G => ({ p1: [], v1: null, variant: 'true', p2: [], bent2: false, door: 'refused', auto1: false, auto2: false, t0: performance.now(), edits: 0, byFrank: false, p3: [], s3: null, made3: [] })
// the whole tape, to the hundredth: put back exactly as he said it, the counter reads the same as the limit
const T1DUR = pieceTimeline(TAPE1.units).dur + 0.01
const busFor = (id: string): 'voice' | 'radio' => (id.startsWith('news_') || id === 'door_signoff') ? 'radio' : 'voice'
const ORIG = TAPE1.units.filter(u => { const k = u.id.split('.')[0]; return ['a3', 'd1', 'a4', 'a5'].includes(k) })
const PROLOGUE = ['Ashford. Wednesday, 14\u00a0November\u00a01962.', 'The wire plant has been on strike for nine weeks.', 'Yesterday there was violence at the Mill Road gate.', 'This afternoon a reporter taped a striker at his kitchen table.', 'You cut tape for the news at Radio Ashford.']

export default function App() {
  const [mode, setMode] = useState<Mode>('title')
  const [art, setArt] = useState<Art>({ k: 'kitchen', who: ['frank', 'dorothy', 'eddie'] })
  const [cap, setCap] = useState<{ spk: string; text: string } | null>(null)
  const [card, setCard] = useState<{ big: string; small?: string } | null>(null)
  const [lines, setLines] = useState<string[]>([])
  // path-traced inserts from the same Blender set (the reels turning, the razor, ON AIR, the radio dial): short muted clips over the plate
  const [clip, setClip] = useState<{ n: string; k: number } | null>(null)
  const clipK = useRef(0), razorSeen = useRef(false)
  const playClip = async (n: string, ms: number) => { if (skipping.current) return; setClip({ n, k: ++clipK.current }); await wait(ms); setClip(c => c && c.n === n ? null : c) }
  const [glow, setGlow] = useState(0)
  const [radioOn, setRadioOn] = useState(false)
  // the family's face changes only once they have heard the piece, and keeps it until the scene changes
  const [heard, setHeard] = useState(false)
  const [mood, setMood] = useState<Mood>('shock')
  const [paper, setPaper] = useState<PaperP | null>(null)
  useEffect(() => { PLATES.forEach(u => { const i = new Image(); i.src = u }) }, [])
  const [about, setAbout] = useState(false)
  const [round, setRound] = useState(0)
  const roundNow = round
  const [busy, setBusy] = useState(false)
  const [ck, setCk] = useState<Ck | null>(() => loadCk())
  const ckRef = useRef<Ck | null>(null)
  const mark = (c: Ck | null) => { ckRef.current = c; saveCk(c) }
  const deckChange = (ids: string[]) => { if (ckRef.current) { ckRef.current = { ...ckRef.current, deck: ids }; saveCk(ckRef.current) } }
  const deckClock = (el: number) => { if (ckRef.current) { ckRef.current = { ...ckRef.current, el }; saveCk(ckRef.current) } }
  const g = useRef<G>(fresh())
  const skipRef = useRef<(() => void) | null>(null)
  const timers = useRef<number[]>([])
  const lastSkip = useRef(0)
  const beds = useRef<Map<string, Handle>>(new Map())
  // SKIP skips the whole scene: every line and wait until the next time card or choice
  const skipping = useRef(false)
  useEffect(() => { if (mode !== 'scene') skipping.current = false }, [mode])
  const skipScene = () => { skipping.current = true; skipRef.current?.() }

  // ---- director helpers ----
  const step = (h: { ended: Promise<void>; stop: (f?: number) => void }) => new Promise<void>(res => {
    if (skipping.current) { h.stop(0.08); res(); return }
    let done = false; const fin = () => { if (done) return; done = true; if (skipRef.current === sk) skipRef.current = null; res() }
    const sk = () => { h.stop(0.12); fin() }; skipRef.current = sk; h.ended.then(fin)
  })
  const wait = (ms: number) => new Promise<void>(res => { if (skipping.current) { res(); return } let done = false; const fin = () => { if (done) return; done = true; if (skipRef.current === fin) skipRef.current = null; res() }; skipRef.current = fin; setTimeout(fin, ms) })
  const clearCaps = () => { timers.current.forEach(t => clearTimeout(t)); timers.current = [] }
  // upTo: play the line only to that second (the captions after it are dropped; cut trims the caption text)
  // every family line already heard this run, by its words: a reaction never repeats one
  const heardLines = useRef(new Set<string>())
  const lineKey = (c: { text: string }) => c.text.replace(/\s+/g, ' ').trim().toLowerCase()
  const say = useCallback(async (id: string, upTo?: number, cut?: (s: string) => string) => {
    const sc = SCENES[id]; if (!sc) return
    sc.caps.filter(c => upTo === undefined || c.t < upTo).forEach(c => heardLines.current.add(lineKey(c)))
    const h = await engine.play(sceneUrl(id), { bus: busFor(id) })
    const delay = Math.max(0, (h.start - engine.now()) * 1000)
    clearCaps(); sc.caps.filter(c => upTo === undefined || c.t < upTo).forEach(c => timers.current.push(window.setTimeout(() => setCap({ spk: c.spk, text: (cut ?? (s => s))(c.text.replace(/\s+/g, ' ')) }), delay + c.t * 1000)))
    if (upTo !== undefined) timers.current.push(window.setTimeout(() => h.stop(0.15), delay + upTo * 1000))
    await step(h); clearCaps(); setCap(null)
  }, [])
  // a few lines of a recorded scene, from cap a up to (not including) cap b: reactions reuse the family's own takes
  const sayPart = useCallback(async (id: string, a: number, b: number) => {
    const sc = SCENES[id]; if (!sc || skipping.current) return
    const caps = sc.caps.slice(a, b); if (!caps.length) return
    caps.forEach(c => heardLines.current.add(lineKey(c)))
    const t0 = Math.max(0, caps[0].t - 0.12), t1 = b < sc.caps.length ? sc.caps[b].t - 0.15 : sc.dur
    const h = await engine.play(sceneUrl(id), { bus: busFor(id), offset: t0 })
    const delay = Math.max(0, (h.start - engine.now()) * 1000)
    clearCaps(); caps.forEach(c => timers.current.push(window.setTimeout(() => setCap({ spk: c.spk, text: c.text.replace(/\s+/g, ' ') }), delay + (c.t - t0) * 1000)))
    timers.current.push(window.setTimeout(() => h.stop(0.12), delay + (t1 - t0) * 1000))
    await step(h); clearCaps(); setCap(null)
  }, [])
  // only if none of these lines has been heard yet this run
  const sayFresh = async (id: string, a: number, b: number) => { const sc = SCENES[id]; if (!sc || sc.caps.slice(a, b).some(c => heardLines.current.has(lineKey(c)))) return false; await sayPart(id, a, b); return true }
  const freeH = useRef<Handle | null>(null)
  const stopFree = () => { freeH.current?.stop(0.25); freeH.current = null; clearCaps(); setCap(null) }
  const sayFree = useCallback((id: string) => { // during the deck: not skippable, captions only
    const sc = SCENES[id]; if (!sc) return
    engine.play(sceneUrl(id), { bus: busFor(id) }).then(h => {
      freeH.current = h
      const delay = Math.max(0, (h.start - engine.now()) * 1000)
      sc.caps.forEach(c => timers.current.push(window.setTimeout(() => setCap({ spk: c.spk, text: c.text.replace(/\s+/g, ' ') }), delay + c.t * 1000)))
      timers.current.push(window.setTimeout(() => setCap(null), delay + sc.dur * 1000 + 300))
    }).catch(() => {})
  }, [])
  const airPiece = async (tape: Tape, us: Unit[], bus: 'tape' | 'radio', max?: number) => {
    if (!us.length) return
    const h = await engine.playPiece(tape.url, us, { bus })
    const delay = Math.max(0, (h.start - engine.now()) * 1000)
    clearCaps()
    let acc = '', spk = '', last = ''
    h.timeline.forEach(s => {
      const u = us[s.i]
      const fresh = u.spk !== spk || !last || /[.?!]$/.test(last)
      // a new sentence starts a new caption, so its first words are never lost to a reset mid-sentence
      if (u.spk !== spk || acc.length > 70 || /[.?!]["”’]?$/.test(last)) acc = ''
      // a splice that lands mid-sentence reads as one sentence, as it sounds: no capital at the seam (names and "I" keep theirs)
      const cap = fresh ? u.text.charAt(0).toUpperCase() + u.text.slice(1) : /^[A-Z]/.test(u.text) && !/^(I\b|I[’']|Frank|Dorothy|Dot\b|Eddie|Walt|Hollis|Kessler|Raymond|Ashford|Mill|Mulvaney|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|God|Christ|Radio|November|Mister|Mr)/.test(u.text) ? u.text.charAt(0).toLowerCase() + u.text.slice(1) : u.text
      last = u.text
      spk = u.spk; acc = (acc ? acc + ' ' : '') + cap
      const text = acc, who = u.spk
      timers.current.push(window.setTimeout(() => setCap({ spk: who, text }), delay + s.a * 1000))
    })
    // a long piece fades out under the scene after max seconds
    if (max && h.dur > max) timers.current.push(window.setTimeout(() => { const sk = skipRef.current; h.stop(2.5); window.setTimeout(() => sk?.(), 2500) }, delay + max * 1000))
    await step(h); await wait(600); clearCaps(); setCap(null)
  }
  const fx = (k: string, gain = 0.8) => { if (skipping.current) return; engine.play(FX(k), { gain }).catch(() => {}) }
  const bed = (k: string, gain = 0.25) => { if (beds.current.has(k)) return; engine.play(FX(k), { gain, loop: true, fadeIn: 1.5 }).then(h => beds.current.set(k, h)).catch(() => {}) }
  const clearBeds = (fade = 1.5) => { beds.current.forEach(h => h.stop(fade)); beds.current.clear() }
  const showCard = async (big: string, small: string, ms: number) => { skipping.current = false; setCard({ big, small }); await wait(ms); setCard(null) }

  // radio dial glows with what is on air
  useEffect(() => { if (!radioOn) { setGlow(0); return } const iv = setInterval(() => setGlow(Math.min(1, engine.level() * 6)), 90); return () => clearInterval(iv) }, [radioOn])
  // mid-night: browser back stays in the game; a reload resumes from the saved stage
  useEffect(() => {
    if (mode === 'title' || mode === 'end') return
    history.pushState({ splice: 1 }, '')
    const pop = () => history.pushState({ splice: 1 }, '')
    window.addEventListener('popstate', pop)
    return () => { window.removeEventListener('popstate', pop) }
  }, [mode === 'title' || mode === 'end'])
  // skip with Enter / Esc during scenes
  useEffect(() => { const h = (e: KeyboardEvent) => { if (mode === 'scene' && (e.key === 'Enter' || e.key === 'Escape' || e.key === ' ')) { e.preventDefault(); skipScene() } }; window.addEventListener('keydown', h); return () => window.removeEventListener('keydown', h) }, [mode])

  const prefetchAll = () => {
    const S = (k: string) => sceneUrl(k)
    engine.prefetch([S('hollis_brief'), MUSIC('theme'), TAPE1.url, MUSIC('booth'), FX('newsroom'), FX('razor'), FX('splice'), FX('sliver'), FX('reel_loop'), S('hollis_530'), S('hollis_550'), S('hollis_long'), S('hollis_short')])
    setTimeout(() => { for (const c of ['razor', 'onair', 'radio', 'family']) fetch('/clips/' + c + '.mp4?v=2').catch(() => {}) }, 2500)
    setTimeout(() => engine.prefetch([...Object.keys(SCENES).map(S), ...['kitchen', 'radio_on', 'radio_off', 'coat', 'door_close', 'booth', 'onair', 'reel_start', 'reel_stop', 'wind', 'knock', 'door_open', 'rewind', 'carrier', 'phone'].map(FX), MUSIC('ident'), MUSIC('end'), ...Object.values(TAPE2).map(t => t.url)]), 4000)
  }

  // ---- the night ----
  const begin = async (round = roundNow) => {
    if (busy) return; setBusy(true)
    await engine.init(); g.current = fresh(); heardLines.current.clear(); log('start', { round })
    if (round === 0) prefetchAll()
    setMode('scene'); setArt({ k: 'kitchen', who: ['frank', 'dorothy', 'eddie'], recorder: true })
    engine.startMusic(MUSIC('theme'), 72)
    if (round === 0) setClip({ n: 'prologue', k: ++clipK.current })
    if (round === 0) { for (let i = 0; i < PROLOGUE.length; i++) { setLines(PROLOGUE.slice(0, i + 1)); await wait(i === PROLOGUE.length - 1 ? 3400 : 2700) } }
    else { setLines([PROLOGUE[4]]); await wait(1800) }
    setLines([]); setClip(null); engine.stopMusic(2.5)
    setArt({ k: 'booth', t: '5' }); bed('newsroom', 0.2)
    await showCard('5:12 PM', 'Radio Ashford 1340 · the newsroom', 2300)
    await say('hollis_brief')
    engine.startMusic(MUSIC('booth'), 60); engine.duck(0.2, 2)
    mark({ stage: 'edit1', round }); setBusy(false); setMode('edit1')
  }
  const resume = async () => {
    let c = ck; if (!c || busy) return; setBusy(true); setCk(null)
    await engine.init(); prefetchAll(); g.current = fresh(); setRound(c.round)
    const G = g.current, b1 = Object.fromEntries(TAPE1.units.map(u => [u.id, u]))
    log('resume', { stage: c.stage })
    if (c.p1) { G.p1 = c.p1.map(id => b1[id]).filter(Boolean); G.v1 = classify1(G.p1); G.variant = variantOf(G.v1); G.auto1 = !!c.auto1 }
    setMode('scene')
    if (c.stage === 'edit1') {
      setArt({ k: 'booth', t: '5' }); bed('newsroom', 0.2); await showCard(clockAt(17 * 60 + 12, 18 * 60, 240, c.el), 'Radio Ashford 1340 · back at the bench', 1900)
      engine.startMusic(MUSIC('booth'), 60); engine.duck(0.2, 2); mark(c); setBusy(false); setMode('edit1'); return
    }
    if (c.stage === 'edit2') {
      setArt({ k: 'booth' }); bed('booth', 0.22); await showCard(c.pre ? '11:00 PM' : clockAt(23 * 60 + 12, 23 * 60 + 30, 150, c.el), 'Radio Ashford 1340 · back at the bench', 1900)
      if (c.pre) {
        // the reload came before his 11 pm tape was heard: play it first
        await say('hollis_11'); fx('onair', 0.6); setArt({ k: 'booth', lamp: true }); fx('reel_start', 0.6); await wait(900)
        const t2 = TAPE2[G.variant]; await airPiece(t2, t2.units, 'tape'); fx('reel_stop', 0.6); setArt({ k: 'booth' }); await wait(900)
        c = { ...c, pre: undefined, deck: undefined, el: undefined }
      }
      engine.startMusic(MUSIC('booth'), 60); engine.duck(0.2, 2); mark(c); setBusy(false); setMode('edit2'); return
    }
    const t2 = TAPE2[G.variant], b2 = Object.fromEntries(t2.units.map(u => [u.id, u]))
    G.p2 = (c.p2 ?? []).map(id => b2[id]).filter(Boolean); G.bent2 = classify2(G.variant, G.p2).bent
    if (c.stage === 'edit3') {
      G.door = c.door ?? 'refused'
      setArt({ k: 'booth', t: '5' }); bed('newsroom', 0.2); await showCard(clockAt(16 * 60 + 40, 18 * 60, 200, c.el), 'Thursday · back at the bench', 1900)
      engine.startMusic(MUSIC('booth'), 60); engine.duck(0.2, 2); mark(c); setBusy(false); setMode('edit3'); return
    }
    setArt({ k: 'door', open: true }); bed('wind', 0.35); await showCard('12:10 AM', 'The station door', 1900)
    mark(c); setBusy(false); chose.current = false; setMode('door')
  }
  const send1 = async (us: Unit[], auto: boolean) => {
    stopFree()
    const G = g.current, v = classify1(us); G.p1 = us; G.v1 = v; G.variant = variantOf(v); G.auto1 = auto
    log('send1', { state: v.state, lies: v.lies, truths: v.truths, n: us.length, ids: us.map(u => u.id), auto, secs: Math.round((performance.now() - G.t0) / 1000) })
    setMode('scene'); engine.stopMusic(1.2)
    // a reload from here on resumes at eleven with this six o'clock piece
    mark({ stage: 'edit2', round: roundNow, p1: us.map(u => u.id), auto1: auto, pre: true })
    // the booth at two minutes to six
    setArt({ k: 'booth', t: '6' })
    if (auto && !us.length) { fx('reel_stop', 0.7); await showCard('5:59 PM', 'Out of time. Hollis pulled your tape', 2400) }
    else if (!us.length) { fx('reel_stop', 0.7); await showCard('5:58 PM', 'An empty reel. Hollis reaches for the company statement', 2600) }
    else { await say(hollisOf(v)); fx('onair', 0.6); await playClip('onair', 2600) }
    clearBeds(1.5)
    setArt({ k: 'kitchen', who: ['frank', 'dorothy', 'eddie'] })
    await showCard('6:00 PM', 'A kitchen on Mill Road', 1900)
    bed('kitchen', 0.3)
    setMood(v.state === 'true' ? 'relief' : v.state === 'empty' ? 'bitter' : 'shock'); setHeard(false)
    await wait(1300); fx('radio_on', 0.7); setRadioOn(true)
    if (v.state !== 'empty') { const ci = playClip('radio', 3400); const id = await engine.play(MUSIC('ident'), { bus: 'radio', gain: 0.75 }); await step(id); await ci } else await wait(900)
    // the family hears it: the radio-on plate shows how they take it
    if (v.state === 'empty') { await say('news_statement'); setHeard(true) }
    else {
      await say('news_intro'); await wait(350)
      await airPiece(TAPE1, us, 'radio'); setHeard(true); await wait(450)
      await say('news_outro')
    }
    const q1 = v.state === 'empty' ? [] : heardLies(us, TAPE1.units)
    if (q1.length) { await wait(300); await showCard('6:01 PM', (v.lies.includes('accuse_son') ? 'Eddie hears his own name. ' : '') + 'Mill Road just heard Frank say “' + q1[0] + '”' + (q1.length === 2 ? ' and “' + q1[1] + '”' : q1.length > 2 ? ', “' + q1[1] + '” and ' + (q1.length === 3 ? 'one more thing' : (q1.length - 2) + ' more things') + ' he never said' : ''), q1.length > 1 ? 4200 : 3000) }
    // every kind of lie gets its own reaction: the smear, the accusation and the phone call stack up
    skipping.current = false
    const kid = kitchenOf(v), smearish = v.lies.some(l => ['stone', 'animals', 'proud', 'strikers', 'guard', 'splice', 'context'].includes(l)), scab = v.lies.includes('scab'), noCut = v.truths.includes('no') ? 14.4 : undefined
    const ring = async () => { fx('phone', 0.8); await wait(2200) }
    // the family, close, as the lie lands (the same shot as the trailer)
    if (v.lies.length && !skipping.current) setClip({ n: 'family', k: ++clipK.current })
    if (kid === 'kitchen_accuse') {
      await wait(500)
      if (smearish) await say('kitchen_smear', 11.1)
      // "I was talking about the company" answers only "she lied to us"; an accusation that she put the boy down gets Dorothy's "Frank?" and his "I never"
      if (v.lies.includes('accuse')) await say('kitchen_accuse'); else await sayPart('kitchen_accuse', 0, 3)
      fx('radio_off', 0.8); setRadioOn(false); await wait(scab ? 1500 : 4000)
      if (scab) { await ring(); await say('kitchen_scab', noCut ?? 16.9); await wait(700) }
      await say('kitchen_accuse_b')
    } else {
      await wait(500); fx('radio_off', 0.7); setRadioOn(false); await wait(900)
      if (kid === 'kitchen_scab') { await ring(); await say(kid, noCut) }
      else if (scab) { await say(kid, 11.0); await ring(); await say('kitchen_scab', noCut) }
      else await say(kid)
    }
    setClip(c => c && c.n === 'family' ? null : c)
    fx('coat', 0.7); await wait(1300); fx('door_close', 0.8); setArt({ k: 'kitchen', who: ['dorothy', 'eddie'] }); await wait(2200)
    clearBeds(2)
    // 11 pm: he comes to the station
    setArt({ k: 'booth' }); await showCard('11:00 PM', 'Radio Ashford 1340', 1900); bed('booth', 0.22)
    await say('hollis_11')
    fx('onair', 0.6); setArt({ k: 'booth', lamp: true }); fx('reel_start', 0.6); await wait(900)
    const t2 = TAPE2[G.variant]
    await airPiece(t2, t2.units, 'tape')
    fx('reel_stop', 0.6); setArt({ k: 'booth' }); await wait(900)
    engine.startMusic(MUSIC('booth'), 60); engine.duck(0.2, 2)
    mark({ stage: 'edit2', round: roundNow, p1: us.map(u => u.id), auto1: auto }); setMode('edit2')
  }
  const send2 = async (us: Unit[], auto: boolean) => {
    stopFree()
    const G = g.current, r = classify2(G.variant, us); G.p2 = us; G.bent2 = r.bent; G.auto2 = auto
    log('send2', { variant: G.variant, bent: r.bent, ids: us.map(u => u.id), auto })
    setMode('scene'); engine.stopMusic(1)
    if (auto && !us.length) { fx('reel_stop', 0.7); await showCard('11:29 PM', 'Out of time. Nothing of his went out', 2400) }
    else await say(r.bent ? 'send11_bent' : 'send11_true')
    const t2u = TAPE2[G.variant].units, whole = us.length === t2u.length && us.every((u, i) => u.id === t2u[i].id)
    // the eleven-thirty airs in the kitchen: Dorothy and Eddie hear what you sent
    if (us.length) {
      clearBeds(1.5)
      await showCard('11:30 PM', whole ? 'Mill Road · the late bulletin, his answer whole' : 'Mill Road · the late bulletin', whole ? 2300 : 1900)
      setArt({ k: 'kitchen', who: ['dorothy', 'eddie'] }); setHeard(false); bed('kitchen', 0.2)
      await wait(700); fx('radio_on', 0.7); setRadioOn(true); await wait(500)
      await airPiece(TAPE2[G.variant], us, 'radio'); setHeard(true)
      // SKIP ends the bulletin, not the kitchen's answer to it
      skipping.current = false
      // Eddie and Dorothy answer the radio, not Frank (he is at the station); no line they already said at six
      const s1 = G.v1?.state
      if (r.bent) await sayFresh('kitchen_smear', 0, 1)
      else if (s1 !== 'true') await sayFresh('kitchen_true', 3, 4)
      const m2 = madeTexts(us, t2u), q2 = m2[0] || us.filter(u => u.spk === 'frank').map(u => u.text).join(' ').replace(/\s+/g, ' ').trim()
      await showCard('11:31 PM', r.bent ? 'Dorothy hears “' + q2 + '” and turns the radio off.' : 'Eddie turns the radio up.', r.bent ? 3200 : 2600)
      if (r.bent) { fx('radio_off', 0.7); setRadioOn(false) }
      await wait(900); clearBeds(1)
    } else {
      await showCard('11:30 PM', 'The monitor in the booth', 1700)
      clearBeds(2)
    }
    setArt({ k: 'door', open: false })
    await showCard('12:10 AM', 'The station door', 1900)
    bed('wind', 0.35); await wait(900)
    fx('knock', 0.9); await wait(1700); fx('door_open', 0.8); setArt({ k: 'door', open: true }); await wait(800)
    // he asks for the tape "the way I said it" only when it did not go out that way
    const straight = (G.v1?.state === 'true' || G.v1?.state === 'empty') && !r.bent
    if (straight) await say('door_ask', 5.6, s => s.replace(/\s*The way I said it\.?$/, '')); else await say('door_ask')
    mark({ stage: 'door', round: roundNow, p1: G.p1.map(u => u.id), auto1: G.auto1, p2: us.map(u => u.id) })
    chose.current = false; setMode('door')
  }
  const chose = useRef(false)
  // the answers to put back at the door: every one the six o'clock cut touched (or his three about the gate, if nothing went out)
  // plus his answers about the stone and his boy, if the cut dropped them whole: "I want that on the record"
  const toRestore = () => { const p = g.current.p1, w = touchedAnswers(p, TAPE1.units), on = new Set(p.map(u => u.id)); const gone = ORIG.filter(u => u.spk === 'frank' && !TAPE1.units.some(x => x.ans === u.ans && on.has(x.id))); return new Set((w.length ? [...w, ...gone] : ORIG).filter(u => u.spk === 'frank').map(u => u.ans)) }
  const choose = async (d: DoorChoice) => {
    if (chose.current) return; chose.current = true
    const G = g.current; G.door = d; log('door', { d, state: G.v1?.state, bent2: G.bent2 }); setMode('scene')
    if (d === 'spliced') {
      // you rebuild the reel yourself, at the bench, while he waits
      clearBeds(1.2); fx('door_close', 0.6); setArt({ k: 'booth', lamp: true, t: '1' })
      await showCard('12:12 AM', 'The bench. Frank waits in the corridor', 1900)
      engine.startMusic(MUSIC('booth'), 60); engine.duck(0.2, 2); setMode('rebuild'); return
    }
    mark(null); setCk(null)
    if (d === 'refused') {
      await say('door_refused'); fx('door_close', 0.8); setArt({ k: 'door', open: false }); await wait(1200)
      await showCard('12:14 AM', 'Frank walks home down Mill Road. The reel goes in the station safe.', 2600)
    } else {
      clearBeds(1.5); await showCard('1:00 AM', 'Sign-off', 1700)
      setArt({ k: 'booth', lamp: true, t: '1' }); fx('onair', 0.6)
      await say('door_signoff'); await wait(300); await airPiece(TAPE1, TAPE1.units, 'radio', 40)
      await showCard('1:03 AM', 'The rest of the reel goes out uncut. Every word he said.', 2400); fx('carrier', 0.5); await wait(2000)
      setArt({ k: 'kitchen', day: true, who: [] }); await showCard('7:40 AM', 'The next morning', 1700)
      fx('phone', 0.8); await wait(2400); await say('phone_hollis')
    }
    finish()
  }
  const finishRebuild = async (us: Unit[], auto: boolean) => {
    stopFree(); setMode('scene'); engine.stopMusic(1)
    const G = g.current, tgt = toRestore(), r = rebuilt(us, TAPE1.units, tgt)
    log('rebuild', { ok: r.ok, auto, n: us.length })
    if (!r.ok) { G.byFrank = true; fx('reel_stop', 0.7); await showCard('12:20 AM', 'He stops waiting. Frank takes the razor and finishes it himself', 2800); for (let i = 0; i < 3; i++) { fx('splice', 0.8); await wait(420) } }
    else { fx('rewind', 0.7); await wait(900) }
    mark(null); setCk(null)
    setArt({ k: 'door', open: true }); bed('wind', 0.3)
    await airPiece(TAPE1, TAPE1.units.filter(u => tgt.has(u.ans)), 'tape', 40); await wait(500); await say('door_spliced')
    finish()
  }
  const finish = async () => {
    const G = g.current, d = G.door
    clearBeds(2); setCap(null)
    // the morning paper: what Ashford read over breakfast
    skipping.current = false
    if (d !== 'signoff') { setArt({ k: 'kitchen', day: true, who: [] }); await showCard('7:15 AM', 'The next morning', 1700) }
    const s1 = G.v1?.state ?? 'empty'
    setPaper({ state: s1, lies: G.v1?.lies ?? [], made1: s1 === 'empty' ? [] : heardLies(G.p1, TAPE1.units), made2: G.p2.length ? madeTexts(G.p2, TAPE2[G.variant].units) : [], aired2: G.p2.filter(u => u.spk === 'frank').map(u => u.text).join(' ').replace(/\s+/g, ' ').trim(), bent2: G.bent2, door: d })
    await wait(8000); setPaper(null)
    // signing off cost you the job: no Thursday. Otherwise the company's tape is next
    if (d !== 'signoff') { await thursday(); return }
    const e = ending(G.v1?.state ?? 'empty', G.bent2, d, G.byFrank)
    log('end', { title: e.title, secs: Math.round((performance.now() - G.t0) / 1000), edits: G.edits })
    engine.startMusic(MUSIC('end'), 72); setMode('end')
  }
  // ---- Thursday: Ashford Wire phones in its statement, and the razor is yours again ----
  const memoGo = useRef<(() => void) | null>(null)
  const thursday = async () => {
    const G = g.current
    clearBeds(1.5); setArt({ k: 'booth', t: '5' }); bed('newsroom', 0.2)
    await showCard('4:40 PM', 'Thursday · Radio Ashford 1340', 2000)
    mark({ stage: 'edit3', round: roundNow, p1: G.p1.map(u => u.id), auto1: G.auto1, p2: G.p2.map(u => u.id), door: G.door })
    await new Promise<void>(res => { memoGo.current = res; setMode('memo') })
    memoGo.current = null
    engine.startMusic(MUSIC('booth'), 60); engine.duck(0.2, 2); setMode('edit3')
  }
  const send3 = async (us: Unit[], auto: boolean) => {
    stopFree()
    const G = g.current, t3 = TAPE3[G.variant], r = classify3(us, t3.units)
    const onAir = us.length ? us : t3.units
    G.p3 = us; G.s3 = r.state; G.made3 = r.made
    log('send3', { state: r.state, ids: us.map(u => u.id), auto, made: r.made })
    setMode('scene'); engine.stopMusic(1.2); mark(null); setCk(null)
    setArt({ k: 'booth', t: '6' })
    const secs = Math.round(pieceTimeline(us).dur)
    if (!us.length) { fx('reel_stop', 0.7); await showCard('5:58 PM', auto ? 'Out of time. Hollis threads Kessler’s whole reel himself' : 'An empty reel. Hollis threads Kessler’s whole reel himself', 2600) }
    else await showCard('5:58 PM', 'Hollis times it: ' + secs + ' seconds. ' + (r.state === 'straight' ? 'He listens, and nods.' : 'He has no time to listen to it.'), 2600)
    clearBeds(1.5)
    setArt({ k: 'kitchen', who: ['frank', 'dorothy', 'eddie'] })
    await showCard('6:00 PM', 'Thursday · a kitchen on Mill Road', 1900)
    bed('kitchen', 0.3)
    setMood(r.state === 'confess' || r.state === 'cave' ? 'relief' : r.state === 'threat' ? 'shock' : 'bitter'); setHeard(false)
    await wait(1100); fx('radio_on', 0.7); setRadioOn(true)
    { const ci = playClip('radio', 3400); const id = await engine.play(MUSIC('ident'), { bus: 'radio', gain: 0.75 }); await step(id); await ci }
    await airPiece(t3, onAir, 'radio', us.length ? undefined : 45); setHeard(true)
    skipping.current = false
    // the kitchen answers in its own voices, over the close-ups
    // the close-ups (Eddie, then Frank) only under their own lines; Dorothy speaks over the room
    if (r.state === 'confess') { const cl = playClip('family', 4200); await sayFresh('kitchen_true', 0, 1); await cl }
    // the company promising a new contract on the radio: Eddie's "They played the company."
    else if (r.state === 'cave') await sayFresh('kitchen_empty', 2, 3)
    // Eddie's "They played the company." unless the kitchen already said it on Wednesday; Frank's answer is the card
    else if (r.state !== 'bent') await sayFresh('kitchen_empty', 2, 3)
    const s1 = G.v1?.state ?? 'empty', cutFrank = s1 === 'smear' || s1 === 'accuse' || s1 === 'scab'
    const aired3 = ' ' + onAir.map(u => u.text).join(' ').toLowerCase() + ' '
    const react = r.state === 'confess' ? 'Eddie is on his feet: they said it. Frank doesn’t move. ' + (cutFrank ? 'He knows what a splice sounds like now.' : 'Kessler would never say that on the radio.')
      : r.state === 'cave' ? 'Two hundred men will be at the gate by seven. Frank doesn’t believe a word of it.'
      : r.state === 'threat' ? 'Frank laughs, once. The men who meant to go back on Monday won’t now.'
      : r.state === 'bent' ? 'Kessler says “' + (r.made[0] ?? '') + '” Nobody at the table believes he said it.'
      : aired3.includes(' next year, ') ? 'Kessler says “Next year.” Frank says it with him.'
      : 'Same speech, Frank says. He turns the radio off.'
    const more = r.made.length > 1 && r.state !== 'bent' ? ' Then, in the same voice: “' + r.made[1] + '”' : ''
    await showCard('6:01 PM', react + more, more ? 4600 : 3400)
    fx('radio_off', 0.7); setRadioOn(false); await wait(900); clearBeds(1.5)
    // Friday's paper
    setArt({ k: 'kitchen', day: true, who: [] }); await showCard('7:15 AM', 'Friday', 1500)
    setPaper({ state: s1, lies: G.v1?.lies ?? [], made1: s1 === 'empty' ? [] : heardLies(G.p1, TAPE1.units), made2: [], bent2: G.bent2, door: G.door, day3: { s3: r.state, made3: r.made, aired: aired3 } })
    await wait(8000); setPaper(null)
    const e = ending(s1, G.bent2, G.door, G.byFrank)
    log('end', { title: e.title, title3: TITLE3[r.state], secs: Math.round((performance.now() - G.t0) / 1000), edits: G.edits })
    engine.startMusic(MUSIC('end'), 72); setMode('end')
  }
  // straight into a new run: no second click on the title screen
  const again = () => { const r = roundNow + 1; setRound(r); setAbout(false); begin(r) }

  const G = g.current
  const e = mode === 'end' ? ending(G.v1?.state ?? 'empty', G.bent2, G.door, G.byFrank) : null
  const straight = (G.v1?.state === 'true' || G.v1?.state === 'empty') && !G.bent2
  const variantTape = TAPE2[G.variant], tape3 = TAPE3[G.variant]
  const s1now = G.v1?.state ?? 'empty'
  const memoLine = s1now === 'smear' || s1now === 'accuse' || s1now === 'scab' ? 'He opens by answering your Mulvaney piece from last night. Leave that in.' : s1now === 'true' ? 'He is answering Mulvaney. Don’t get clever.' : 'Same as last night: their words, their minute.'
  useEffect(() => {
    // test hook: what the game does with a given edit (same code path as SEND)
    const react = (texts: string[], tape = 'tape1') => {
      if (tape.startsWith('tape3.')) { const t3 = TAPE3[tape.replace('tape3.', '')]; if (!t3) return { error: 'unknown tape' }; const pool = [...t3.units], us: Unit[] = []; for (const x of texts) { const i = pool.findIndex(u => u.text.trim().toLowerCase() === x.trim().toLowerCase()); if (i < 0) return { error: 'no strip: ' + x }; us.push(pool.splice(i, 1)[0]) } const r3 = classify3(us, t3.units), d3 = pieceTimeline(us).dur; return { aired: us.map(u => u.text).join(' '), dur: +d3.toFixed(2), sendable: us.length === 0 || (d3 >= 20 && d3 <= 40), state: r3.state, made: r3.made, title: TITLE3[r3.state] } }
      const t = tape === 'tape1' ? TAPE1 : TAPE2[tape.replace('tape2.', '')]
      if (!t) return { error: 'unknown tape' }
      const pool = [...t.units], us: Unit[] = []
      const same = (u: Unit, x: string) => u.text.trim().toLowerCase() === x.trim().toLowerCase()
      for (const x of texts) { const prev = us.length ? t.units.findIndex(u => u.id === us[us.length - 1].id) : -1, nx = prev >= 0 ? t.units[prev + 1] : undefined; let i = nx && same(nx, x) ? pool.indexOf(nx) : -1; if (i < 0) i = pool.findIndex(u => same(u, x)); if (i < 0) return { error: 'no strip left with this text (it does not exist, or it is already used): ' + x }; us.push(pool.splice(i, 1)[0]) }
      const dur = pieceTimeline(us).dur
      if (tape === 'tape1') { const v = classify1(us); return { aired: us.map(u => u.text).join(' '), dur: +dur.toFixed(2), sendable: us.length === 0 || (dur >= 30 && dur <= 60), reason: us.length === 0 || (dur >= 30 && dur <= 60) ? undefined : dur > 60 ? 'Over sixty seconds. Cut more.' : 'Under thirty seconds. Splice something back.', state: v.state, lies: v.lies, made: madeTexts(us, t.units), music: v.music, hollis: us.length && !(dur >= 30 && dur <= 60) ? '(no line: Hollis will not take a piece this length)' : us.length ? SCENES[hollisOf(v)].caps.map(c => c.text).join(' ') : '(card) An empty reel. Hollis reaches for the company statement.', variant: variantOf(v), kitchen: SCENES[kitchenOf(v)].caps.map(c => NAMES[c.spk] + ': ' + c.text).join(' / ') } }
      const r = classify2(tape.replace('tape2.', ''), us), whole = us.length === t.units.length && us.every((u, i) => u.id === t.units[i].id), ok = (dur >= 3 && dur <= 15) || whole; return { aired: us.map(u => u.text).join(' '), dur: +dur.toFixed(2), sendable: ok, made: madeTexts(us, t.units), reason: ok ? (whole && dur > 15 ? 'Aired whole: the uncut answer is allowed over fifteen seconds.' : undefined) : dur > 15 ? 'Over fifteen seconds. Cut more, or put all of it back.' : 'Under three seconds. Give Hollis something.', bent: r.bent, music: r.music, hollis: SCENES[r.bent ? 'send11_bent' : 'send11_true'].caps.map(c => c.text).join(' ') }
    }
    ;(window as any).__splice = { engine, music: () => ({ state: engine.musicState(), playing: !!(engine as any).mus }), mode, g: g.current, react, strips: (tape = 'tape1') => (tape === 'tape1' ? TAPE1 : tape.startsWith('tape3.') ? TAPE3[tape.replace('tape3.', '')] : TAPE2[tape.replace('tape2.', '')]).units.map(u => u.text) }
  }, [mode])
  return <div className="stage" data-mode={mode} data-art={art.k}>
    {art.k === 'kitchen' && <Kitchen mood={mood} glow={glow} on={radioOn} heard={heard} day={art.day} who={art.who} recorder={art.recorder} top={mode === 'title'} talk={mode === 'scene' ? cap?.spk : undefined} />}
    {art.k === 'booth' && <Booth lamp={art.lamp} t={art.t} />}
    {art.k === 'door' && <Door open={art.open} />}

    {clip && <video key={clip.k} className="clip" src={'/clips/' + clip.n + '.mp4?v=2'} muted playsInline autoPlay preload="auto" aria-hidden onEnded={e => (e.currentTarget as HTMLVideoElement).pause()} />}
    {mode === 'title' && <div className="title">
      <div className="titlein">
        <p className="kicker">RADIO ASHFORD 1340 · <span className="nw">14–16 NOVEMBER 1962</span></p>
        <h1 className="logo" aria-label="Splice"><span className="a">SPLICE</span><span className="b" aria-hidden>SPLICE</span></h1>
        <p className="tag1">A striker's taped interview.<br />A razor blade. Sixty seconds at six.</p>
        <p className="tag2">Every word is his. The sentence is yours.</p>
        {ck && !busy && <button className="send big" onClick={resume}>CONTINUE <small className="at">{ck.stage === 'edit1' ? clockAt(17 * 60 + 12, 18 * 60, 240, ck.el) : ck.stage === 'edit2' ? (ck.pre ? '11:00 PM' : clockAt(23 * 60 + 12, 23 * 60 + 30, 150, ck.el)) : ck.stage === 'edit3' ? 'THU ' + clockAt(16 * 60 + 40, 18 * 60, 200, ck.el) : '12:10 AM'}</small></button>}
        <button className={'send big' + (ck && !busy ? ' alt' : '')} onClick={() => { mark(null); setCk(null); begin() }} disabled={busy}>{busy ? 'LOADING…' : ck ? 'START OVER' : round ? 'CUT IT AGAIN' : 'BEGIN'}</button>
        <p className="hp">Headphones · fifteen to twenty minutes · voices, score and sound made with ElevenLabs; the company man with Kokoro</p>
        <p className="cw">Describes strike violence. Has sudden radio noise.</p>
        <button className="ghost" onClick={() => setAbout(true)}>How it was made</button>
      </div>
    </div>}

    {lines.length > 0 && <div className="prologue">{lines.map((l, i) => <p key={i} className={i === lines.length - 1 ? 'new' : ''}>{l}</p>)}</div>}

    {mode === 'edit1' && <Deck key={'d1' + round} tape={TAPE1} label="TAPE 1 · FRANK MULVANEY" sub="Kitchen, Mill Road · recorded this afternoon" sendLabel="SEND TO SIX" budget={{ min: 30, max: 60 }}
      clock={{ start: 17 * 60 + 12, end: 18 * 60, real: 240 }} cues={[{ at: 17 * 60 + 30, scene: 'hollis_530' }, { at: 17 * 60 + 50, scene: 'hollis_550' }]}
      hint="Click a strip to hear it. ✂ cuts it. Trims can go back anywhere. Hollis wants thirty to sixty seconds by six, or cut it all and he reads the company statement. The clock runs: about four real minutes to six."
      lateNote="At six it airs as it stands if it runs thirty to sixty seconds. If not, Hollis pulls it for the company statement."
      initial={ckRef.current?.stage === 'edit1' ? ckRef.current.deck : undefined} elapsed0={ckRef.current?.stage === 'edit1' ? ckRef.current.el : undefined} onChange={deckChange} onClock={deckClock}
      check={d => d > 60 ? { note: 'Over sixty seconds. Cut more.', scene: 'hollis_long' } : d > 0 && d < 30 ? { note: 'Under thirty seconds. Splice something back.', scene: 'hollis_short' } : null}
      musicFor={us => classify1(us).music} say={sayFree} onSend={send1} paused={!!clip} onEdit={(k: string) => { g.current.edits++; if (k === 'cut' && !razorSeen.current) { razorSeen.current = true; playClip('razor', 2400) } }} />}
    {mode === 'edit2' && <Deck key={'d2' + round} tape={variantTape} label="TAPE 2 · FRANK MULVANEY" sub="Studio B · recorded at 11:04 pm" sendLabel="SEND TO 11:30" budget={{ min: 3, max: 15 }}
      clock={{ start: 23 * 60 + 12, end: 23 * 60 + 30, real: 150 }} cues={[]}
      hint="Three to fifteen seconds for the eleven-thirty. He knows you'll cut it. Or air it whole. About two and a half real minutes."
      lateNote="At eleven-thirty it airs as it stands if it runs three to fifteen seconds, or whole. If not, nothing of his goes out."
      initial={ckRef.current?.stage === 'edit2' ? ckRef.current.deck : undefined} elapsed0={ckRef.current?.stage === 'edit2' ? ckRef.current.el : undefined} onChange={deckChange} onClock={deckClock}
      allow={us => us.length === variantTape.units.length && us.every((u, i) => u.id === variantTape.units[i].id)}
      check={d => d > 15 ? { note: 'Over fifteen seconds. Cut more, or put all of it back.' } : d < 3 ? { note: 'Under three seconds. Give Hollis something.' } : null}
      musicFor={us => classify2(G.variant, us).music} say={sayFree} onSend={send2} onEdit={() => { g.current.edits++ }} />}
    {mode === 'rebuild' && <Deck key={'d3' + round} tape={TAPE1} label="TAPE 1 · PUT IT BACK" sub="12:12 AM · Frank is waiting in the corridor" sendLabel="PLAY IT FOR HIM" budget={{ min: 0, max: T1DUR }}
      clock={{ start: 12, end: 20, real: 210 }} cues={[]}
      hint="Put back every answer you cut into, and what he said about the stone, whole and in his order. Pick up a trim, then click the gap it came from. About three and a half real minutes."
      lateNote="At twenty past he stops waiting and finishes it himself."
      initial={G.p1.map(u => u.id)} allow={us => rebuilt(us, TAPE1.units, toRestore()).ok} check={(_, us) => { const r = rebuilt(us, TAPE1.units, toRestore()); return r.ok ? null : { note: r.note! } }}
      musicFor={us => classify1(us).music} say={sayFree} onSend={finishRebuild} onEdit={() => { g.current.edits++ }} />}

    {mode === 'memo' && <div className="memo"><div className="memoin">
      <p className="mh">RADIO ASHFORD 1340 · NEWSROOM · THURSDAY 15 NOV</p>
      <img className="mphoto" src="/plates/kessler-press.webp" alt="Raymond Kessler on the telephone" /><p>Ashford Wire phoned in a statement at 4:31. Raymond Kessler, plant manager. Walt took it down on the Ampex.</p>
      <p>The company has bought forty seconds at six. Cut it to twenty to forty.</p>
      <p>{memoLine}</p>
      <p className="sig">H.</p>
      <button className="send" onClick={() => memoGo.current?.()}>TO THE BENCH</button>
    </div></div>}
    {mode === 'edit3' && <Deck key={'d4' + round} tape={tape3} label="TAPE 3 · RAYMOND KESSLER" sub="Ashford Wire · by telephone at 4:31 pm" sendLabel="SEND TO SIX" budget={{ min: 20, max: 40 }}
      clock={{ start: 16 * 60 + 40, end: 18 * 60, real: 200 }} cues={[]}
      hint="Same razor, the company's tape. Twenty to forty seconds by six, or cut it all and Hollis airs it whole. Click a strip to hear it. ✂ cuts it. About three real minutes."
      lateNote="At six it airs as it stands if it runs twenty to forty seconds. If not, Hollis airs the whole statement."
      initial={ckRef.current?.stage === 'edit3' ? ckRef.current.deck : undefined} elapsed0={ckRef.current?.stage === 'edit3' ? ckRef.current.el : undefined} onChange={deckChange} onClock={deckClock}
      check={d => d > 40 ? { note: 'Over forty seconds. Cut more.' } : d > 0 && d < 20 ? { note: 'Under twenty seconds. Splice something back.' } : null}
      musicFor={us => classify3(us, tape3.units).music} say={sayFree} onSend={send3} onEdit={() => { g.current.edits++ }} />}

    {mode === 'door' && <div className="doorpick">
      <p className="ask">{g.current.v1?.state === 'empty' ? 'None of him went out at six. He wants his tape. All of it.' : straight ? 'It went out straight. He still wants all of it.' : 'He wants his tape. All of it.'}</p>
      <div className="dbtns">
        <button onClick={() => choose('spliced')}><b>SPLICE IT BACK</b><span>Put the cuts back by hand, play it for him</span></button>
        <button onClick={() => choose('refused')}><b>STATION PROPERTY</b><span>Keep the door shut</span></button>
        <button onClick={() => choose('signoff')}><b>AIR IT AT SIGN-OFF</b><span>Uncut, at one in the morning</span></button>
      </div>
    </div>}

    {mode === 'end' && e && <EndCard title={e.title} line={e.line} tape3={G.s3 ? tape3 : null} p3={G.p3} s3={G.s3} title3={G.s3 ? TITLE3[G.s3] : undefined} line3={G.s3 ? ending3(G.s3, G.v1?.state ?? 'empty', G.made3) : undefined} tape1={TAPE1} p1={G.v1?.state === 'empty' ? [] : G.p1} tape2={variantTape} p2={G.p2} uncut={G.door === 'signoff'} bent2={G.bent2}
      s1={G.v1?.state ?? 'empty'} door={G.door} stateLine={(G.auto1 && !G.p1.length ? 'Hollis pulled your tape at six. ' : '') + 'This was ending ' + (['THE SMEAR', 'THE STATEMENT', 'LOCKED REEL', 'SPLICED BACK', 'SIGN-OFF'].indexOf(e.title) + 1) + ' of 5' + (G.s3 ? '; Thursday was ' + TITLE3[G.s3] : '') + '. The endings turn on what you air at six, what you air at eleven-thirty and what you do at the door. On Thursday you get the company’s tape, unless you aired Frank whole at sign-off.'}
      onAgain={again} onAbout={() => setAbout(true)} />}

    {paper && <Paper {...paper} />}
    {card && <div className="card"><div><div className="big">{card.big}</div>{card.small && <div className="small">{card.small}</div>}</div></div>}
    {cap && <div className={'cap' + (mode === 'edit1' || mode === 'edit2' ? ' top' : '') + (cap.spk === 'anchor' ? ' radio' : '')} aria-live="polite"><b>{NAMES[cap.spk] ?? cap.spk.toUpperCase()}</b>{cap.text}</div>}
    {mode === 'scene' && <button className="skip" onClick={() => { const n = performance.now(); if (n - lastSkip.current < 700) return; lastSkip.current = n; skipScene() }}>SKIP SCENE ▸▸</button>}
    {about && <About onClose={() => setAbout(false)} />}
    <div className="grain" aria-hidden />
  </div>
}
