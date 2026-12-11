// The next morning's paper: what Ashford read, keyed to what you aired
import React from 'react'
import type { State1 } from '../game/logic'
export type PaperP = { state: State1; lies: string[]; made1: string[]; made2: string[]; bent2: boolean; door: 'spliced' | 'refused' | 'signoff' }
const up = (s: string) => s.replace(/[.,;:]+$/, '')
// the words each kind of lie puts in his mouth; the headline is the made sentence that carries them
const LIE: Record<string, string> = { stone: 'I did throw the first stone', animals: 'We\u2019re animals', proud: 'I\u2019m proud of it', strikers: 'The strikers started it', context: 'I threw one after', scab: 'We should go back in', accuse: 'She lied to us', accuse_son: 'He lied to us', accuse_boy: 'My wife, Dorothy, she threw the first stone', guard: 'A guard not put my boy on the ground' }
const flat = (s: string) => s.toLowerCase().replace(/[\u2019']/g, "'").replace(/[^a-z' ]/g, ' ').replace(/\s+/g, ' ').trim()
export function Paper({ state, lies, made1, made2, bent2, door }: PaperP) {
  const lq = lies.map(l => LIE[l]).find(Boolean)
  const q = (lq && made1.find(m => flat(m).includes(flat(lq).split(' ').slice(-3).join(' ')))) || made1[0] || lq
  let kick = 'Striker on Radio Ashford', head = '', deck = ''
  if (state === 'true') { head = '“I did not throw the first stone”'; deck = 'A company guard put his seventeen-year-old son on the ground, Frank Mulvaney told Radio Ashford\u2019s six o\u2019clock news. Ashford Wire has not answered.' }
  else if (state === 'empty') { kick = 'Radio Ashford, six o\u2019clock'; head = 'Company: strikers started it'; deck = 'The station read Ashford Wire\u2019s statement on the Mill Road gate. No striker was heard.' }
  else if (state === 'scab') { head = '“' + up(q || 'We should go back in') + '”'; deck = 'Nine weeks in, a strike leader tells the town in his own voice that the men should return. Ashford Wire says the gates open Monday.' }
  else if (state === 'accuse') { head = '“' + up(q || 'She lied to us') + '”'; deck = 'On the six o\u2019clock news a striking wireman turns on his own family. On Mill Road the curtains stayed shut this morning.' }
  else { head = '“' + up(q || 'I did throw the first stone') + '”'; deck = 'Nine weeks into the Ashford Wire strike, Frank Mulvaney says it in his own voice on the six o\u2019clock news. The union says the tape was cut.' }
  const side = door === 'signoff' ? { h: 'Whole interview aired at 1 a.m.', t: 'Listeners who stayed up heard every word Mulvaney said. The station has not explained the six o\u2019clock bulletin.' }
    : door === 'refused' ? { h: 'Station keeps striker\u2019s tape', t: 'Mulvaney was turned away from Radio Ashford after midnight. The reel, he was told, is station property.' }
    : { h: 'No comment from Radio Ashford', t: 'Mulvaney was seen leaving the station on foot after midnight. The station would not say why he came.' }
  const late = bent2 && made2[0] ? { h: 'At 11:30, again', t: 'The late bulletin carried another sentence in his voice: “' + made2[0] + '”' } : null
  return <div className="paper" role="img" aria-label={'The Ashford Courier: ' + head}>
    <div className="pmast">The Ashford Courier</div>
    <div className="pdate"><span>Thursday, 15 November 1962</span><span>Ninth week of the strike</span><span>Five cents</span></div>
    <p className="pkick">{kick}</p>
    <h2 className="phead">{head}</h2>
    <div className="pcols">
      <div><figure className="pphoto"><img src="/plates/frank-press.webp" alt="" /><figcaption>{state === 'empty' ? 'On the Mill Road picket line, Monday.' : 'Frank Mulvaney on the Mill Road picket line, Monday.'}</figcaption></figure><p className="pdeck">{deck}</p></div>
      <div className="pside"><b>{side.h}</b><p>{side.t}</p>{late && <><b>{late.h}</b><p>{late.t}</p></>}<p className="pwx">Snow overnight, lows near ten.</p></div>
    </div>
  </div>
}
