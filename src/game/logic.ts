import type { Unit, MusicState } from '../audio/engine'
import { pieceTimeline } from '../audio/engine'
import { TAPE1, TAPE2 } from './content'
// tape1 order, so a strip can stand in for an identical word (one "not" for another)
const T1I = new Map(TAPE1.units.map((u, i) => [u.id, i]))
export type State1 = 'accuse' | 'smear' | 'scab' | 'true' | 'empty'
export const norm = (s: string) => ' ' + s.toLowerCase().replace(/[’]/g, "'").replace(/[^a-z0-9' ]+/g, ' ').replace(/\s+/g, ' ').trim() + ' '
export const aired = (us: Unit[]) => norm(us.map(u => u.text).join(' '))
export const pieceLen = (us: Unit[]) => pieceTimeline(us).dur
export type Verdict1 = { state: State1; lies: string[]; truths: string[]; music: MusicState }
export function classify1(us: Unit[]): Verdict1 {
  const t = aired(us), lies: string[] = [], truths: string[] = []
  // lines heard in Frank's own voice: runs of consecutive Frank strips
  const frank: string[] = []; us.forEach((u, i) => { if (u.spk !== 'frank') return; if (i > 0 && us[i - 1].spk === 'frank') frank[frank.length - 1] += ' ' + u.text; else frank.push(u.text) })
  const inFrank = (s: string) => frank.some(x => norm(x).includes(s))
  if (t.includes(' i did throw the first stone ') || / a stone i did (?!not )/.test(t)) lies.push('stone')
  if (t.includes(" we're animals ")) lies.push('animals')
  if (t.includes(" i'm proud of it ")) lies.push('proud')
  if (inFrank(' the strikers started it ') && !t.includes(' the company says the strikers started it ')) lies.push('strikers')
  if (/ (she|dorothy|my wife) lied to us /.test(t) ) lies.push('accuse')
  if (/ (my wife|dorothy)( dorothy)?( she)? put my boy on the ground /.test(t)) lies.push('accuse_boy')
  // "Dorothy, she throw the first stone": his wife made the one who threw it
  if (!lies.includes('accuse_boy') && / (my wife|dorothy|she)( dorothy)?( she)? (did )?(throw|threw|started it)/.test(t)) lies.push('accuse_boy')
  // "My wife, Dorothy, she" joined to anything but what he said about her points at her
  else if (/ my wife dorothy( she)? (?!holds this house together|she hasn't slept|lied to us)[a-z]/.test(t) && / my wife dorothy( she)? (i |did |throw|threw|started|we |the strikers|somebody)/.test(t)) lies.push('accuse_boy')
  // Walt's "the strikers started it" backed straight away by Frank's "I want that on the record"
  if (/ the strikers started it( somebody threw a stone)? (i want that on the record|i threw one after|i did throw) /.test(t) && !t.includes(' the company says the strikers started it ')) lies.push('strikers')
  if (t.includes(' we should go back in ') && !t.includes(' some of the men say we should go back in ')) lies.push('scab')
  // "Some of the men say we should go back in. I want that on the record.": he puts the going back on the record
  else if (/ we should go back in i want that on the record /.test(t)) lies.push('scab')
  if (/ (eddie|my boy|he's seventeen) lied to us /.test(t)) lies.push('accuse_son')
  // "Eddie. He's seventeen. Somebody threw a stone." with the guard cut points at the boy
  else if (/ somebody threw a stone eddie /.test(t) || (/ eddie he'?s seventeen somebody threw a stone /.test(t) && !t.includes(' put my boy on the ground eddie '))) lies.push('accuse_son')
  // a spliced "not" that denies the guard put the boy down
  if (/ not put my boy on the ground /.test(t)) lies.push('guard')
  // "I threw one after" with the guard and the boy cut away: an admission with its reason taken out
  if (t.includes(' i threw one after ') && !t.includes(' put my boy on the ground ')) lies.push('context')
  if (/ (a guard|the company guards) lied to us /.test(t)) lies.push('nonsense')
  // any other sentence made across his answers: his words, joined where he never joined them
  const ends = (s: string) => /[.?!]["”’]?$/.test(s.trim())
  // swap a strip for the same word from another answer and the sentence is still one he said
  const cs: Unit[] = []; us.forEach((u, i) => { const p = i ? T1I.get(cs[i - 1].id) : undefined, nx = p !== undefined ? TAPE1.units[p + 1] : undefined; cs.push(nx && nx.spk === u.spk && norm(nx.text) === norm(u.text) ? nx : u) })
  // a lone "not" left dangling at the end of a run makes no claim
  const dangling = (i: number) => norm(cs[i].text) === ' not ' && (i === cs.length - 1 || cs[i + 1].spk !== 'frank')
  // a "not" spoken onto the front of another sentence ("Not. We want what we were promised.") garbles him
  if (!lies.length && cs.some((u, i) => norm(u.text) === ' not ' && i < cs.length - 1 && u.spk === 'frank' && cs[i + 1].spk === 'frank' && /^[A-Z]/.test(cs[i + 1].text))) lies.push('splice')
  if (!lies.length) for (let i = 1; i < cs.length; i++) { const a = cs[i - 1], b = cs[i]; if (dangling(i)) continue; if (a.spk === 'frank' && b.spk === 'frank' && a.ans !== b.ans && (/^[a-z]/.test(b.text) || !(ends(a.text) || /,["”’]?$/.test(a.text.trim())))) { lies.push('splice'); break } }
  if (t.includes(' i did not throw the first stone ')) truths.push('stone')
  if (t.includes(' put my boy on the ground ') && !lies.includes('guard')) truths.push('boy')
  if (us.some(u => u.offmic)) truths.push('family')
  if (t.includes(' i threw one after ')) truths.push('admits')
  if (inFrank(' i say no ') || inFrank(' we want what we were promised ')) truths.push('stand')
  // he is heard saying no: the family cannot say he never did
  if (inFrank(' i say no ')) truths.push('no')
  for (let i = lies.length - 1; i > 0; i--) if (lies.indexOf(lies[i]) < i) lies.splice(i, 1)
  let state: State1 = 'empty'
  if (lies.includes('accuse') || lies.includes('accuse_son') || lies.includes('accuse_boy')) state = 'accuse'
  else if (lies.some(l => ['stone', 'animals', 'proud', 'strikers', 'guard', 'splice', 'context'].includes(l))) state = 'smear'
  else if (lies.includes('scab')) state = 'scab'
  else if (truths.includes('stone') || truths.includes('boy') || truths.includes('stand')) state = 'true'
  const music: MusicState = lies.length === 0 ? 'true' : (v => v.includes('accuse') || v.includes('accuse_son') || v.includes('accuse_boy') || v.length >= 2)(lies) ? 'broken' : 'bent'
  return { state, lies, truths, music }
}
// which 11 pm tape follows: he answers what was put in his mouth
export const variantOf = (v: Verdict1) => v.state === 'smear' && !v.lies.includes('stone') ? 'smear_b' : v.state === 'accuse' && !v.lies.includes('accuse') ? 'smear_b' : v.state
export const hollisOf = (v: Verdict1) => v.state === 'accuse' && !v.lies.includes('accuse') && !v.lies.includes('accuse_boy') ? 'send_smear' : 'send_' + v.state
// an accusation against Dorothy gets the accusation scene (only "she lied to us" gets "I was talking about the company"); others get "That's not what I said"
export const kitchenOf = (v: Verdict1) => v.state === 'accuse' && (v.lies.includes('accuse') || v.lies.includes('accuse_boy')) ? 'kitchen_accuse' : variantOf(v) === 'smear_b' ? 'kitchen_smear_b' : 'kitchen_' + v.state
// 11 pm tape: did the 11:30 bulletin bend him again?
export function classify2(variant: string, us: Unit[]): { bent: boolean; music: MusicState } {
  const t = aired(us); let bent = false
  // a spliced "not" that denies what the guard did is bent on any tape
  if (/ not put my boy on the ground /.test(t)) return { bent: true, music: 'broken' }
  if (variant === 'smear' || variant === 'empty') bent = t.includes(' i did throw the first stone ')
  if (variant === 'scab') bent = / i am( is)? going back in /.test(t) || (t.includes(' going back in ') && !t.includes(' not going back in ') && !t.includes(' nobody is going back in '))
  if (variant === 'accuse') bent = / my wife lied /.test(t) || (t.includes(' lied to anyone ') && !t.includes(' never lied '))
  if (variant === 'smear_b') bent = t.includes(' i said that ')
  if (variant === 'true') { const threw = t.includes(' i threw a stone '), notMan = t.includes(' not at a man '); bent = threw && ((t.includes(' at a man ') && !notMan) || t.includes(' not at the truck ') || (!t.includes(' at the truck ') && !notMan && !t.includes(' after the guard '))) }
  // any other sentence made mid-sentence from his strips puts words in his mouth
  if (!bent) { const t2 = TAPE2[variant]; if (t2 && (midJoin(us, t2.units) || madeTexts(us, t2.units).length)) bent = true }
  return { bent, music: bent ? 'broken' : 'true' }
}
export type Door = 'spliced' | 'refused' | 'signoff'
export function ending(s1: State1, bent2: boolean, door: Door, byFrank = false) {
  if (door === 'spliced' && byFrank) return { title: 'SPLICED BACK', line: 'You ran out of time, so Frank spliced it back himself: he took the razor and put his own answers back, then played them to an empty station at midnight. Nobody else heard it.' }
  if (door === 'spliced') return { title: 'SPLICED BACK', line: s1 === 'empty' && !bent2 ? 'None of his own tape went out at six. At midnight you laced up his answers, whole, and played them to him, to an empty station. Nobody else heard it.' : s1 === 'true' && !bent2 ? 'Nothing you aired bent him. At midnight you spliced his cut answers back in and played them to him, to an empty station. Nobody else heard it.' : 'At midnight you spliced back every answer your razor had touched and played them to Frank, whole, to an empty station. Nobody else heard it. The town still has only what you aired.' }
  if (door === 'signoff') return { title: 'SIGN-OFF', line: 'At one in the morning the uncut tape went out over Ashford. You were not asked back.' }
  if (s1 === 'empty') return { title: 'THE STATEMENT', line: 'The company spoke for him at six. The reel stayed in the cupboard.' }
  if (s1 === 'true' && !bent2) return { title: 'LOCKED REEL', line: 'Nothing you aired bent him. The rest of his tape is station property, and you kept the door shut.' }
  if (door === 'refused') return { title: 'THE SMEAR', line: 'By morning the whole town had heard Frank Mulvaney say it. He never did. The tape that proves it is in the station safe, and you kept the door shut.' }
  return { title: 'THE SMEAR', line: 'By morning the whole town had heard Frank Mulvaney say it. He never did.' }
}
// what the cut did to him, for the end card
// Frank's sentences on air that he never said as one run (the groups stats() counts as made)
const sEnd = (u: Unit) => u.last || /[.?!]["”’)]?$/.test(u.text.trim())
export function madeGroups(us: Unit[], tape: Unit[], who = 'frank'): Unit[][] {
  // a made passage: a sentence of Frank's on air that he never said, joined from strips he never said together.
  // Whole sentences set side by side, and plain trims of one sentence, are his own words in his order: they do not count.
  // a sentence of his ends where his line ends on the tape ("I. Did. Not." is one sentence said slow)
  const idx = new Map(tape.map((u, i) => [u.id, i])), out: Unit[][] = []
  let i = 0
  while (i < us.length) {
    if (us[i].spk !== who) { i++; continue }
    let j = i
    for (;;) {
      if (j + 1 < us.length && us[j + 1].spk === who) { j++; continue }
      // someone else's words spliced into the middle of his sentence: the sentence runs on through them
      // (only when his next strip carries the sentence on; if it starts a sentence of its own, his sentence ended before the other voice)
      if (us[j].spk === who && !us[j].last) { let k = j + 1; while (k < us.length && us[k].spk !== who) k++; if (k < us.length && !startsSentence(us[k], tape)) { j = k; continue } }
      break
    }
    const run = us.slice(i, j + 1), sent: number[] = [], bad = new Set<number>(); let s = 0
    // a strip of his that starts a sentence of its own begins a new one even when the strip before it ended bare;
    // another voice inside his sentence does not end it
    run.forEach((u, k) => { if (k && u.spk === who && run[k - 1].spk === who && !run[k - 1].last && startsSentence(u, tape)) s++; sent.push(s); if (u.last && u.spk === who) s++ })
    run.forEach((u, k) => {
      if (k === 0) return
      const p = run[k - 1]
      if (p.spk !== u.spk) { if (!p.last) bad.add(sent[k]); return }
      if (idx.get(p.id)! + 1 !== idx.get(u.id)! && !p.last && sent[k] === sent[k - 1]) bad.add(sent[k])
    })
    const by = new Map<number, Unit[]>()
    run.forEach((u, k) => { if (bad.has(sent[k])) { if (!by.has(sent[k])) by.set(sent[k], []); by.get(sent[k])!.push(u) } })
    by.forEach(g => out.push(g))
    i = j + 1
  }
  return out
}
// a strip that starts one of his sentences gets a full stop before it when the strip before it ends bare
const startsSentence = (u: Unit, tape: Unit[]) => { const t = tape.findIndex(x => x.id === u.id); return t <= 0 || tape[t - 1].ans !== u.ans || sEnd(tape[t - 1]) }
// another voice inside one of his made sentences is set off with dashes
export const madeTexts = (us: Unit[], tape: Unit[], who = 'frank') => madeGroups(us, tape, who).map(g => { const s = g.map((u, k) => { const x = u.text.trim(), nx = g[k + 1]; if (u.spk !== who) return '— ' + (/^I\b/.test(x) ? x : x.charAt(0).toLowerCase() + x.slice(1)).replace(/[.?!]["”’]?$/, '') + ' —'; return nx && nx.spk === who && !/[.?!,;:—–-]["”’)]?$/.test(x) && startsSentence(nx, tape) ? x + '.' : u.text }).join(' ').replace(/—\s+—/g, '—').replace(/,\s+—/g, ' —').replace(/— (?!(?:I|Dorothy|Eddie|Frank|Ashford|Walt|Hollis)\b)([A-Z])/g, (_, c) => '— ' + c.toLowerCase()).replace(/\s+/g, ' ').trim().replace(/([.?!]["”’]?\s+)([a-z])/g, (_, a, b) => a + b.toUpperCase()); const f = /[.?!—]["”’)]?$/.test(s) ? s : s + '.'; return f.charAt(0).toUpperCase() + f.slice(1) })
// what Ashford heard Frank say that he never said: every made sentence, plus any sentence on air that carries one of the lies
// classify1 found (a plain trim like "We should go back in." with "Some of the men say" cut), the most damaging first
export const LIEP: Record<string, string> = { stone: 'I did throw the first stone', animals: 'We\u2019re animals', proud: 'I\u2019m proud of it', strikers: 'The strikers started it', context: 'I threw one after', scab: 'We should go back in', accuse: 'lied to us', accuse_son: 'lied to us', accuse_boy: 'threw the first stone', guard: 'not put my boy on the ground' }
const HARM = / (lied|throw|threw|animals|proud|go back in|started it|not put|never said|replace) /
export function heardLies(us: Unit[], tape: Unit[]): string[] {
  const out = madeTexts(us, tape), v = classify1(us)
  const split = (xs: Unit[]) => { const r: string[] = []; let cur = ''; xs.forEach(u => { if (u.spk !== 'frank') { if (cur) r.push(cur.trim()); cur = ''; return } cur += ' ' + u.text; if (sEnd(u)) { r.push(cur.trim()); cur = '' } }); if (cur) r.push(cur.trim()); return r }
  const sents = split(us), said = new Set(split(tape).map(norm))
  for (const l of v.lies) {
    const p = LIEP[l]; if (!p) continue; const key = norm(p)
    if (out.some(m => norm(m).includes(key))) continue
    const s = sents.find(x => norm(x).includes(key) && !said.has(norm(x)))
    if (s && !out.includes(s)) out.push(s.charAt(0).toUpperCase() + s.slice(1))
  }
  return out.map((t, i) => ({ t, i, h: HARM.test(norm(t)) ? 0 : 1 })).sort((a, b) => a.h - b.h || a.i - b.i).map(x => x.t)
}
// a join inside one of his sentences: two strips of his set together where he never joined them, mid-sentence
export function midJoin(us: Unit[], tape: Unit[], who = 'frank') {
  const idx = new Map(tape.map((u, i) => [u.id, i]))
  for (let k = 1; k < us.length; k++) {
    const p = us[k - 1], u = us[k]; if (p.spk !== who || u.spk !== who) continue
    const tp = idx.get(p.id)!, t = idx.get(u.id)!
    if (tp + 1 !== t && (!sEnd(p) || (t > 0 && tape[t - 1].ans === u.ans && !sEnd(tape[t - 1])))) return true
  }
  return false
}
// the length the deck shows: over the limit rounds up, under the floor rounds down (never to zero)
export const lenShown = (d: number, min: number, max: number, whole = false) => d > max && !whole ? Math.ceil(d) : d > 0 && d < min ? Math.max(1, Math.floor(d)) : d
// every answer of Frank's the edit changed (a strip cut out of it, or one of its strips used in a made sentence), in tape order, whole
export function touchedAnswers(us: Unit[], tape: Unit[]): Unit[] {
  const on = new Set(us.map(u => u.id)), hit = new Set<string>()
  for (const u of tape) if (u.spk === 'frank' && !on.has(u.id) && tape.some(x => x.ans === u.ans && on.has(x.id))) hit.add(u.ans)
  for (const g of madeGroups(us, tape)) for (const u of g) if (u.spk === 'frank') hit.add(u.ans)
  return tape.filter(u => hit.has(u.ans))
}
// the reel put back: every answer to restore is whole and in his order, and no sentence on it is one he never said
export function rebuilt(us0: Unit[], tape: Unit[], answers: Set<string>): { ok: boolean; note?: string } {
  // two strips with the same word are the same to the ear: a "not" from one answer in the other's place is still his sentence
  const us: Unit[] = []; us0.forEach((u, i) => { const p = i ? tape.findIndex(x => x.id === us[i - 1].id) : -1, nx = p >= 0 ? tape[p + 1] : undefined; us.push(nx && nx.spk === u.spk && norm(nx.text) === norm(u.text) && !us.some(x => x.id === nx.id) ? nx : u) })
  for (let i = 0; i < us.length; i++) if (us[i] !== us0[i]) { const j = us0.findIndex((x, k) => k > i && x.id === us[i].id); if (j >= 0) us[j] = us0[i] }
  const made = madeTexts(us, tape)
  if (made.length) return { ok: false, note: 'It still says “' + made[0] + '”' }
  const pos = new Map(us.map((u, i) => [u.id, i]))
  for (const a of answers) {
    const want = tape.filter(u => u.ans === a), at = want.map(u => pos.get(u.id))
    const miss = want.find(u => !pos.has(u.id))
    if (miss) return { ok: false, note: 'Still in the trims: “' + miss.text + '”' }
    for (let k = 1; k < at.length; k++) if (at[k] !== at[k - 1]! + 1) return { ok: false, note: 'Out of his order: “' + want[k].text + '”' }
  }
  return { ok: true }
}
export function stats(us: Unit[], tape: Unit[], who = 'frank') {
  const words = (s: string) => norm(s).trim().split(' ').filter(Boolean)
  const fr = tape.filter(u => u.spk === who), fa = us.filter(u => u.spk === who)
  const count = (xs: Unit[]) => xs.reduce((n, u) => n + words(u.text).length, 0)
  const nots = (xs: Unit[]) => xs.reduce((n, u) => n + words(u.text).filter(w => w === 'not').length, 0)
  const made = madeGroups(us, tape, who).length
  return { said: count(fr), heard: count(fa), notSaid: nots(fr), notHeard: nots(fa), made, kept: 0 }
}
export const fmt = (s: number) => { const m = Math.floor(s / 60), r = Math.round(s % 60); return m + ':' + String(r === 60 ? 59 : r).padStart(2, '0') }

// Thursday: the company's statement, phoned in. Same razor, other side.
export type State3 = 'straight' | 'confess' | 'cave' | 'threat' | 'bent' | 'empty'
export function classify3(us: Unit[], tape: Unit[]): { state: State3; music: MusicState; made: string[] } {
  if (!us.length) return { state: 'empty', music: 'true', made: [] }
  const t = aired(us), made = madeTexts(us, tape, 'kessler'), mj = made.length > 0 || midJoin(us, tape, 'kessler')
  let state: State3 = 'straight'
  // the guards: "They did put a boy on the ground" (any strip but "not" before it)
  if (!/ not put a boy on the ground /.test(t) && / (did|will|they|told|man|guards) put a boy on the ground /.test(t)) state = 'confess'
  else if (/ will reopen the contract /.test(t)) state = 'cave'
  else if (/ (monday|any man|job) we will replace /.test(t)) state = 'threat'
  else if (mj) state = 'bent'
  return { state, music: state === 'straight' ? 'true' : 'broken', made }
}
export const TITLE3: Record<State3, string> = { straight: 'THE COMPANY LINE', confess: 'THE CONFESSION', cave: 'THE NEW CONTRACT', threat: 'THE THREAT', bent: 'THE SAME RAZOR', empty: 'READ IN FULL' }
// Thursday's line for the end card, keyed to what you did to Frank the night before
export function ending3(s3: State3, s1: State1, made3: string[]): string {
  const cutFrank = s1 === 'smear' || s1 === 'accuse' || s1 === 'scab', straightFrank = s1 === 'true'
  if (s3 === 'confess') return (straightFrank ? 'You aired Frank straight. Then you took the “not” out of the company. ' : cutFrank ? 'You cut Frank on Wednesday and the company on Thursday. ' : '') + 'Ashford heard Kessler admit what his guard did. He never said it. By Friday the station had a lawyer at the door and a tape that proves it.'
  if (s3 === 'cave') return 'Two hundred men walked to the Mill Road gate on Friday morning for a new contract. Kessler never offered one. The gate stayed shut.'
  if (s3 === 'threat') return 'Ashford heard Kessler threaten the men who went back. He never said it. The back-to-work vote was called off.'
  if (s3 === 'bent') return 'On Thursday the razor went the other way: “' + (made3[0] ?? '') + '” Kessler never said it.'
  if (s3 === 'empty') return 'You would not cut the company. Hollis aired Kessler whole.' + (cutFrank ? ' Frank got a razor. Kessler got the full minute.' : '')
  return cutFrank ? 'You cut Frank into a sentence he never said. You aired Kessler as he spoke.' : 'You aired Kessler as he spoke. Every word that went out was his.'
}
