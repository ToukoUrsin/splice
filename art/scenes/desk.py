"""Plates for the editing deck: 1 the bench seen from above (UI sits on it), 2 a tape swatch, 3 a reel sprite (alpha)."""
import sys, random; sys.path.insert(0, "art/scenes")
from sw import *
a = k3d.args()
s = k3d.studio(frames=(1, 3), look="medium", bloom=0.05, motion_blur=False)
s.render.film_transparent = True
NF = 3
def vis(objs, on):
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
        st = [o]
        while st:
            x = st.pop(); st += list(x.children)
            if x.get("hole"): continue
            for f in range(1, NF + 1):
                x.hide_render = f not in on; x.keyframe_insert("hide_render", frame=f)
def keyl(L, vals):
    for f, v in enumerate(vals, 1):
        L.data.energy = v; L.data.keyframe_insert("energy", frame=f)
random.seed(4)
grp1 = []
def g1(o): grp1.append(o); return o
# ---------------------------------------------------------------- frame 1: the bench from above (frame 2.0 x 1.125 m)
g1(plane("bench", (2.6, 1.7), (0, 0, 0), (0, 0, 0), tex_mat("bench", "wood_table_worn", 1.1, 1.0, tint=(0.5, 0.38, 0.28))))
alu = principled("alu", srgb(120, 122, 126), metallic=0.85, rough=0.55)
tape_m = principled("tape", srgb(104, 60, 32), rough=0.42, coat=0.25)
# splicing block, top left, with a strip of tape in it running off the edge
blk = g1(box_uv("block", (-0.62, 0.24, 0), (-0.32, 0.304, 0.023), alu, bevel=0.001))
for x_ in (-0.80, -0.70):
    sl_ = g1(pbox("slot", (-0.0007, -0.035, 0.0), (0.0007, 0.035, 0.0236), principled("slot", (0.01, 0.01, 0.01), rough=0.6)))
    sl_.location = (x_ + 0.3, 0.272, 0); sl_.rotation_euler = (0, 0, math.radians(45 if x_ > -0.75 else 0))
g1(pbox("blocktape", (-0.75, 0.2656, 0.0232), (-0.25, 0.2784, 0.0234), tape_m))
g1(pbox("tapetail", (-0.25, 0.2656, 0.0005), (-0.10, 0.2784, 0.0007), tape_m))
# razor blade (single edge) and the red chinagraph pencil, top right
steel = pbr("steel", srgb(170, 172, 176), metallic=1.0, rough=0.25, bump=0.1)
rz = g1(pbox("razor", (-0.019, -0.0095, 0.0), (0.019, 0.0095, 0.0006), steel, bevel=0.0002)); rz.location = (0.47, 0.27, 0.0); rz.rotation_euler = (0, 0, math.radians(-25))
rb = g1(pbox("razorback", (-0.019, 0.006, 0.0), (0.019, 0.0095, 0.0018), pbr("razback", srgb(120, 110, 90), metallic=1.0, rough=0.4))); rb.location = rz.location; rb.rotation_euler = rz.rotation_euler
pen = g1(cyl("pencil", 0.0045, 0.17, (0.52, 0.20, 0.0045), principled("pencil", srgb(170, 30, 24), rough=0.4, coat=0.3), rot=(0, math.pi / 2, math.radians(20)), verts=6))
g1(cyl("pencil_lead", 0.0025, 0.012, (0.52 + 0.09 * math.cos(math.radians(20)), 0.20 + 0.09 * math.sin(math.radians(20)), 0.0045), principled("lead", srgb(160, 30, 24), rough=0.7), rot=(0, math.pi / 2, math.radians(20)), verts=12))
# ashtray and a cigarette, bottom right
ash = g1(import_gltf("wooden_bowl_01", (0.53, -0.26, 0), width=0.14))
cig = g1(cyl("cig", 0.0042, 0.08, (0.49, -0.24, 0.02), principled("cigpaper", srgb(236, 232, 222), rough=0.7), rot=(0, math.pi / 2, math.radians(160)), verts=16))
# offcuts of tape: small curled strips, bottom left
for i in range(7):
    L_ = random.uniform(0.03, 0.09); o = g1(pbox("off%d" % i, (-L_ / 2, -0.0032, 0), (L_ / 2, 0.0032, 0.0002), tape_m))
    o.location = (random.uniform(-0.6, -0.42), random.uniform(-0.32, -0.2), 0.0004 * i); o.rotation_euler = (0, 0, random.uniform(0, math.pi))
# a coffee ring
ring = g1(pbox("ringstain", (-0.001, -0.001, 0), (0.001, 0.001, 0.0001), None))
ring.hide_render = True
vis(grp1, [1])
# ---------------------------------------------------------------- frame 2: tape swatch, close up (0.2 m frame)
sw_ = bpy.data.materials.new("tapesw"); nt = k3d_base._tree(sw_); p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
p.inputs["Base Color"].default_value = (*srgb(104, 60, 32)[:3], 1); p.inputs["Roughness"].default_value = 0.38; p.inputs["Coat Weight"].default_value = 0.3
p.inputs["Anisotropic"].default_value = 0.6
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.0, 400.0, 1.0)
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8
nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs[0])
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
sw2 = solid_box("swatch", (-0.11, -0.07, 0), (0.11, 0.07, 0.0005), sw_)
sw2.location = (5, 0, 0)
vis(sw2, [2])
# ---------------------------------------------------------------- frame 3: reel sprite
rl = reel("sprite_reel", (10, 0, 0.01), r=0.089, pack=0.78, tape_m=tape_m, alu=principled("reelalu", srgb(175, 177, 180), metallic=1.0, rough=0.3))
vis(rl, [3])
# ---------------------------------------------------------------- light: the bench lamp from the top left, falling off
key = light("lamp", (-0.5, 0.45, 1.5), (-0.05, 0.0, 0), 0.0, "SPOT", cone=95, blend=0.8, radius=0.08, color=(1.0, 0.8, 0.58))
keyl(key, [40, 0, 0])
k2 = light("swkey", (5 - 0.15, 0.1, 0.25), (5, 0, 0), 0.0, "AREA", size=(0.05, 0.4), color=(1.0, 0.85, 0.7)); keyl(k2, [0, 1.5, 0])
k3 = light("reelkey", (10 - 0.2, 0.25, 0.4), (10, 0, 0), 0.0, "AREA", size=(0.3, 0.3), color=(1.0, 0.9, 0.8)); keyl(k3, [0, 0, 3.0])
k4 = light("reelfill", (10 + 0.3, -0.2, 0.3), (10, 0, 0), 0.0, "AREA", size=(0.5, 0.5), color=(0.8, 0.88, 1.0)); keyl(k4, [0, 0, 0.8])
cam = camera(pos=(0, 0, 2.0), target=(0, 0, 0), lens=50)
cam.data.type = "ORTHO"; cam.data.ortho_scale = 2.0
for f, (x, sc) in enumerate(((0.0, 1.3), (5.0, 0.2), (10.0, 0.36)), 1):
    cam.location = (x, 0, 2.0); cam.keyframe_insert("location", frame=f)
    cam.data.ortho_scale = sc; cam.data.keyframe_insert("ortho_scale", frame=f)
for ad in (cam.animation_data, cam.data.animation_data):
    act = ad.action if ad else None
    for fc in (getattr(act, "fcurves", None) or []):
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
render(a)
