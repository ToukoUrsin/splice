"""SPLICE film: the Mulvaney kitchen (global film frames, 24 fps).
S2 85-192 the afternoon tape: Frank at the recorder      S7 529-612 the six o'clock news lands: Eddie turns, Frank lifts his head
S8 613-708 over Dorothy's shoulder: the radio, her hand leaves the dial"""
import sys, random, math; sys.path.insert(0, "art/scenes")
SRC = open("art/scenes/kitchen_p.py").read()
SRC = SRC.replace('s = k3d.studio(frames=(1, 6), look="medium", bloom=0.12, motion_blur=False)', 's = k3d.studio(frames=(85, 708), look="medium", bloom=0.12, motion_blur=True)')
SRC = SRC.replace("cam = camera(pos=(0.75, -2.45, 1.30)", "_cam0 = (0.75, -2.45, 1.30) and None and camera(pos=(0.75, -2.45, 1.30)").replace("render(a)", "")
exec(compile(SRC, "kitchen_p.py", "exec"))
rnd2 = random.Random(11)

from bpy_extras import anim_utils
def fcs(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, "fcurves"): return list(act.fcurves)
    cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
    return list(cb.fcurves) if cb else []

# ---- plate keys (frames 1..6) become film keys: plate 1 for S2, plate 3 for S7-S8
def remap(idb):
    for fc in fcs(idb):
        if fc.data_path.startswith("pose.bones"): continue
        v1, v3 = fc.evaluate(1), fc.evaluate(3)
        while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0])
        for f, v in ((1, v1), (529, v3)):
            k = fc.keyframe_points.insert(f, v); k.interpolation = "CONSTANT"
for o in bpy.data.objects: remap(o)
for L in bpy.data.lights: remap(L)
for m in bpy.data.materials:
    if m.node_tree: remap(m.node_tree)

def const_curves(o):
    for fc in fcs(o):
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"

# ---- snow falls past the window the whole film
fl = principled("flake2", (1, 1, 1), emission=((0.75, 0.8, 0.9), 0.6))
for o in snow: o.hide_render = True
for i in range(520):
    x = rnd2.uniform(wx0 - 1.0, wx1 + 1.0); y = rnd2.uniform(D2 + 0.25, D2 + 2.6); z0 = rnd2.uniform(0.6, 2.4 + 0.13 * 26)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rnd2.uniform(0.004, 0.009), location=(x, y, z0)); o = bpy.context.active_object; o.data.materials.append(fl)
    sp = rnd2.uniform(0.10, 0.16); dx = rnd2.uniform(-0.03, 0.05)
    o.location = (x, y, z0); o.keyframe_insert("location", frame=85)
    o.location = (x + dx * 26, y, z0 - sp * 26); o.keyframe_insert("location", frame=708)
    for fc in fcs(o):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

# ---- the recorder's reels turn while it records
for o in bpy.data.objects:
    if o.name.startswith("rec_reel") and o.parent and o.parent.name == "recorder":
        o.rotation_mode = "XYZ"; z0 = o.rotation_euler.z
        o.rotation_euler.z = z0; o.keyframe_insert("rotation_euler", index=2, frame=85)
        o.rotation_euler.z = z0 - 1.3 * (192 - 85) / 24.0; o.keyframe_insert("rotation_euler", index=2, frame=192)
        for fc in fcs(o):
            if fc.data_path == "rotation_euler":
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

