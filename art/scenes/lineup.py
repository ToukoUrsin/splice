import sys; sys.path.insert(0, "art/scenes")
from sw import *
a = k3d.args()
s = k3d.studio(frames=(1, 1), look="base", bloom=0)
names = sorted(p.name for p in AS.iterdir() if list(p.glob("*.gltf")) and (p / "textures").exists() and not any(t in p.name for t in ("wood_", "wall", "plaster", "brick", "linoleum", "floor", "paneled", "lacquered", "kitchen_wood", "wallpaper")))
floor = plane("floor", (12, 12), (2.5, 2.5, 0), (0, 0, 0), principled("grey", (0.4, 0.4, 0.4), rough=0.8))
ink = principled("ink", (0.02, 0.02, 0.02))
n = len(names); cols = 6
for i, nm in enumerate(names):
    x, y = (i % cols) * 1.0, (i // cols) * -1.0
    try: import_gltf(nm, (x, y, 0), width=0.7)
    except Exception as e: log("fail", nm, e)
    label(nm[:22], 0.07, (x, y - 0.42, 0.001), (0, 0, 0), ink)
sun((-0.3, 0.4, -0.85), strength=3.0, angle=8)
k3d.sky_fill(strength=0.4, color=(0.9, 0.9, 0.95))
rows = (n + cols - 1) // cols
cx, cy = (cols - 1) / 2, -(rows - 1) / 2
camera(pos=(cx, cy - 3.2, 5.4), target=(cx, cy - 0.15, 0), lens=30, fstop=32)
render(a)
