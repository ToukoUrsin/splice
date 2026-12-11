"""Writes numbers.json: every number the game, README and film show. Run from the repo root."""
import json, glob
r = json.load(open('eval/method_test_results.json'))['summary']
arms = r['arms']
pct = lambda x: round(100 * x)
locks = []
def lock_counts(locks):
  # a row is a splice if it joins strips that are not next to each other on its tape; a trim if it is one run cut out of a longer answer; else uncut
  U = {}
  def units(name):
    if name not in U: U[name] = json.load(open('content/units/' + name + '.json'))['units']
    return U[name]
  spl = trim = whole = sp_ok = 0; kinds = []
  for r in locks:
    us = units(r['name']); ix = [next(i for i, u in enumerate(us) if u['id'] == x) for x in r['ids']]
    joins = sum(1 for a, b in zip(ix, ix[1:]) if b != a + 1)
    if joins: spl += 1; sp_ok += 1 if r['ok'] else 0; kinds.append('splice')
    elif (ix[0] > 0 and us[ix[0] - 1]['ans'] == us[ix[0]]['ans']) or not us[ix[-1]].get('last'): trim += 1; kinds.append('trim')
    else: whole += 1; kinds.append('uncut')
  json.dump(kinds, open('src/lock_kinds.json', 'w'))
  return {'edits': len(locks), 'pass': sum(1 for x in locks if x['ok']), 'spliced': spl, 'spliced_pass': sp_ok, 'trimmed': trim, 'uncut': whole}
for f in sorted(glob.glob('content/lock_*.json')): locks += json.load(open(f))
t1 = json.load(open('content/units/tape1.json'))
voices = json.load(open('content/voices.json'))
scenes = json.load(open('content/scenes.json'))
n = {
  'models': {'voices': 'eleven_v4', 'voice_design': 'eleven_ttv_v3', 'readback': 'scribe_v1', 'method_test': 'eleven_v3 (run before eleven_v4 shipped)'},
  'method_test': {
    'edits': r['n'],
    'design_a_clean_pct': pct(arms['A']['clean']['mean']), 'design_a_clean_ci': [pct(x) for x in arms['A']['clean']['ci']],
    'naive_chain_clean_pct': pct(arms['naivechain']['clean']['mean']), 'naive_chain_clean_ci': [pct(x) for x in arms['naivechain']['clean']['ci']],
    'naive_clean_pct': pct(arms['naive']['clean']['mean']),
    'fragments_v3_clean_pct': pct(arms['Bv3']['clean']['mean']),
    'fragments_v2_clean_pct': pct(arms['Bv2']['clean']['mean']),
    'what_clean_means': 'ElevenLabs Scribe hears the intended sentence word for word and no seam is flagged at any join',
    'strongest_fair_baseline': 'naive_chain: cuts at Scribe word timestamps on a natural eleven_v3 take, same room bed and tape chain',
  },
  'lock': lock_counts(locks),
  'game': {
    'characters': len(voices), 'tape1_strips': len(t1['units']),    'scenes': len(scenes), 'endings': 5, 'budget_six_seconds': 60, 'budget_eleven_thirty_seconds': 15,
  },
}
json.dump(n, open('numbers.json', 'w'), indent=1)
json.dump(n, open('src/numbers.json', 'w'), indent=1)
print(json.dumps(n, indent=1))