# ---- the family moves
def P(arm, f, d): pp.pose(arm, d, frame=f)
# S2: Frank talks to the tape; his head comes up on "Eddie."
P(fr, 85, {"neck": (0, -0.35, 1), "head": (0, -0.8, 0.55)})
P(fr, 112, {"neck": (0, -0.3, 1), "head": (0.04, -0.62, 0.78)})
P(fr, 150, {"neck": (0, -0.25, 1), "head": (0.0, -0.5, 0.88)})
P(fr, 192, {"neck": (0, -0.3, 1), "head": (-0.03, -0.62, 0.78)})
# S7: bowed as the news ends; up on "I said not."
P(fr, 529, {"neck": (0, -0.4, 1), "head": (0, -0.85, 0.45)})
P(fr, 556, {"neck": (0, -0.4, 1), "head": (0, -0.85, 0.45)})
P(fr, 574, {"neck": (0, -0.15, 1), "head": (0, -0.35, 0.95)})
P(fr, 708, {"neck": (0, -0.15, 1), "head": (0.02, -0.38, 0.93)})
# Eddie: listening to the radio over his right shoulder, then "Dad?" to his father
P(ed, 85, {"neck": (0, -0.1, 1), "head": (0, -0.3, 1)})
P(ed, 529, {"neck": (-0.25, -0.05, 1), "head": (-0.75, -0.2, 0.62)})
P(ed, 536, {"neck": (-0.25, -0.05, 1), "head": (-0.75, -0.2, 0.62)})
P(ed, 548, {"neck": (0, -0.15, 1), "head": (0.02, -0.55, 0.85)})
P(ed, 708, {"neck": (0, -0.15, 1), "head": (0.0, -0.5, 0.88)})
# Dorothy: hand on the dial, then to her mouth on "Everyone in Ashford just heard that"
D0 = {"uarm.R": (-0.25, -0.35, -0.9), "farm.R": (-0.35, -0.9, 0.05), "hand.R": (-0.3, -1, -0.3), "neck": (-0.1, -0.25, 1), "head": (-0.3, -0.45, 0.85)}
P(dr, 85, D0); P(dr, 640, D0)
P(dr, 672, {"uarm.R": (-0.1, -0.35, -1), "farm.R": (0.35, -0.45, 0.85), "hand.R": (0.3, -0.35, 1), "neck": (-0.05, -0.2, 1), "head": (-0.15, -0.35, 0.95)})
P(dr, 708, {"uarm.R": (-0.1, -0.33, -1), "farm.R": (0.36, -0.45, 0.84), "hand.R": (0.3, -0.35, 1), "neck": (-0.05, -0.2, 1), "head": (-0.18, -0.36, 0.94)})
for arm_ in (fr, ed, dr):
    for fc in fcs(arm_):
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"

# ---- cameras
cam = camera(pos=(0.2, -1.35, 1.15), target=(-1.15, -0.05, 1.0), lens=45, fstop=2.8, focus=(-1.2, -0.05, 1.1))
camera_move(cam, [{"frame": 85, "pos": (0.06, -0.36, 0.95), "target": (-0.66, 0.06, 0.88), "lens": 40, "fstop": 2.0, "focus": (-0.5, 0.05, 0.9)},
                  {"frame": 192, "pos": (-0.04, -0.28, 0.94), "target": (-0.7, 0.06, 0.88), "lens": 43, "fstop": 2.0, "focus": (-0.5, 0.05, 0.9)}], easing="inout", drift=0.5, seed=21)
camera_move(cam, [{"frame": 529, "pos": (0.78, -2.35, 1.30), "target": (-0.25, 0.35, 0.98), "lens": 32, "fstop": 4.0, "focus": (-0.3, 0.0, 1.0)},
                  {"frame": 612, "pos": (0.58, -1.85, 1.24), "target": (-0.3, 0.3, 1.0), "lens": 36, "fstop": 4.0, "focus": (-0.3, 0.0, 1.0)}], easing="inout", drift=0.5, seed=22)
camera_move(cam, [{"frame": 613, "pos": (0.86, 0.62, 1.1), "target": (1.09, 1.16, 1.02), "lens": 50, "fstop": 2.4, "focus": (1.1, 1.08, 1.02)},
                  {"frame": 708, "pos": (0.93, 0.79, 1.07), "target": (1.1, 1.16, 1.02), "lens": 55, "fstop": 2.4, "focus": (1.12, 1.1, 1.02)}], easing="inout", drift=0.5, seed=23)
# S8 is the radio alone: Dorothy steps out of frame for the close-up; the dial glow breathes with the AM signal
def hide_tree(root, pairs):
    st = [root]
    while st:
        x = st.pop(); st += list(x.children)
        for f, h in pairs:
            x.hide_render = h; x.keyframe_insert("hide_render", frame=f)
        for fc in fcs(x):
            if fc.data_path == "hide_render":
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
hide_tree(dr, [(1, False), (612, False), (613, True)])
bpy.context.scene.frame_set(600); g0 = rl.data.energy
for f in range(613, 709, 3):
    rl.data.energy = g0 * (1.0 + 0.12 * math.sin(f * 0.7) + 0.06 * math.sin(f * 2.3)); rl.data.keyframe_insert("energy", frame=f)
const_curves(cam); const_curves(cam.data)
bpy.context.scene.render.motion_blur_position = "START"
render(a)
