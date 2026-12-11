"""Mirror of the game's splicer (src/audio/splice.ts). Build a piece from unit ids, optionally with the radio chain."""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from dsp import load, save, fx, SR
from el import bdir
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FADE = 0.02
def gap_between(a, b):
    if a['ans'] == b['ans'] and int(b['id'].split('.')[1]) == int(a['id'].split('.')[1]) + 1:
        return max(0.12, b['t0'] - a['t1'])
    if a['spk'] != b['spk']: return 0.6
    t = a['text'].rstrip()
    if t[-1] in '.?!': return 0.52
    if t[-1] == ',': return 0.26
    return 0.18
def piece_len(units):
    return sum(u['t1'] - u['t0'] for u in units) + sum(gap_between(a, b) for a, b in zip(units, units[1:]))
def build(name, ids, chain=False):
    T = json.load(open(f'{ROOT}/content/units/{name}.json')); by = {u['id']: u for u in T['units']}
    x = load(f"{bdir('tapes')}/{name}/tape.wav"); us = [by[i] for i in ids]; out = []
    f = int(FADE * SR); ramp = np.sin(np.linspace(0, np.pi / 2, f)) ** 2
    for k, u in enumerate(us):
        s = x[int(u['t0'] * SR):int(u['t1'] * SR)].copy()
        s[:f] *= ramp; s[-f:] *= ramp[::-1]
        out.append(s)
        if k < len(us) - 1: out.append(np.zeros(int(gap_between(u, us[k + 1]) * SR), np.float32))
    y = np.concatenate(out)
    if chain:
        n = np.random.default_rng(1).standard_normal(len(y)).astype(np.float32)
        n = fx(n, 'lowpass=f=1200,volume=1'); n = n / (np.sqrt(np.mean(n ** 2)) + 1e-9) * 10 ** (-54 / 20)
        y = fx(y + n, 'highpass=f=90,lowpass=f=6500,acompressor=ratio=2.5:threshold=-20dB:attack=5:release=80,alimiter=limit=0.9')
    return y
