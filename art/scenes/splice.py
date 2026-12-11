"""SPLICE film: the splicing block, macro. Frames are the film's global frames (24 fps):
S3 193-288 tape slides in, the red 'not' over the slots   S4 289-360 two razor cuts, the piece lifts out
S5 361-432 the ends meet, splicing tape pressed           S10 805-888 the cut 'not' alone on the bench (top-down)
"""
import sys, random; sys.path.insert(0, "art/scenes")
from sw import *
a = k3d.args()
s = k3d.studio(frames=(1, 888), look="medium", bloom=0.06, motion_blur=True)
random.seed(7)

def ramp(f, f0, f1, v0, v1, e="inout"):
    t = min(1.0, max(0.0, (f - f0) / float(f1 - f0)))
    if e == "inout": t = t * t * (3 - 2 * t)
    elif e == "out": t = 1 - (1 - t) ** 3
    elif e == "in": t = t ** 3
    return v0 + (v1 - v0) * t

def key_vis(o, fn, frames):
    st = [o]
    while st:
        x = st.pop(); st += list(x.children)
        if x.get("hole"): continue
        prev = None
        for f in frames:
            v = not fn(f)
            if v != prev:
                x.hide_render = v; x.keyframe_insert("hide_render", frame=f); prev = v

from bpy_extras import anim_utils
def fcs(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, "fcurves"): return list(act.fcurves)
    cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
    return list(cb.fcurves) if cb else []
def const_curves(o):
    for fc in fcs(o):
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"

ALL = list(range(185, 889))
TOPZ = 0.012            # block top
TZ = TOPZ - 0.00022     # tape bottom in the channel (sits nearly flush)
TW = 0.00635            # quarter-inch tape
XA, XB = 0.025, -0.025  # the two 45 degree slots

# ---------------------------------------------------------------- bench, block
bench = plane("bench", (1.2, 0.8), (0, 0.1, 0), (0, 0, 0), tex_mat("bench", "wood_table_worn", 3.0, 1.0, tint=(0.5, 0.38, 0.28)))
alu = pbr("blockalu", srgb(176, 178, 182), metallic=1.0, rough=0.3, rough_var=0.05, bump=0.02, bevel=0.0004)
blk = box_uv("block", (-0.075, -0.0125, 0), (0.075, 0.0125, TOPZ), alu, bevel=0.0007)
def cutter(name, lo, hi, rz=0.0, at=(0, 0, 0)):
    o = pbox(name, lo, hi, None); o.location = at; o.rotation_euler = (0, 0, rz)
    m = blk.modifiers.new(name, "BOOLEAN"); m.object = o; m.operation = "DIFFERENCE"
    o.hide_render = True; o.hide_viewport = True; o["hole"] = True
    return o
cutter("groove", (-0.2, -TW / 2 - 0.00015, TOPZ - 0.00025), (0.2, TW / 2 + 0.00015, TOPZ + 0.01))
for xc in (XA, XB):
    cutter("slot45", (-0.03, -0.00025, TOPZ - 0.006), (0.03, 0.00025, TOPZ + 0.01), math.radians(45), (xc, 0, 0))
cutter("slot90", (-0.00025, -0.03, TOPZ - 0.006), (0.00025, 0.03, TOPZ + 0.01), 0.0, (0.058, 0, 0))
# screws and a stamped maker line on the block face
for xs in (-0.065, 0.065):
    cyl("screw", 0.0022, 0.0006, (xs, 0.0085, TOPZ + 0.0001), pbr("screw", srgb(120, 118, 112), metallic=1.0, rough=0.4), verts=24)

