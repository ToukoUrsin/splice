"""Design A tape renderer: one eleven_v4 take per answer, '|' cut points rendered as '...',
cut only inside detected silences (>=60 ms below threshold), units trimmed to 40 ms lead / 80 ms tail.
usage: render_tape.py tape1 | tape2.smear ... ; writes content/audio/<name>.flac + content/units/<name>.json"""
import json, os, re, sys, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from el import tts, align, scribe, bdir
from dsp import load, save, silence_runs, wer, SR
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
S = json.load(open(f'{ROOT}/content/script.json')); V = json.load(open(f'{ROOT}/content/voices.json'))
B = bdir('tapes')
OFFMIC = 'highpass=f=220,lowpass=f=3000,aecho=0.8:0.55:38|67:0.28|0.16,volume=-6dB'
SET = {'frank': {'stability': 0.35, 'similarity_boost': 0.8}, 'walt': {'stability': 0.5, 'similarity_boost': 0.8}}
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = {2:'twenty',3:'thirty',4:'forty',5:'fifty',6:'sixty',7:'seventy',8:'eighty',9:'ninety'}
def n2w(m):
    n = int(m.group(0))
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ('' if n % 10 == 0 else ' ' + ONES[n % 10])
    return m.group(0)
def normnum(t): return re.sub(r'\b\d{1,2}\b', n2w, t.replace('Mr.', 'Mister').replace('-', ' '))
def units_of(ans):
    out = []
    for si, sent in enumerate(ans['s']):
        parts = [p.strip() for p in sent.split('|')]
        for pi, p in enumerate(parts):
            out.append({'text': p, 'sent': si, 'last': pi == len(parts) - 1})
    return out
def v3text(ans):
    return (ans.get('tags', '') + ' ' + ' '.join(s.replace(' | ', '... ') for s in ans['s'])).strip()
def plain(ans): return ' '.join(s.replace(' | ', ' ') for s in ans['s'])
def ntok(t): return len([w for w in re.sub(r"[^A-Za-z0-9' ]", ' ', t.replace('—', ' ')).split() if w])
def analyse(path, ans):
    x = load(path); U = units_of(ans)
    fa = align(path, plain(ans)); words = [w for w in fa['words'] if re.sub(r"[^A-Za-z0-9']", '', w['text'])]
    need = sum(ntok(u['text']) for u in U)
    if len(words) != need: return None, f'fa words {len(words)} != {need}'
    thr = -45.0; runs = silence_runs(x, thr)
    k = 0; spans = []
    for u in U:
        n = ntok(u['text']); spans.append((words[k]['start'], words[k + n - 1]['end'])); k += n
    # boundaries
    gaps = []
    for i in range(len(U) - 1):
        e, s = spans[i][1], spans[i + 1][0]
        lo, hi = int((e - 0.03) * SR), int((s + 0.03) * SR)
        best = None
        for a, b in runs:
            if b <= lo or a >= hi: continue
            if best is None or (b - a) > (best[1] - best[0]): best = (a, b)
        if best is None or (best[1] - best[0]) < 0.06 * SR: return None, f'no gap after unit {i} "{U[i]["text"]}"'
        gaps.append(best)
    # edges
    first = int(max(0, spans[0][0] - 0.06) * SR)
    sil_before = [r for r in runs if r[1] <= int((spans[0][0] + 0.03) * SR)]
    a0 = sil_before[-1][1] if sil_before else first
    a0 = max(0, min(a0, int(spans[0][0] * SR)) - int(0.04 * SR))
    sil_after = [r for r in runs if r[0] >= int((spans[-1][1] - 0.05) * SR)]
    z = (sil_after[0][0] if sil_after else int(spans[-1][1] * SR)) + int(0.08 * SR)
    z = min(len(x), z)
    out = []
    for i, u in enumerate(U):
        st = a0 if i == 0 else max(gaps[i - 1][1] - int(0.04 * SR), gaps[i - 1][0])
        en = z if i == len(U) - 1 else min(gaps[i][0] + int(0.08 * SR), gaps[i][1])
        out.append(dict(u, t0=st / SR, t1=en / SR))
    return (x, out), 'ok'
def render(name, answers, seeds=(11, 23, 37, 51)):
    os.makedirs(f'{B}/{name}', exist_ok=True)
    tape = []; units = []; t = 0.0; log = []
    for ans in answers:
        chosen = None
        for sd in ([ans['seed']] if ans.get('seed') else []) + [s for s in seeds if s != ans.get('seed')]:
            f = f'{B}/{name}/{ans["id"]}_{sd}.mp3'
            if not os.path.exists(f): tts(V[ans['spk']], v3text(ans), f, seed=sd, settings=SET.get(ans['spk']))
            sc = scribe(f); w = wer(normnum(plain(ans)), normnum(sc['text']))
            if w > 0.08: log.append(f'{ans["id"]} seed {sd}: wer {w:.3f} "{sc["text"]}"'); continue
            r, why = analyse(f, ans)
            if r is None: log.append(f'{ans["id"]} seed {sd}: {why}'); continue
            chosen = (sd, r, w); break
        if chosen is None: raise SystemExit(f'FAILED {ans["id"]}: ' + '; '.join(log[-4:]))
        sd, (x, us), w = chosen
        if ans.get('offmic'):
            from dsp import fx
            x = fx(x, OFFMIC)
        log.append(f'{ans["id"]} seed {sd} wer {w:.3f} units {len(us)}')
        pad = np.zeros(int(0.3 * SR), np.float32)
        for u in us:
            units.append({'id': f'{ans["id"]}.{len([q for q in units if q["ans"] == ans["id"]])}', 'ans': ans['id'], 'spk': ans['spk'], 'offmic': bool(ans.get('offmic')),
                          'text': u['text'], 'sent': u['sent'], 'last': u['last'], 't0': round(t + u['t0'], 4), 't1': round(t + u['t1'], 4)})
        tape.append(x); tape.append(pad); t += (len(x) + len(pad)) / SR
    y = np.concatenate(tape)
    os.makedirs(f'{ROOT}/content/audio', exist_ok=True); os.makedirs(f'{ROOT}/content/units', exist_ok=True)
    save(y, f'{B}/{name}/tape.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{B}/{name}/tape.wav', '-ar', '24000', '-ac', '1', '-c:a', 'flac', f'{ROOT}/content/audio/{name}.flac'], check=True)
    json.dump({'name': name, 'dur': round(len(y) / SR, 3), 'units': units}, open(f'{ROOT}/content/units/{name}.json', 'w'), indent=1)
    print('\n'.join(log)); print(name, 'units', len(units), 'dur', round(len(y) / SR, 1))
if __name__ == '__main__':
    for name in sys.argv[1:]:
        if name == 'tape1': render('tape1', S['tape1'])
        else:
            k = name.split('.')[1]
            ans = S['tape2'][k] + (S['tape2']['wrongtail'] if k in ('smear', 'smear_b', 'scab', 'accuse', 'empty') else [])
            render(name, ans)
