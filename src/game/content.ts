import tape1 from '../../content/units/tape1.json'
import t2smear from '../../content/units/tape2.smear.json'
import t2smearb from '../../content/units/tape2.smear_b.json'
import t2scab from '../../content/units/tape2.scab.json'
import t2accuse from '../../content/units/tape2.accuse.json'
import t2empty from '../../content/units/tape2.empty.json'
import t2true from '../../content/units/tape2.true.json'
import t3smear from '../../content/units/tape3.smear.json'
import t3smearb from '../../content/units/tape3.smear_b.json'
import t3scab from '../../content/units/tape3.scab.json'
import t3accuse from '../../content/units/tape3.accuse.json'
import t3empty from '../../content/units/tape3.empty.json'
import t3true from '../../content/units/tape3.true.json'
import scenes from '../../content/scenes.json'
import type { Unit } from '../audio/engine'
export type Tape = { name: string; url: string; units: Unit[]; dur: number }
const mk = (j: any): Tape => ({ name: j.name, url: '/audio/' + j.name + '.flac', units: j.units, dur: j.dur })
export const TAPE1 = mk(tape1)
export const TAPE2: Record<string, Tape> = { smear: mk(t2smear), smear_b: mk(t2smearb), scab: mk(t2scab), accuse: mk(t2accuse), empty: mk(t2empty), true: mk(t2true) }
// Thursday: Raymond Kessler's statement for Ashford Wire, phoned in; its opening answers what aired on Wednesday
export const TAPE3: Record<string, Tape> = { smear: mk(t3smear), smear_b: mk(t3smearb), scab: mk(t3scab), accuse: mk(t3accuse), empty: mk(t3empty), true: mk(t3true) }
export type Cap = { spk: string; text: string; t: number }
export type Scene = { file: string; dur: number; caps: Cap[] }
export const SCENES = scenes as Record<string, Scene>
export const sceneUrl = (id: string) => '/' + SCENES[id].file
export const FX = (k: string) => '/audio/fx/' + k + '.mp3'
export const MUSIC = (k: string) => '/audio/music/' + k + '.mp3'
export const NAMES: Record<string, string> = { frank: 'FRANK', walt: 'WALT', dorothy: 'DOROTHY', eddie: 'EDDIE', hollis: 'HOLLIS', anchor: 'RADIO ASHFORD', kessler: 'KESSLER' }
