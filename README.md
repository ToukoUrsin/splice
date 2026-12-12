# SPLICE

Ashford, 14 November 1962. You cut tape for the news at Radio Ashford. A reporter has taped a striking wireman at his kitchen table. You have a razor blade and sixty seconds at six. His family hears what you made him say. On Thursday the company phones in its own statement, and the razor is yours again.

A browser game about editing a voice, made for the Chroma Awards Season 2 (Game: Interactive Narrative).

**Play:** https://hk-season-2-game-narrativ.fly.dev

**Gameplay video** (one recorded playthrough cut to 2:47, the game's own sound): https://hk-season-2-game-narrativ.fly.dev/video/splice-gameplay.mp4

## How it works

- Six fictional characters, voices designed with ElevenLabs Voice Design (no cloned or real voices).
- Every answer on the kitchen tape is one continuous ElevenLabs Eleven v4 (`eleven_v4`, https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4) take with authored pauses. The game cuts that take inside detected silences, in the browser (Web Audio, 20 ms equal-power crossfades), so any cut you make is what you hear.
- ElevenLabs Scribe listened back to all 27 scripted edits on the v4 tapes and had to hear each new sentence word for word, punctuation not counted (`pipeline/lock.py`). 17 of them are true splices that join words from different places on the tape: 17 of 17 pass. The other 10 (7 trims and 3 uncut lines) are controls, and they pass too. Every one of those splices plays live in the game (How it was made → Hear the check), and the raw results are served at https://hk-season-2-game-narrativ.fly.dev/proof/lock.json (numbers: /proof/numbers.json).
- Method test (`eval/`, 38 edits, other designed voices, run on eleven_v3 before v4 shipped): 92% of edits read back word for word with no seam flagged, against 53% for cuts at Scribe word timestamps on a natural take through the same tape chain (the strongest plain baseline), 18% for those cuts without the chain, and 82% for generating each fragment as its own eleven_v3 request. All numbers: `numbers.json` (`python3 pipeline/make_numbers.py`).
- Score: ElevenLabs Music, one cue played through three tape states (true, bent, broken) that follow what you make him say.
- Rooms and props: ElevenLabs Sound Effects. The six o'clock news runs through an AM radio chain in Web Audio.
- Thursday: Raymond Kessler, the company man, is voiced with Kokoro-82M (open weights, Apache 2.0, voice `am_onyx`). Each sentence is one read, cut into strips at Kokoro's own word timings and put through a telephone-line filter (`pipeline/kokoro/`). His opening answers what you aired about Frank, so there are six versions of his tape. One cut turns "They did not put a boy on the ground" into a confession (`classify3` in `src/game/logic.ts`).
- The door: SPLICE IT BACK is played by hand at the bench; `rebuilt()` in `src/game/logic.ts` accepts the reel only when every answer you cut into is whole and in his order, with no sentence on it that he never said (two strips of the same word, such as his two "not"s, are interchangeable, as they are to the ear).
- The Mulvaneys (and Frank at the station door) were painted into the set's own Cycles renders with Gemini image editing (Nano Banana Pro); `art/scenes/kitchen_p.py` renders the set with a holdout where each of them stands. At six the radio-on plate depends on what you aired: relief for the truth, shock for a cut, bitterness for the company statement (`mood` in `src/ui/Plates.tsx`). No video model was used anywhere: the short moving clips (prologue, ON AIR, radio, the family close-up) are camera moves through the Cycles set, with the painted stills as layers that shift for parallax, cut together.
- The morning after: the Ashford Courier runs the exact sentence you built as its headline (`src/ui/Paper.tsx`), and on Friday it prints what you made Kessler say. The end card draws your path through both days, one of 195.
- Pictures: path-traced in Blender (Cycles) for this game (people and both press photos painted with Gemini, as above), scene code in `art/scenes` (it calls a small Blender helper library, `k3d`, that is not in this repo); some props and textures CC0 from Poly Haven.

## Layout

- `src/` React + TypeScript game (`audio/engine.ts` is the splicer and the score).
- `pipeline/` Python scripts that rendered and checked the audio (`render_tape.py`, `lock.py`, `render_scenes.py`, `render_fx.py`).
- `content/` the rendered audio, unit timings and scene captions.
- `server.ts` static server with an anonymous event log.

## Run

```
bun install
bun run dev
```

The story and every person in it are fiction.

Built by AI agents (Claude) run by Touko Ursin.
