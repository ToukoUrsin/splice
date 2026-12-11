"""ElevenLabs helpers. Needs ELEVENLABS_API_KEY (or ELEVENLABS_SPLICE_API_KEY) in the environment.
EL_GATE may name an optional rate-limit wrapper script that runs the curl command."""
import json, os, subprocess, tempfile, time
GATE = os.environ.get('EL_GATE', 'tools/elgate.sh')
_PRE = [GATE] if os.path.exists(GATE) else []
API = 'https://api.elevenlabs.io'
def _curl(args, retries=4):
    key = os.environ.get('ELEVENLABS_SPLICE_API_KEY') or os.environ['ELEVENLABS_API_KEY']
    for k in range(retries):
        r = subprocess.run(_PRE + ['curl', '-sS', '-w', '\n%{http_code}', '-H', 'xi-api-key: ' + key] + args, capture_output=True)
        out = r.stdout
        code = out.rsplit(b'\n', 1)[-1].decode() if out else '000'
        if code in ('429', '500', '502', '503', '000') and k < retries - 1:
            time.sleep(4 * (k + 1)); continue
        return code, out.rsplit(b'\n', 1)[0]
    return code, out
def post_json(path, body, out_file=None, query=''):
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        json.dump(body, f); bf = f.name
    args = ['-X', 'POST', API + path + query, '-H', 'Content-Type: application/json', '--data-binary', '@' + bf]
    if out_file:
        code, _ = _curl(args + ['-o', out_file])
        if code != '200':
            err = open(out_file, 'rb').read()[:500]; os.remove(out_file)
            raise RuntimeError(f'{path} {code} {err}')
        return out_file
    code, body = _curl(args)
    if code != '200': raise RuntimeError(f'{path} {code} {body[:500]}')
    return json.loads(body)
def post_form(path, fields, files):
    args = ['-X', 'POST', API + path]
    for k, v in fields.items(): args += ['--form-string', f'{k}={v}']
    for k, v in files.items(): args += ['-F', f'{k}=@{v}']
    code, body = _curl(args)
    if code != '200': raise RuntimeError(f'{path} {code} {body[:500]}')
    return json.loads(body)
MODEL = os.environ.get('EL_MODEL', 'eleven_v4')
BUILD = os.environ.get('BUILD_DIR', 'build')
def bdir(kind):  # render cache per model, so takes from different models never mix
    return f'{BUILD}/{kind}' + ('' if MODEL == 'eleven_v3' else '_' + MODEL)
def tts(voice_id, text, out, model=None, seed=None, settings=None, fmt='mp3_44100_192'):
    b = {'text': text, 'model_id': model or MODEL}
    if seed is not None: b['seed'] = seed
    if settings: b['voice_settings'] = settings
    return post_json(f'/v1/text-to-speech/{voice_id}', b, out, f'?output_format={fmt}')
def dialogue(inputs, out, seed=None, fmt='mp3_44100_192'):
    b = {'inputs': inputs, 'model_id': MODEL}
    if seed is not None: b['seed'] = seed
    return post_json('/v1/text-to-dialogue', b, out, f'?output_format={fmt}')
def scribe(path, diarize=False):
    return post_form('/v1/speech-to-text', {'model_id': 'scribe_v1', 'diarize': 'true' if diarize else 'false', 'tag_audio_events': 'true'}, {'file': path})
def align(path, text):
    return post_form('/v1/forced-alignment', {'text': text}, {'file': path})
def sfx(text, out, seconds=None, influence=0.4, loop=False):
    b = {'text': text, 'prompt_influence': influence}
    if seconds: b['duration_seconds'] = seconds
    if loop: b['loop'] = True
    return post_json('/v1/sound-generation', b, out, '?output_format=mp3_44100_192')
