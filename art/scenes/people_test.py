import sys; sys.path.insert(0, "art/scenes")
from sw import *
import people as pp
a = k3d.args()
s = k3d.studio(frames=(1, 1), look="medium", bloom=0.05, motion_blur=False)
plane("floor", (12, 12), (0, 0, 0), (0, 0, 0), principled("fl", srgb(120, 116, 110), rough=0.8))
plane("bg", (12, 6), (0, 3, 3), (math.pi / 2, 0, 0), principled("bgm", srgb(140, 136, 130), rough=0.9))
# Frank: cardigan, flat cap, standing, arms down
fr, fb, fx = pp.person("frank", "male", 1.76, outfit={"shirt": (pp.lin((92, 84, 66)), 0.9, 0.5, 0.2), "trousers": (pp.lin((48, 46, 44)), 0.8, 0.3, 0.12)}, hat=("cap", pp.lin((70, 64, 58))))
pp.pose(fr, {"uarm.L": (0.12, 0.02, -1), "uarm.R": (-0.12, 0.02, -1), "farm.L": (0.05, -0.15, -1), "farm.R": (-0.05, -0.15, -1), "hand.L": (0.02, -0.1, -1), "hand.R": (-0.02, -0.1, -1)})
fr.location = (-1.0, 0, 0)
# Dorothy: dress, bun, back turned, one hand raised (to a radio knob)
dr, db, dx = pp.person("dorothy", "female", 1.62, outfit={"shirt": (pp.lin((120, 70, 64)), 0.85, 0.5, 0.15), "trousers": (pp.lin((170, 130, 110)), 0.6, 0.2, 0.0), "hair": (pp.lin((38, 26, 18)), 0.6, 0.3, 0.6)}, bun=True, skirt=(pp.lin((120, 70, 64)), 0.42))
pp.pose(dr, {"uarm.L": (0.1, 0.05, -1), "farm.L": (0.0, -0.2, -1), "uarm.R": (-0.25, -0.6, -0.75), "farm.R": (0.1, -1, 0.25), "hand.R": (0.1, -1, 0.1)})
dr.location = (0.2, 0, 0); dr.rotation_euler = (0, 0, math.radians(160))
# Eddie: seated on a box
ed, eb, ex = pp.person("eddie", "male", 1.70, outfit={"shirt": (pp.lin((60, 80, 110)), 0.85, 0.4, 0.15)}, hair=True)
H = ed["H"]
pp.pose(ed, {"thigh.L": (0.08, -1, 0.0), "thigh.R": (-0.08, -1, 0.0), "shin.L": (0, -0.05, -1), "shin.R": (0, -0.05, -1), "foot.L": (0, -1, -0.2), "foot.R": (0, -1, -0.2),
             "spine": (0, -0.1, 1), "uarm.L": (0.1, -0.4, -1), "uarm.R": (-0.1, -0.4, -1), "farm.L": (-0.2, -1, 0.1), "farm.R": (0.2, -1, 0.1)}, root=(0, 0, 0))
solid_box("seat", (-0.25, -0.2, 0), (0.25, 0.25, 0.45), principled("box", srgb(90, 60, 40), rough=0.6))
ed.location = (1.3, 0.05, 0.45 - 0.5 * H + 0.03)
bpy.data.objects["seat"].location = (1.3, 0.05, 0)
light("key", (-2, -3, 3.5), (0, 0, 1), 900, "AREA", size=(1.5, 1.5), color=(1, 0.9, 0.8))
light("rim", (2, 2.5, 3), (0, 0, 1.2), 400, "AREA", size=(1, 1), color=(0.7, 0.8, 1))
k3d.sky_fill(strength=0.15, color=(0.8, 0.8, 0.85))
cam = camera(pos=(0.1, -5.2, 1.3), target=(0.1, 0, 0.9), lens=40, fstop=8, focus=(0, 0, 1))
render(a)
