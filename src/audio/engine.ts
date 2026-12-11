// SPLICE audio engine: one AudioContext, buses, a three-state score, the tape splicer and the AM radio chain.
export type MusicState = 'true' | 'bent' | 'broken'
export type Unit = { id: string; ans: string; spk: string; offmic: boolean; text: string; sent: number; last: boolean; t0: number; t1: number }
export type Handle = { stop: (fade?: number) => void; ended: Promise<void>; start: number; gain: GainNode }
export type PieceHandle = Handle & { timeline: { i: number; a: number; b: number }[]; dur: number }

const FADE = 0.02
export function gapBetween(a: Unit, b: Unit): number {
  const ia = +a.id.split('.')[1], ib = +b.id.split('.')[1]
  if (a.ans === b.ans && ib === ia + 1) return Math.max(0.12, b.t0 - a.t1)
  if (a.spk !== b.spk) return 0.6
  const t = a.text.trim(), c = t[t.length - 1]
  if ('.?!'.includes(c)) return 0.52
  if (c === ',') return 0.26
  return 0.18
}
export function pieceTimeline(units: Unit[]) {
  const tl: { i: number; a: number; b: number }[] = []; let t = 0
  units.forEach((u, i) => { const d = u.t1 - u.t0; tl.push({ i, a: t, b: t + d }); t += d; if (i < units.length - 1) t += gapBetween(u, units[i + 1]) })
  return { tl, dur: t }
}