# ---------------------------------------------------------------- tape pieces (45 degree cut ends: x = xc + y)
tape_m = bpy.data.materials.new("tape"); nt = k3d_base._tree(tape_m); p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
p.inputs["Base Color"].default_value = (*srgb(92, 52, 28)[:3], 1); p.inputs["Roughness"].default_value = 0.42; p.inputs["Coat Weight"].default_value = 0.25
p.inputs["Anisotropic"].default_value = 0.5
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (60.0, 6000.0, 1.0)
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 6
nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs[0])
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
TH = 0.00008
def strip(name, x0, x1, cut0=True, cut1=True, parent=None):
    """A flat tape strip from x0 to x1 (centreline); a cut end is at 45 degrees (x = xc + y)."""
    h = TW / 2
    e0 = [(x0 - h if cut0 else x0, -h), (x0 + h if cut0 else x0, h)]
    e1 = [(x1 - h if cut1 else x1, -h), (x1 + h if cut1 else x1, h)]
    V = []
    for z in (0.0, TH):
        V += [(e0[0][0], -h, z), (e1[0][0], -h, z), (e1[1][0], h, z), (e0[1][0], h, z)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(tape_m)
    if parent: o.parent = parent
    return o

slide = bpy.data.objects.new("slide", None); s.collection.objects.link(slide)   # moves the whole tape in S3
for f in range(185, 300):
    slide.location = (ramp(f, 193, 268, 0.045, 0.0, "out"), 0, TZ); slide.keyframe_insert("location", frame=f)
whole = strip("tape_whole", -0.5, 0.5, True, True, slide)
LMp = strip("tape_LM", -0.5, XA, False, True, slide)
Rp = strip("tape_R", XA, 0.5, True, False, slide)
Lp = strip("tape_L", -0.5, XB, False, True, slide)
Mrig = bpy.data.objects.new("Mrig", None); s.collection.objects.link(Mrig)   # the cut piece's own transform
Mp = strip("tape_M", XB, XA, True, True, Mrig)
Mp.location = (0, 0, 0)
# the cut piece: on the tape until frame 335, then lifted out of frame; at S10 it lies on the bench
for f in range(185, 889):
    if f < 335:
        loc, rot = (0, 0, TZ), (0, 0, 0)
    elif f < 361:
        t = ramp(f, 335, 358, 0, 1, "in")
        loc, rot = (0.004 * t, -0.03 * t, TZ + 0.11 * t), (math.radians(-35) * t, math.radians(10) * t, math.radians(8) * t)
    elif f < 800:
        loc, rot = (0, -0.03, 0.3), (0, 0, 0)
    else:
        loc, rot = (0.035, -0.085, 0.00002), (0, 0, math.radians(-28))
    Mrig.location = loc; Mrig.rotation_euler = rot
    Mrig.keyframe_insert("location", frame=f); Mrig.keyframe_insert("rotation_euler", frame=f)
const_curves(Mrig)
# R slides left to meet L in S5 (keys on R itself, inside the slide frame)
for f in range(185, 889):
    Rp.location = (ramp(f, 364, 388, 0.0, XB - XA, "inout") if f >= 361 else 0.0, 0, 0); Rp.keyframe_insert("location", frame=f)
key_vis(whole, lambda f: f < 300, ALL)
key_vis(LMp, lambda f: 300 <= f < 322, ALL)
key_vis(Rp, lambda f: f >= 300, ALL)
key_vis(Lp, lambda f: f >= 322, ALL)
key_vis(Mp, lambda f: f >= 322, ALL)   # coplanar with whole/LM before the second cut: never both

# ---------------------------------------------------------------- chinagraph marks: 'not' and two slashes, red wax
wax = principled("chinagraph", srgb(196, 34, 26), rough=0.75, coat=0.05)
def mark(txt, size, x, parent, rz=0.0):
    o = label(txt, size, (x, 0.0, TH + 0.00002), (0, 0, rz), wax, font="PermanentMarker-Regular.ttf")
    o.parent = parent; return o
m1 = [mark("not", 0.0042, 0.0, slide), mark("/", 0.0055, XB + 0.004, slide), mark("/", 0.0055, XA - 0.004, slide)]
m2 = [mark("not", 0.0042, 0.0, Mrig), mark("/", 0.0055, XB + 0.004, Mrig), mark("/", 0.0055, XA - 0.004, Mrig)]
for o in m1: key_vis(o, lambda f: f < 322, ALL)
for o in m2: key_vis(o, lambda f: f >= 322, ALL)
# faint pencil ticks on the long tape (earlier marks), for scale
for xx in (-0.06, 0.07, 0.11):
    mark("|", 0.003, xx, slide)

# ---------------------------------------------------------------- the razor (single edge, held off frame above)
steel = pbr("razsteel", srgb(196, 198, 202), metallic=1.0, rough=0.16, bump=0.05)
spine = pbr("razspine", srgb(110, 100, 84), metallic=1.0, rough=0.35)
raz = bpy.data.objects.new("razor", None); s.collection.objects.link(raz)
pbox("raz_blade", (-0.019, -0.0001, 0.0), (0.019, 0.0001, 0.019), steel).parent = raz
pbox("raz_spine", (-0.0195, -0.0007, 0.0155), (0.0195, 0.0007, 0.0205), spine, bevel=0.0002).parent = raz
pbox("raz_edge", (-0.019, -0.00004, -0.0006), (0.019, 0.00004, 0.0), steel).parent = raz
def razor_at(f):
    up = 0.055
    if f < 292: return (XA, 0, TOPZ + up)
    if f < 298: return (XA, 0, ramp(f, 292, 298, TOPZ + up, TOPZ - 0.0012, "in"))
    if f < 305: return (XA, 0, TOPZ - 0.0012)
    if f < 312: return (XA, 0, ramp(f, 305, 312, TOPZ - 0.0012, TOPZ + 0.012, "out"))
    if f < 316: return (ramp(f, 312, 316, XA, XB), 0, TOPZ + 0.012)
    if f < 320: return (XB, 0, ramp(f, 316, 320, TOPZ + 0.012, TOPZ - 0.0012, "in"))
    if f < 327: return (XB, 0, TOPZ - 0.0012)
    if f < 336: return (XB, 0, ramp(f, 327, 336, TOPZ - 0.0012, TOPZ + up, "out"))
    if f < 800: return (XB, 0, 0.5)
    return (0.072, -0.058, 0.0016)
for f in range(185, 889):
    x_, y_, z_ = razor_at(f)
    raz.location = (x_, y_, z_); raz.keyframe_insert("location", frame=f)
    raz.rotation_euler = (0, 0, math.radians(45)) if f < 800 else (math.radians(90), 0, math.radians(20))
    raz.keyframe_insert("rotation_euler", frame=f)
key_vis(raz, lambda f: (289 <= f < 340) or f >= 800, ALL)

# ---------------------------------------------------------------- splicing tape (S5): drops on the joint, pressed
spl = principled("splicetape", srgb(250, 248, 240), rough=0.08, transmission=1.0, alpha=0.45)
spl.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.2
st_ = pbox("splice_strip", (-0.011, -0.0027, 0), (0.011, 0.0027, 0.00005), spl)
for f in range(185, 889):
    z_ = TZ + TH + 0.00001
    if f < 392: z_ = TZ + 0.03
    elif f < 402: z_ = ramp(f, 392, 402, TZ + 0.03, TZ + TH + 0.00001, "out")
    st_.location = (XB, 0, z_); st_.keyframe_insert("location", frame=f)
key_vis(st_, lambda f: 390 <= f, ALL)

# ---------------------------------------------------------------- set dressing (out of focus behind)
pen = cyl("pencil", 0.0045, 0.17, (-0.09, 0.16, 0.0045), principled("pencil", srgb(170, 30, 24), rough=0.4, coat=0.3), rot=(0, math.pi / 2, math.radians(12)), verts=6)
reelb = reel("bg_reel", (0.16, 0.13, 0.006), r=0.089, pack=0.7, rot=(0, 0, 0))
import_gltf("cigarette_pack", (-0.18, 0.12, 0.0), width=0.088, rot_z=math.radians(30))
import_gltf("wooden_bowl_01", (0.13, -0.12, 0.0), width=0.14)
for i in range(6):
    L_ = random.uniform(0.02, 0.06); o = pbox("off%d" % i, (-L_ / 2, -TW / 2, 0), (L_ / 2, TW / 2, TH), tape_m)
    o.location = (random.uniform(-0.16, -0.07), random.uniform(-0.1, -0.04), 0.00002 + 0.0001 * i); o.rotation_euler = (0, 0, random.uniform(0, math.pi))

# ---------------------------------------------------------------- light: one tungsten lamp, a cold window fill
key = light("lamp", (-0.22, 0.18, 0.42), (0.0, 0.0, 0.012), 9.0, "SPOT", cone=60, blend=0.7, radius=0.03, color=(1.0, 0.78, 0.55))
fill = light("fill", (0.35, -0.4, 0.3), (0, 0, 0.012), 1.2, "AREA", size=(0.4, 0.4), color=(0.7, 0.82, 1.0)); fill.visible_camera = False
soft = light("softbox", (0.05, -0.25, 0.35), (0, 0, 0.012), 6.0, "AREA", size=(0.5, 0.25), color=(1.0, 0.92, 0.85)); soft.visible_camera = False; soft.visible_diffuse = False
k3d.sky_fill(strength=0.004, color=(0.5, 0.55, 0.7))

# ---------------------------------------------------------------- camera
cam = camera(pos=(0.07, -0.16, 0.10), target=(0.0, 0.0, TOPZ), lens=100, fstop=2.8)
K = [
    {"frame": 185, "pos": (0.075, -0.10, 0.115), "target": (0.008, 0.0, TOPZ), "lens": 100, "fstop": 4.0, "focus": (0.0, 0.0, TOPZ)},
    {"frame": 288, "pos": (0.05, -0.085, 0.10), "target": (0.0, 0.0, TOPZ), "lens": 100, "fstop": 4.0, "focus": (0.0, 0.0, TOPZ)},
]
camera_move(cam, K, easing="inout", drift=0.4, seed=3)
camera_move(cam, [
    {"frame": 289, "pos": (0.125, -0.15, 0.105), "target": (0.002, 0.0, TOPZ + 0.006), "lens": 85, "fstop": 5.6, "focus": (0.0, 0.0, TOPZ)},
    {"frame": 360, "pos": (0.11, -0.155, 0.11), "target": (-0.004, 0.0, TOPZ + 0.006), "lens": 85, "fstop": 5.6, "focus": (0.0, 0.0, TOPZ)},
], easing="linear", drift=0.4, seed=5)
camera_move(cam, [
    {"frame": 361, "pos": (0.02, -0.09, 0.08), "target": (XB, 0.0, TOPZ), "lens": 90, "fstop": 5.6, "focus": (XB, 0.0, TOPZ)},
    {"frame": 432, "pos": (XB + 0.01, -0.05, 0.16), "target": (XB, 0.0, TOPZ), "lens": 90, "fstop": 5.6, "focus": (XB, 0.0, TOPZ)},
], easing="inout", drift=0.3, seed=7)
camera_move(cam, [
    {"frame": 805, "pos": (0.045, -0.08, 0.135), "target": (0.045, -0.072, 0.0), "lens": 50, "fstop": 5.6, "roll": 0.0},
    {"frame": 888, "pos": (0.045, -0.078, 0.115), "target": (0.045, -0.072, 0.0), "lens": 50, "fstop": 5.6, "roll": math.radians(-5)},
], easing="inout", drift=0.2, seed=9)
const_curves(cam); const_curves(cam.data)
bpy.context.scene.render.motion_blur_position = "START"
render(a)
