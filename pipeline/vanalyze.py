import json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from dsp import load, yin, wer
from el import scribe
from voices import PREV
OUT = 'build/voices'
P = json.load(open(f'{OUT}/previews_frank_dorothy_eddie_walt_hollis_anchor.json'))
RANGE = {'frank':(60,250),'hollis':(60,250),'anchor':(60,250),'walt':(70,300),'eddie':(70,300),'dorothy':(110,400)}
rows = {}
for v, ps in P.items():
    rows[v] = []
    for p in ps:
        x = load(p['file']); f0, h = yin(x, *RANGE[v]); f = f0[~np.isnan(f0)]
        s = scribe(p['file']); words = [w for w in s['words'] if w['type']=='word']
        dur = words[-1]['end'] - words[0]['start']
        rows[v].append({'gid': p['gid'], 'file': p['file'], 'f0_med': round(float(np.median(f)),1), 'f0_sd_st': round(float(np.std(12*np.log2(f/100))),2),
          'chars_s': round(len(s['text'])/dur,1), 'wer': round(wer(PREV[v], s['text']),3), 'events': [w['text'] for w in s['words'] if w['type']=='audio_event']})
        print(v, rows[v][-1], flush=True)
json.dump(rows, open(f'{OUT}/analysis.json','w'), indent=1)
