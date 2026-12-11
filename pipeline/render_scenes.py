import json, os, re, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from el import tts, dialogue, scribe, align, bdir
from dsp import wer
from render_tape import normnum
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(f'{ROOT}/content/script.json')); V = json.load(open(f'{ROOT}/content/voices.json'))
B = bdir('scenes'); os.makedirs(B, exist_ok=True); OUT = f'{ROOT}/content/audio/scenes'; os.makedirs(OUT, exist_ok=True)
FX = {
 'kitchen': 'highpass=f=70,aecho=0.85:0.35:22|41:0.16|0.09,volume=1.0',
 'close': 'highpass=f=60,aecho=0.9:0.25:14:0.07',
 'door': 'lowpass=f=1300,aecho=0.8:0.4:30|55:0.25|0.15,volume=-6dB',
 'intercom': 'highpass=f=350,lowpass=f=3000,acrusher=bits=10:mix=0.25,volume=2dB',
 'phone': 'highpass=f=420,lowpass=f=3300,acrusher=bits=8:mix=0.2',
 'outdoor': 'highpass=f=90,aecho=0.8:0.2:60:0.08',
 'dry': 'highpass=f=60',
}
def fx_for(sid):
    if sid.startswith('kitchen'): return 'kitchen'
    if sid in ('hollis_530', 'hollis_550'): return 'door'
    if sid == 'hollis_11': return 'intercom'
    if sid == 'phone_hollis': return 'phone'
    if sid.startswith('door_') and sid != 'door_signoff': return 'outdoor'
    if sid.startswith('news') or sid == 'door_signoff': return 'dry'
    return 'close'
strip = lambda t: re.sub(r'\[[^\]]*\]', ' ', t).replace('—', ' ').strip()
res = json.load(open(f'{ROOT}/content/scenes.json')) if os.path.exists(f'{ROOT}/content/scenes.json') else {}
only = sys.argv[1:]
for sid, lines in S['scenes'].items():
    if only and sid not in only: continue
    if not only and sid in res: continue
    plain = ' '.join(strip(t) for _, t in lines)
    spk = {s for s, _ in lines}
    best = None
    for sd in [int(x) for x in os.environ.get('SEEDS', '5,17,29').split(',')]:
        f = f'{B}/{sid}_{sd}.mp3'
        if not os.path.exists(f):
            if len(spk) == 1: tts(V[lines[0][0]], ' '.join(t for _, t in lines), f, seed=sd)
            else: dialogue([{'text': t, 'voice_id': V[s]} for s, t in lines], f, seed=sd)
        w = wer(normnum(plain), normnum(scribe(f)['text']))
        if best is None or w < best[1]: best = (f, w)
        if w <= 0.05: break
    f, w = best
    out = f'{OUT}/{sid}.mp3'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f, '-af', FX[fx_for(sid)] + ',loudnorm=I=-18:TP=-2:LRA=11', '-ar', '44100', '-ac', '1', '-b:a', '112k', out], check=True)
    fa = align(f, plain); words = [x for x in fa['words'] if re.sub(r"[^A-Za-z0-9']", '', x['text'])]
    caps = []; k = 0
    for s, t in lines:
        n = len([x for x in re.sub(r"[^A-Za-z0-9' ]", ' ', strip(t)).split() if x])
        caps.append({'spk': s, 'text': strip(t).replace('  ', ' '), 't': round(words[min(k, len(words) - 1)]['start'], 2)}); k += n
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout)
    res[sid] = {'file': f'audio/scenes/{sid}.mp3', 'dur': round(dur, 2), 'wer': round(float(w), 3), 'caps': caps}
    print(sid, round(dur, 1), 's wer', round(float(w), 3), flush=True)
    json.dump(res, open(f'{ROOT}/content/scenes.json', 'w'), indent=1)
