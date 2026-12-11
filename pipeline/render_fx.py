import json, os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from el import sfx, post_json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f'{ROOT}/content/audio/fx'; os.makedirs(OUT, exist_ok=True); MO = f'{ROOT}/content/audio/music'; os.makedirs(MO, exist_ok=True)
B = 'build/fx'; os.makedirs(B, exist_ok=True)
FX = {
 'reel_start': ("Vintage 1960s reel-to-reel tape recorder: heavy mechanical switch clunk, motor spins up, tape starts rolling", 2.0, False),
 'reel_stop': ("Reel-to-reel tape recorder stop key clunk, reels slow down to a halt", 1.5, False),
 'reel_loop': ("Steady soft whir and hiss of a 1960s reel-to-reel tape machine running, close up", 5.0, True),
 'razor': ("Single razor blade slicing through quarter-inch magnetic audio tape on a metal splicing block, crisp short cut", 0.8, False),
 'splice': ("Pressing a small piece of adhesive splicing tape onto magnetic tape with a fingernail, tiny sticky rub", 0.8, False),
 'sliver': ("A tiny strip of tape falling into an empty metal waste bin, a single light tick", 0.6, False),
 'rewind': ("Reel-to-reel tape fast rewind, high-pitched chirping spooling tape, brief", 1.5, False),
 'newsroom': ("1960s small radio station newsroom at dusk: distant teletype machine clattering, wall clock ticking, radiator hiss, muffled typewriter far away", 12.0, True),
 'kitchen': ("Quiet 1960s kitchen at night in winter: refrigerator hum, soft wind against the window glass, radiator ticking", 12.0, True),
 'radio_on': ("Old vacuum tube radio switched on: a click, a low hum warming up, a brief burst of static", 2.0, False),
 'radio_off': ("Old tube radio switched off: one sharp click and the hum dies", 1.0, False),
 'phone': ("1960s rotary telephone bell ringing twice in a small kitchen", 3.0, False),
 'knock': ("Two firm knocks on a wooden office door", 1.0, False),
 'door_open': ("Heavy station door opening onto a snowstorm at night, wind gust rushes in", 3.0, False),
 'door_close': ("Heavy wooden door shut firmly, wind cut off", 1.5, False),
 'wind': ("Snowstorm wind howling at night outside a small brick building", 12.0, True),
 'booth': ("Quiet soundproof radio recording booth at night, faint ventilation hum", 8.0, True),
 'onair': ("Heavy studio ON AIR switch clunk followed by a relay click", 1.0, False),
 'carrier': ("AM radio carrier hum and faint static between stations", 6.0, True),
 'coat': ("A man grabbing a heavy wool coat, quick footsteps, kitchen back door opening to wind", 3.0, False),
 'spoon': ("Spoon stirring coffee in a ceramic cup, cup set down on a wooden table", 2.0, False),
 'clock': ("Loud mechanical wall clock ticking in a quiet room", 4.0, True),
 'chair': ("Wooden chair scraping back on a linoleum floor", 1.0, False),
}
MUSIC = {
 'theme': ("1962 cool jazz small combo, slow walking upright bass, brushed snare, soft vibraphone melody, muted trumpet, 72 bpm, D minor, melancholy late-night radio newsroom, intimate and restrained, instrumental", 96),
 'ident': ("Short 1960s small-town AM radio station identification sting: bright muted brass chord and vibraphone glissando, instrumental", 5),
 'booth': ("Very sparse late-night jazz: solo vibraphone over a low upright bass pedal tone, tense and quiet, 60 bpm, D minor, instrumental", 70),
 'end': ("Slow sorrowful solo piano with upright bass, 1962 jazz ballad, D minor, sparse and tender, instrumental", 75),
}
only = sys.argv[1:]
for k, (t, d, loop) in FX.items():
    if only and k not in only: continue
    o = f'{OUT}/{k}.mp3'
    if os.path.exists(o) and not only: continue
    f = f'{B}/{k}.mp3'; sfx(t, f, d, 0.45, loop)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f, '-ac', '1', '-b:a', '96k', o], check=True); print('fx', k, flush=True)
for k, (p, s) in MUSIC.items():
    if only and k not in only: continue
    o = f'{MO}/{k}.mp3'
    if os.path.exists(o) and not only: continue
    post_json('/v1/music', {'prompt': p, 'music_length_ms': s * 1000, 'force_instrumental': True}, o)
    print('music', k, flush=True)
