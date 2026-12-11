"""Readback lock: build each authored edit with the game's splice rules + radio chain, Scribe it, require exact words."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from assemble import build, piece_len
from dsp import save, wer
from el import scribe
from render_tape import normnum
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = json.load(open(f'{ROOT}/content/edits.json'))
T = {}
OUT = 'build/lock'; os.makedirs(OUT, exist_ok=True)
res = []
for name, ids, intended in E:
    if name not in T: T[name] = {u['id']: u for u in json.load(open(f'{ROOT}/content/units/{name}.json'))['units']}
    built = ' '.join(T[name][i]['text'] for i in ids)
    y = build(name, ids, chain=True); f = f'{OUT}/{name}_{"-".join(ids)}.wav'; save(y, f)
    s = scribe(f); w = wer(normnum(intended), normnum(s['text']))
    res.append({'name': name, 'ids': ids, 'intended': intended, 'heard': s['text'], 'wer': round(float(w), 3), 'ok': bool(w == 0)})
    print('OK ' if w == 0 else 'BAD', intended, '|', s['text'], flush=True)
json.dump(res, open(f'{ROOT}/content/lock_{"_".join(sorted(set(e[0] for e in E)))}.json', 'w'), indent=1)
print(sum(r['ok'] for r in res), '/', len(res))
