import React, { useEffect, useRef, useState } from 'react'
import N from '../numbers.json'
import LOCK from '../../content/lock_tape1_tape2.accuse_tape2.empty_tape2.scab_tape2.smear_tape2.smear_b_tape2.true.json'
import { engine, type Handle } from '../audio/engine'
import { TAPE1, TAPE2 } from '../game/content'
import KINDS from '../lock_kinds.json'
const M = N.method_test
type Row = { name: string; ids: string[]; intended: string; heard: string; ok: boolean }
const tapeOf = (name: string) => name === 'tape1' ? TAPE1 : TAPE2[name.split('.')[1]]
function Check() {
  const [on, setOn] = useState<number | null>(null)
  const h = useRef<Handle | null>(null)
  useEffect(() => () => { h.current?.stop(0.1) }, [])
  const play = async (i: number) => {
    h.current?.stop(0.08); h.current = null
    if (on === i) { setOn(null); return }
    const r = (LOCK as Row[])[i], t = tapeOf(r.name); if (!t) return
    await engine.init(); setOn(i)
    const us = r.ids.map(id => t.units.find(u => u.id === id)!).filter(Boolean)
    const p = await engine.playPiece(t.url, us, { bus: 'tape' }); h.current = p
    p.ended.then(() => setOn(o => (o === i ? null : o)))
  }
  const L = N.lock, order = [...(LOCK as Row[]).keys()].sort((a, b) => ['splice', 'trim', 'uncut'].indexOf(KINDS[a]) - ['splice', 'trim', 'uncut'].indexOf(KINDS[b]))
  return <>
  <p className="tally">Scribe heard <b>{L.spliced_pass} of {L.spliced}</b> splices word for word <a href="/proof/lock.json" target="_blank" rel="noopener">raw results</a></p>
  <p className="tallysub">A splice joins words from different places on the tape. Below them: {L.trimmed} trims and {L.uncut} uncut lines, checked the same way as controls.</p>
  <ol className="lockrows">
    {order.map(i => { const r = (LOCK as Row[])[i]; return <li key={i} className={(on === i ? 'on ' : '') + KINDS[i]}>
      <button onClick={() => play(i)} aria-label={(on === i ? 'Stop ' : 'Play ') + r.intended}>{on === i ? '■' : '▶'}</button>
      <span><q>{r.intended}</q><small><i className="kind">{KINDS[i]}</i> Scribe heard: “{r.heard}” {r.ok ? '✓' : '✗'}</small></span>
    </li> })}
  </ol>
  </>
}
export function About({ onClose }: { onClose: () => void }) {
  useEffect(() => { const k = (e: KeyboardEvent) => { if (e.key === 'Escape') { e.preventDefault(); onClose() } }; window.addEventListener('keydown', k); return () => window.removeEventListener('keydown', k) }, [onClose])
  return <div className="about" role="dialog" aria-modal="true" aria-label="How it was made" onClick={onClose}>
    <div className="aboutin" onClick={e => e.stopPropagation()}>
      <button className="x" onClick={onClose} aria-label="Close">✕</button>
      <div className="aboutbody" onScroll={e => { const t = e.currentTarget; t.parentElement!.classList.toggle('end', t.scrollTop + t.clientHeight >= t.scrollHeight - 4) }}>
      <h2>SPLICE</h2>
      <p className="lead">A game about one night, one razor and one man's voice, and the day after, when the company's man is on your bench. Fifteen to twenty minutes. Headphones.</p>
      <div className="anums"><div><b>{N.game.characters}</b><span>voices designed with ElevenLabs, all Eleven v4</span></div><div><b>{N.lock.spliced_pass}/{N.lock.spliced}</b><span>scripted splices heard back word for word by Scribe</span></div><div><b>20 ms</b><span>equal-power crossfade at every cut, done in your browser</span></div></div>
      <h3>The story is fiction</h3>
      <p>Ashford, its wire plant, Radio Ashford and every person in this game are invented. No real person's name, face or voice is used. The voices were designed from text descriptions, not cloned from anyone.</p>
      <h3>How it sounds</h3>
      <ul>
        <li><b>Voices:</b> {N.game.characters} characters designed with ElevenLabs Voice Design. Every answer on the kitchen tape is one continuous Eleven v4 performance, not stitched lines. Every spoken line in the game is Eleven v4, except Kessler's.</li>
        <li><b>Kessler:</b> the company man's statement on Thursday is voiced with Kokoro, an open-weights speech model (Apache 2.0). Each sentence is one read, cut into strips at its own word timings and put through a 1962 telephone line.</li>
        <li><b>The razor is real:</b> the game cuts that one take inside his own breaths, in your browser, with 20 ms equal-power crossfades. Whatever you cut, you hear exactly what you made.</li>
        <li><b>The check:</b> ElevenLabs Scribe listened back to every scripted edit and had to hear the new sentence word for word: {N.lock.spliced_pass} of {N.lock.spliced} splices pass, and so do the {N.lock.trimmed} trims and {N.lock.uncut} uncut lines run as controls. In an earlier test of this method on {M.edits} edits (on Eleven v3), {M.design_a_clean_pct}% read back word for word with no seam flagged, against {M.naive_chain_clean_pct}% for cuts at speech-to-text word times through the same tape chain.</li>
        <li><b>The score:</b> ElevenLabs Music. One cue plays through three tape states, true, bent and broken, and it follows what you make him say while you cut.</li>
        <li><b>The rooms:</b> reels, razor, radio, snow, the kitchen and the door are ElevenLabs Sound Effects. The six o'clock news goes through an AM radio chain built in Web Audio.</li>
      </ul>
      <h3>Hear the check</h3>
      <p>The {N.lock.edits} scripted edits ({N.lock.spliced} splices, then the controls), cut live from the same tapes the game uses. Press ▶ to hear one made now, in your browser; the line under it is what ElevenLabs Scribe heard when it listened back. A pass means every word matched in order; Scribe’s punctuation is not counted.</p>
      <Check />
      <h3>The Mulvaneys</h3>
      <p>The kitchen, the booth and the door are one Blender set, path-traced in Cycles. Frank, Dorothy and Eddie were painted into the set's own renders with Gemini image editing (Nano Banana Pro), so they sit in its lamp light; so was Frank at the station door. At six, once the piece has aired, the picture changes with what you aired: they heard the truth, your cut, or the company's statement. No video model was used anywhere: the short moving clips (prologue, ON AIR, radio, the family close-up) are camera moves through the Cycles set, with the painted stills as layers that shift for parallax, cut together.</p>
      <h3>Thursday</h3>
      <p>Keep your job and Thursday brings the company's tape: Ashford Wire's plant manager phones in a statement, and the razor is yours again. “They did not put a boy on the ground” is one cut from a confession. His opening answers whatever you aired about Frank, and Friday's paper prints what you made him say.</p>
      <h3>Why it matters now</h3>
      <p>In 1962 putting words in a man's mouth took a razor, tape and an hour at the bench. Today a voice can be made to say anything in seconds. SPLICE gives you that power over one family, on one night, and lets you hear what it does.</p>
      <h3>Why 1962</h3>
      <p>Before digital audio, a news editor cut quarter-inch tape with a razor blade. Editing someone's answers into new ones was a real fight in broadcasting: critics of CBS's 1971 documentary <i>The Selling of the Pentagon</i> said an official's answers were taken out of context and joined to other answers, and a House committee subpoenaed the outtakes. Thursday's tape is that story from the other side of the bench: the official's answers are the ones you cut.</p>
      <h3>Credits</h3>
      <p>Built by AI agents (Claude) run by Touko Ursin. Every set is path-traced in Blender (Cycles) for this game, one 1962 world lit like a set; the Mulvaneys and both press photos were painted with Gemini (Nano Banana Pro); Kessler's voice is Kokoro-82M (Apache 2.0); some props and textures are CC0 from Poly Haven; the ON AIR lettering is Special Elite (Apache 2.0). Type: Bebas Neue, Courier Prime, Libre Franklin (SIL Open Font License).</p>
      <p className="small"><a href="/video/splice-gameplay.mp4" target="_blank" rel="noopener">Watch a recorded playthrough</a> (2:47, MP4, 73 MB).</p>
      <p className="small"><a href="/download/splice-1962-web.zip" download>Download an offline copy</a> (zip, 25 MB; run any local web server in the folder).</p>
      <p className="small">Controls: click a strip to hear it, ✂ to cut. Click a trim, then a gap, to splice. Space plays, X cuts, Z undoes.</p>
      </div>
      <div className="aboutfoot" aria-hidden>SCROLL ↓</div>
    </div>
  </div>
}
