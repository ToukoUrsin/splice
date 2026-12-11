import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from el import post_json
S = json.load(open(os.path.join(os.path.dirname(__file__), '../content/script.json')))
pick = {"frank":"Es0RRvylrGyt7alzZFVV","dorothy":"C1LN4lwi3eAYmeOejjEr","eddie":"7lDxA1G2FpCaAmHXJ7PR","walt":"kWzZZNDWOc5XYZNZjWdS","hollis":"lZxHP9wbrlQfc46mbv8F","anchor":"cUByHN8RsO8cO2eow1SA"}
ids = {}
for v, g in pick.items():
    r = post_json('/v1/text-to-voice', {'voice_name': f'SPLICE - {v} (fictional, 1962)', 'voice_description': S['voices'][v], 'generated_voice_id': g, 'labels': {'project': 'splice'}})
    ids[v] = r['voice_id']; print(v, r['voice_id'], flush=True)
json.dump(ids, open(os.path.join(os.path.dirname(__file__), '../content/voices.json'), 'w'), indent=1)
