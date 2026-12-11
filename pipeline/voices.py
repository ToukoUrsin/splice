import json, base64, os, sys, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from el import post_json, scribe
OUT = 'build/voices'; os.makedirs(OUT, exist_ok=True)
S = json.load(open(os.path.join(os.path.dirname(__file__), '../content/script.json')))
PREV = {
 'frank': "Nineteen years I been at that plant. Nineteen years. I never asked them for nothing but what they promised. And now my boy's got a cut over his eye, and they want to talk to me about a window.",
 'dorothy': "Frank, sit down. Eat something. You've been up since four. The radio's not going to say anything different if you stand over it. Sit down, I said. Please.",
 'eddie': "He didn't do anything! I was right there, Dad was pulling me up off the ground, and the guard just kept coming. Everybody saw it. Why won't anybody say what everybody saw?",
 'walt': "Mr. Mulvaney, thank you for having me. I'll just set the recorder here on the table, if that's all right. Just talk to me like I'm not here. Whenever you're ready.",
 'hollis': "Sit down, kid. You want coffee? No? Smart. Listen. Forty spots a week. That's what Ashford Wire buys on this station. I'm not telling you what to do. I'm telling you what pays the light bill.",
 'anchor': "Good evening. This is Radio Ashford, and here is the news at six. The strike at Ashford Wire and Cable entered its ninth week today. In Washington, the President spoke to reporters about the situation in Cuba.",
}
which = sys.argv[1:] or list(PREV)
res = {}
for v in which:
    r = post_json('/v1/text-to-voice/design', {'voice_description': S['voices'][v], 'model_id': 'eleven_ttv_v3', 'text': PREV[v], 'seed': 1962, 'guidance_scale': 5})
    res[v] = []
    for i, p in enumerate(r['previews']):
        f = f'{OUT}/{v}_{i}.mp3'
        open(f, 'wb').write(base64.b64decode(p['audio_base_64']))
        res[v].append({'gid': p['generated_voice_id'], 'file': f, 'dur': p.get('duration_secs')})
    print(v, 'ok', flush=True)
json.dump(res, open(f'{OUT}/previews_{"_".join(which)}.json', 'w'), indent=1)
