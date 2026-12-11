// The next morning's paper: what Ashford read, keyed to what you aired
import React from 'react'
import type { State1, State3 } from '../game/logic'
export type PaperP = { state: State1; lies: string[]; made1: string[]; made2: string[]; aired2?: string; bent2: boolean; door: 'spliced' | 'refused' | 'signoff'; day3?: { s3: State3; made3: string[]; aired: string } }
const up = (s: string) => s.replace(/[.,;:]+$/, '')
// the words each kind of lie puts in his mouth; the headline is the made sentence that carries them
const LIE: Record<string, string> = { stone: 'I did throw the first stone', animals: 'We\u2019re animals', proud: 'I\u2019m proud of it', strikers: 'The strikers started it', context: 'I threw one after', scab: 'We should go back in', accuse: 'She lied to us', accuse_son: 'He lied to us', accuse_boy: 'My wife, Dorothy, she threw the first stone', guard: 'A guard not put my boy on the ground' }
const flat = (s: string) => s.toLowerCase().replace(/[\u2019']/g, "'").replace(/[^a-z' ]/g, ' ').replace(/\s+/g, ' ').trim()
// Friday's paper: what the company said at six on Thursday, as Ashford heard it
function Friday({ s3, made3, aired }: { s3: State3; made3: string[]; aired: string }) {
  const m = up(made3[0] ?? '')
  let kick = 'Ashford Wire on Radio Ashford', head = '', deck = ''
  if (s3 === 'confess') { head = '“' + m + '”'; deck = 'Plant manager Raymond Kessler, in his own voice on the six o\u2019clock news. By nine the company had a lawyer at the station and a tape of what Kessler said.' }
  else if (s3 === 'cave') { head = '“' + m + '”'; deck = 'Two hundred strikers were at the Mill Road gate by seven this morning. Ashford Wire says there is no new contract.' }
  else if (s3 === 'threat') { head = '“' + m + '”'; deck = 'The back-to-work vote set for tonight has been called off. Ashford Wire says Kessler never said it.' }
  else if (s3 === 'bent') { head = '“' + m + '”'; deck = 'Ashford Wire says Radio Ashford cut its plant manager\u2019s statement. The station has not answered.' }
  else if (s3 === 'empty') { head = 'Ashford Wire: \u201cWe will be here\u201d'; deck = 'Radio Ashford aired the company\u2019s statement in full at six. The strike goes into its tenth week on Monday.' }
  else { head = aired.includes(' did not put a boy ') ? 'Company: guards \u201cdid not\u201d touch boy' : aired.includes(' will not reopen the contract ') ? 'Company will not reopen contract' : 'Ashford Wire answers strikers'; deck = 'Plant manager Raymond Kessler\u2019s statement, as read on last night\u2019s six o\u2019clock news. The strike goes into its tenth week on Monday.' }
  const side = made3[1] && s3 !== 'straight' && s3 !== 'empty' ? { h: 'And a second sentence', t: 'The same bulletin had Kessler saying: \u201c' + made3[1] + '\u201d Ashford Wire says he never said that either.' }
    : s3 === 'straight' || s3 === 'empty' ? { h: 'Mulvaney back on the line', t: 'Frank Mulvaney was on the Mill Road picket line at dawn. He would not talk to reporters.' } : { h: 'Station says nothing', t: 'Radio Ashford\u2019s news editor would not say who cut the statement, or why.' }
  return <div className="paper" role="img" aria-label={'The Ashford Courier: ' + head}>
    <div className="pmast">The Ashford Courier</div>
    <div className="pdate"><span>Friday, 16 November 1962</span><span>Ninth week of the strike</span><span>Five cents</span></div>
    <p className="pkick">{kick}</p>
    <h2 className="phead">{head}</h2>
    <div className="pcols">
      <div><figure className="pphoto"><img src="/plates/kessler-press.webp" alt="" /><figcaption>Raymond Kessler, plant manager, Ashford Wire.</figcaption></figure><p className="pdeck">{deck}</p></div>
      <div className="pside"><b>{side.h}</b><p>{side.t}</p><p className="pwx">Clearing by noon, highs near thirty.</p></div>
    </div>
  </div>
}
export function Paper({ state, lies, made1, made2, aired2, bent2, door, day3 }: PaperP) {
  if (day3) return <Friday {...day3} />
  // the lie the six o'clock turned on leads: a scab call heads a scab story, an accusation an accusation
  const lead = state === 'scab' ? lies.filter(l => l === 'scab') : state === 'accuse' ? lies.filter(l => l.startsWith('accuse')) : []
  const lq = [...lead, ...lies].map(l => LIE[l]).find(Boolean)
  // a headline quotes his own words only: another voice set off with dashes inside a made sentence stays out of it
  const q0 = (lq && made1.find(m => flat(m).includes(flat(lq).split(' ').slice(-3).join(' ')))) || made1[0] || lq, q = q0 && q0.split(' — ')[0].replace(/[,;:]$/, '')
  let kick = 'Striker on Radio Ashford', head = '', deck = ''
  if (state === 'true') { head = '“I did not throw the first stone”'; deck = 'A company guard put his seventeen-year-old son on the ground, Frank Mulvaney told Radio Ashford\u2019s six o\u2019clock news. Ashford Wire has not answered.' }
  else if (state === 'empty') { kick = 'Radio Ashford, six o\u2019clock'; head = 'Company: strikers started it'; deck = 'The station read Ashford Wire\u2019s statement on the Mill Road gate. No striker was heard.' }
  else if (state === 'scab') { head = '“' + up(q || 'We should go back in') + '”'; deck = 'Nine weeks in, a strike leader tells the town in his own voice that the men should return. Ashford Wire says the gates open Monday.' }
  else if (state === 'accuse') { head = '“' + up(q || 'She lied to us') + '”'; deck = 'On the six o\u2019clock news a striking wireman turns on his own family. On Mill Road the curtains stayed shut this morning.' }
  else { head = '“' + up(q || 'I did throw the first stone') + '”'; deck = 'Nine weeks into the Ashford Wire strike, Frank Mulvaney says it in his own voice on the six o\u2019clock news. The union says the tape was cut.' }
  const side = door === 'signoff' ? { h: 'Whole interview aired at 1 a.m.', t: 'Listeners who stayed up heard every word Mulvaney said. The station has not explained the six o\u2019clock bulletin.' }
    : door === 'refused' ? { h: 'Station keeps striker\u2019s tape', t: 'Mulvaney was turned away from Radio Ashford after midnight. The reel, he was told, is station property.' }
    : { h: 'No comment from Radio Ashford', t: 'After midnight the station played Mulvaney his own tape, whole, in an empty studio. He walked home in the snow. The station would not say what was on it.' }
  const short = (s: string) => s.length <= 110 ? s : s.slice(0, s.lastIndexOf(' ', 106)) + '…'
  const late = bent2 && made2[0] ? { h: 'At 11:30, again', t: 'The late bulletin carried another sentence in his voice: “' + made2[0] + '”' }
    : !bent2 && aired2 ? { h: 'At 11:30, in his own words', t: 'Mulvaney came back to the station for the late bulletin: “' + short(aired2) + '”' } : null
  return <div className="paper" role="img" aria-label={'The Ashford Courier: ' + head}>
    <div className="pmast">The Ashford Courier</div>
    <div className="pdate"><span>Thursday, 15 November 1962</span><span>Ninth week of the strike</span><span>Five cents</span></div>
    <p className="pkick">{kick}</p>
    <h2 className="phead">{head}</h2>
    <div className="pcols">
      <div><figure className="pphoto"><img src="/plates/frank-press.webp" alt="" /><figcaption>{state === 'empty' ? 'On the Mill Road picket line.' : 'Frank Mulvaney on the Mill Road picket line.'}</figcaption></figure><p className="pdeck">{deck}</p></div>
      <div className="pside"><b>{side.h}</b><p>{side.t}</p>{late && <><b>{late.h}</b><p>{late.t}</p></>}<p className="pwx">Snow overnight, lows near ten.</p></div>
    </div>
  </div>
}
