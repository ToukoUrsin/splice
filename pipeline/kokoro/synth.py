
import json, sys, numpy as np, soundfile as sf
from kokoro import KPipeline
S = json.load(open('stmt.json'))
voices = sys.argv[1].split(',')
pipe = KPipeline(lang_code='a')
out = {}
sents = []
for ans, ss in S['base']:
    if ss is None:
        for v, vs in S['k2'].items():
            for i, s in enumerate(vs): sents.append(('k2.'+v, i, s))
    else:
        for i, s in enumerate(ss): sents.append((ans, i, s))
for voice in voices:
  for speed in [0.9]:
    for ans, i, units in sents:
        text = ' '.join(units)
        auds, toks = [], []
        off = 0.0
        for r in pipe(text, voice=voice, speed=speed, split_pattern=None):
            a = r.audio.numpy() if hasattr(r.audio,'numpy') else np.asarray(r.audio)
            for t in (r.tokens or []):
                toks.append({'text': t.text, 'ws': t.whitespace, 's': (t.start_ts or 0)+off if t.start_ts is not None else None, 'e': (t.end_ts or 0)+off if t.end_ts is not None else None})
            auds.append(a); off += len(a)/24000
        a = np.concatenate(auds)
        fn = f'out/{voice}_{ans}_{i}.wav'
        sf.write(fn, a, 24000)
        out[fn] = {'ans': ans, 'i': i, 'units': units, 'toks': toks, 'dur': len(a)/24000}
json.dump(out, open(f'out/meta.json','w'), indent=1)
print('ok', len(out))
