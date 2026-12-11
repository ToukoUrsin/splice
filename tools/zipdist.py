# Builds dist/download/splice-1962-web.zip (offline copy) from dist/.
import os, zipfile
root = os.path.join(os.path.dirname(__file__), '..', 'dist')
os.makedirs(os.path.join(root, 'download'), exist_ok=True)
out = os.path.join(root, 'download', 'splice-1962-web.zip')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for d, _, fs in os.walk(root):
        if os.path.relpath(d, root).startswith('download'):
            continue
        for f in fs:
            p = os.path.join(d, f)
            z.write(p, os.path.join('splice-1962', os.path.relpath(p, root)))
print(out, os.path.getsize(out))