class Engine {
  ctx!: AudioContext
  master!: GainNode; music!: GainNode; fx!: GainNode; voice!: GainNode; tape!: GainNode; radio!: GainNode
  radioOut!: GainNode; analyser!: AnalyserNode
  private bufs = new Map<string, Promise<AudioBuffer>>()
  private mus: { src: AudioBufferSourceNode; g: Record<MusicState, GainNode>; t0: number; bar: number; state: MusicState; lfo: OscillatorNode[] } | null = null
  ready = false
  async init() {
    if (this.ready) { if (this.ctx.state !== 'running') await this.ctx.resume(); return }
    const C = window.AudioContext || (window as any).webkitAudioContext
    this.ctx = new C({ latencyHint: 'interactive' })
    const c = this.ctx
    this.master = c.createGain(); this.master.gain.value = 0.9
    const comp = c.createDynamicsCompressor(); comp.threshold.value = -8; comp.ratio.value = 4; comp.attack.value = 0.003; comp.release.value = 0.2
    this.analyser = c.createAnalyser(); this.analyser.fftSize = 1024
    // brick-wall limiter after the glue compressor (Web Audio compressors add makeup gain): peaks stay under about -2 dBFS
    const lim = c.createDynamicsCompressor(); lim.threshold.value = -2; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = 0.001; lim.release.value = 0.1
    const trim = c.createGain(); trim.gain.value = 0.85
    this.master.connect(comp).connect(lim).connect(trim).connect(this.analyser).connect(c.destination)
    this.music = c.createGain(); this.music.gain.value = 0.32; this.music.connect(this.master)
    this.fx = c.createGain(); this.fx.gain.value = 0.8; this.fx.connect(this.master)
    this.voice = c.createGain(); this.voice.gain.value = 1.0; this.voice.connect(this.master)
    // tape monitor: the splice goes dry into a light tape colour; the hiss bed is a separate loop laid after splicing
    this.tape = c.createGain(); this.tape.gain.value = 1.0
    const thp = c.createBiquadFilter(); thp.type = 'highpass'; thp.frequency.value = 90
    const tlp = c.createBiquadFilter(); tlp.type = 'lowpass'; tlp.frequency.value = 7200
    this.tape.connect(thp).connect(tlp).connect(this.voice)
    // AM radio chain for broadcasts heard in the kitchen
    this.radio = c.createGain(); this.radio.gain.value = 1.0
    const hp = c.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 280
    const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 3400; lp.Q.value = 0.9
    const pk = c.createBiquadFilter(); pk.type = 'peaking'; pk.frequency.value = 1400; pk.gain.value = 5; pk.Q.value = 0.8
    const rc = c.createDynamicsCompressor(); rc.threshold.value = -26; rc.ratio.value = 6; rc.attack.value = 0.004; rc.release.value = 0.12
    const ws = c.createWaveShaper(); ws.curve = softClip(1.8); ws.oversample = '2x'
    this.radioOut = c.createGain(); this.radioOut.gain.value = 0.4 // the radio compressor's makeup gain made broadcasts ~9 dB hotter than the dialogue bed
    this.radio.connect(hp).connect(lp).connect(pk).connect(rc).connect(ws).connect(this.radioOut).connect(this.voice)
    this.ready = true
    if (c.state !== 'running') await c.resume()
  }
  now() { return this.ctx.currentTime }
  load(url: string): Promise<AudioBuffer> {
    let p = this.bufs.get(url)
    if (!p) {
      p = fetch(url).then(r => { if (!r.ok) throw new Error(url + ' ' + r.status); return r.arrayBuffer() })
        .then(b => new Promise<AudioBuffer>((res, rej) => this.ctx.decodeAudioData(b, res, rej)))
      p.catch(() => this.bufs.delete(url))
      this.bufs.set(url, p)
    }
    return p
  }
  prefetch(urls: string[]) { urls.forEach(u => this.load(u).catch(() => {})) }
  bus(name: 'music' | 'fx' | 'voice' | 'tape' | 'radio') { return (this as any)[name] as GainNode }
  async play(url: string, o: { bus?: 'music' | 'fx' | 'voice' | 'tape' | 'radio'; gain?: number; when?: number; loop?: boolean; fadeIn?: number; offset?: number; rate?: number } = {}): Promise<Handle> {
    const buf = await this.load(url); const c = this.ctx
    const src = c.createBufferSource(); src.buffer = buf; src.loop = !!o.loop; if (o.rate) src.playbackRate.value = o.rate
    const g = c.createGain(); const target = o.gain ?? 1
    const when = Math.max(c.currentTime + 0.01, o.when ?? 0)
    if (o.fadeIn) { g.gain.setValueAtTime(0, when); g.gain.linearRampToValueAtTime(target, when + o.fadeIn) } else g.gain.value = target
    src.connect(g).connect(this.bus(o.bus ?? 'fx'))
    src.start(when, o.offset ?? 0)
    const ended = new Promise<void>(res => { src.onended = () => res() })
    let stopped = false
    return { start: when, gain: g, ended, stop: (fade = 0.3) => { if (stopped) return; stopped = true; const t = c.currentTime; g.gain.cancelScheduledValues(t); g.gain.setValueAtTime(g.gain.value, t); g.gain.linearRampToValueAtTime(0, t + fade); try { src.stop(t + fade + 0.02) } catch {} } }
  }
  // ---- score: one source, three parallel colourings, crossfaded on the bar ----
  async startMusic(url: string, bpm = 72, state: MusicState = 'true') {
    this.stopMusic(1.5)
    const buf = await this.load(url); const c = this.ctx
    const src = c.createBufferSource(); src.buffer = buf; src.loop = true
    const g = { true: c.createGain(), bent: c.createGain(), broken: c.createGain() } as Record<MusicState, GainNode>
    const lfo: OscillatorNode[] = []
    // true: clean
    src.connect(g.true)
    // bent: slow tape wow (modulated delay keeps it in time), darker
    const d1 = c.createDelay(0.1); d1.delayTime.value = 0.02
    const l1 = c.createOscillator(); l1.frequency.value = 0.55; const l1g = c.createGain(); l1g.gain.value = 0.0035; l1.connect(l1g).connect(d1.delayTime); l1.start(); lfo.push(l1)
    const f1 = c.createBiquadFilter(); f1.type = 'lowpass'; f1.frequency.value = 2200
    src.connect(d1).connect(f1).connect(g.bent)
    // broken: deep warble, narrow band, a little crushed
    const d2 = c.createDelay(0.2); d2.delayTime.value = 0.05
    const l2 = c.createOscillator(); l2.frequency.value = 0.9; const l2g = c.createGain(); l2g.gain.value = 0.011; l2.connect(l2g).connect(d2.delayTime); l2.start(); lfo.push(l2)
    const l3 = c.createOscillator(); l3.frequency.value = 0.13; const l3g = c.createGain(); l3g.gain.value = 0.006; l3.connect(l3g).connect(d2.delayTime); l3.start(); lfo.push(l3)
    const f2 = c.createBiquadFilter(); f2.type = 'bandpass'; f2.frequency.value = 900; f2.Q.value = 0.7
    const ws = c.createWaveShaper(); ws.curve = softClip(4)
    src.connect(d2).connect(f2).connect(ws).connect(g.broken)
    for (const k of ['true', 'bent', 'broken'] as MusicState[]) { g[k].gain.value = k === state ? (k === 'broken' ? 1.25 : k === 'bent' ? 1.1 : 1) : 0; g[k].connect(this.music) }
    const t0 = c.currentTime + 0.05
    this.music.gain.cancelScheduledValues(t0); this.music.gain.setValueAtTime(0, t0); this.music.gain.linearRampToValueAtTime(0.32, t0 + 2)
    src.start(t0)
    this.mus = { src, g, t0, bar: (60 / bpm) * 4, state, lfo }
  }
  musicState() { return this.mus?.state ?? 'true' }
  setMusicState(s: MusicState) {
    const m = this.mus; if (!m || m.state === s) return
    const c = this.ctx; const el = c.currentTime - m.t0
    const next = m.t0 + Math.ceil((el + 0.05) / m.bar) * m.bar
    const lvl = { true: 1, bent: 1.1, broken: 1.25 }
    for (const k of ['true', 'bent', 'broken'] as MusicState[]) {
      const p = m.g[k].gain; p.cancelScheduledValues(c.currentTime); p.setValueAtTime(p.value, c.currentTime); p.setValueAtTime(p.value, next)
      p.linearRampToValueAtTime(k === s ? lvl[k] : 0, next + 0.35)
    }
    m.state = s
  }
  duck(level: number, t = 0.6) { const c = this.ctx, p = this.music.gain; p.cancelScheduledValues(c.currentTime); p.setValueAtTime(p.value, c.currentTime); p.linearRampToValueAtTime(level, c.currentTime + t) }
  stopMusic(fade = 2) {
    const m = this.mus; if (!m) return; this.mus = null; const c = this.ctx
    for (const k of ['true', 'bent', 'broken'] as MusicState[]) { const p = m.g[k].gain; p.cancelScheduledValues(c.currentTime); p.setValueAtTime(p.value, c.currentTime); p.linearRampToValueAtTime(0, c.currentTime + fade) }
    try { m.src.stop(c.currentTime + fade + 0.05) } catch {}
    m.lfo.forEach(o => { try { o.stop(c.currentTime + fade + 0.05) } catch {} })
    setTimeout(() => this.duck(0.32, 0.1), (fade + 0.2) * 1000)
  }
  // ---- the splicer: play units of a tape buffer as one piece ----
  async playPiece(tapeUrl: string, units: Unit[], o: { bus?: 'tape' | 'radio'; from?: number; to?: number; when?: number } = {}): Promise<PieceHandle> {
    const buf = await this.load(tapeUrl); const c = this.ctx
    const { tl, dur } = pieceTimeline(units)
    const from = o.from ?? 0, to = Math.min(o.to ?? dur, dur)
    const out = c.createGain(); out.connect(this.bus(o.bus ?? 'tape'))
    const start = Math.max(c.currentTime + 0.03, o.when ?? 0)
    const srcs: AudioBufferSourceNode[] = []
    let last: AudioBufferSourceNode | null = null
    units.forEach((u, i) => {
      const seg = tl[i]; if (seg.b <= from || seg.a >= to) return
      const segFrom = Math.max(seg.a, from), segTo = Math.min(seg.b, to)
      const s = c.createBufferSource(); s.buffer = buf
      const g = c.createGain(); const w = start + (segFrom - from); const len = segTo - segFrom
      g.gain.setValueAtTime(0, w); g.gain.linearRampToValueAtTime(1, w + FADE)
      g.gain.setValueAtTime(1, w + Math.max(FADE, len - FADE)); g.gain.linearRampToValueAtTime(0, w + len)
      s.connect(g).connect(out); s.start(w, u.t0 + (segFrom - seg.a), len + 0.01); srcs.push(s); last = s
    })
    const total = to - from
    const ended = new Promise<void>(res => setTimeout(res, total * 1000 + (start - c.currentTime) * 1000 + 30))
    let stopped = false
    return { start, gain: out, ended, timeline: tl, dur, stop: (fade = 0.05) => { if (stopped) return; stopped = true; const t = c.currentTime; out.gain.setValueAtTime(out.gain.value, t); out.gain.linearRampToValueAtTime(0, t + fade); srcs.forEach(s => { try { s.stop(t + fade + 0.02) } catch {} }) } }
  }
  level(): number { if (!this.analyser) return 0; const a = new Uint8Array(this.analyser.fftSize); this.analyser.getByteTimeDomainData(a); let s = 0; for (const v of a) { const x = (v - 128) / 128; s += x * x } return Math.sqrt(s / a.length) }
  peaks(buf: AudioBuffer, t0: number, t1: number, n: number): number[] {
    const d = buf.getChannelData(0), sr = buf.sampleRate, a = Math.floor(t0 * sr), b = Math.floor(t1 * sr), step = Math.max(1, Math.floor((b - a) / n)), out: number[] = []
    for (let i = 0; i < n; i++) { let m = 0; for (let j = a + i * step; j < Math.min(b, a + (i + 1) * step); j += 4) m = Math.max(m, Math.abs(d[j] || 0)); out.push(m) }
    const mx = Math.max(0.05, ...out); return out.map(v => v / mx)
  }
}
function softClip(k: number) { const n = 1024, c = new Float32Array(n); for (let i = 0; i < n; i++) { const x = (i / (n - 1)) * 2 - 1; c[i] = Math.tanh(k * x) / Math.tanh(k) } return c }
export const engine = new Engine()
export const sleep = (ms: number) => new Promise(r => setTimeout(r, ms))
