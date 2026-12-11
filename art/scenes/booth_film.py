"""SPLICE film: Studio B (global film frames, 24 fps).
S1 1-84 5:12 pm, the afternoon tape plays back, reels and VU      S6 433-528 6:00 pm, ON AIR lights, the spliced line goes out"""
import sys, random, math; sys.path.insert(0, "art/scenes")
SRC = open("art/scenes/booth.py").read()
SRC = SRC.replace('s = k3d.studio(frames=(1, 4), look="medium", bloom=0.15, motion_blur=False)', 's = k3d.studio(frames=(1, 528), look="medium", bloom=0.15, motion_blur=True)')
SRC = SRC.replace("cam = camera(pos=(0.15, -1.25, 1.62)", "_c0 = None and camera(pos=(0.15, -1.25, 1.62)")
SRC = SRC[:SRC.rfind("render(a)")]
exec(compile(SRC, "booth.py", "exec"))
rnd2 = random.Random(5)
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
# plate 1 (5:12) for S1, plate 3 (ON AIR) for S6
def remap(idb):
    for fc in fcs(idb):
        v1, v3 = fc.evaluate(1), fc.evaluate(3)
        while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0])
        for f, v in ((1, v1), (433, v3)):
            k = fc.keyframe_points.insert(f, v); k.interpolation = "CONSTANT"
for o in bpy.data.objects: remap(o)
for L in bpy.data.lights: remap(L)
for m in bpy.data.materials:
    if m.node_tree: remap(m.node_tree)
# the clock at 6:00 in S6
c6 = wall_clock("clock600", (-1.05, BY, 1.62), (math.pi / 2, 0, 0), 6, 0, r=0.2)
def hide_keys(root, pairs):
    st = [root]
    while st:
        x = st.pop(); st += list(x.children)
        if x.get("hole"): continue
        for fc in fcs(x):
            if fc.data_path == "hide_render":
                while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0])
        for f, h in pairs:
            x.hide_render = h; x.keyframe_insert("hide_render", frame=f)
        const_curves(x)
hide_keys(c2, [(1, True), (433, True)]); hide_keys(c3, [(1, True)]); hide_keys(c6, [(1, True), (433, False)])
# ON AIR switches on at 445 with a small tube flicker
def key_on(sock, full, data=None):
    tgt = data or sock
    for f, k in ((1, 0), (433, 0), (444, 0), (445, 1.0), (446, 0.35), (447, 1.0), (449, 0.7), (450, 1.0)):
        sock.default_value = full * k
        sock.keyframe_insert("default_value", frame=f)
gs = glassm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
ls = lettm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for sock_, full_ in ((gs, 12.0), (ls, 6.0)):
    for fc in fcs(sock_.id_data):
        if "Emission Strength" in fc.data_path:
            while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0])
    key_on(sock_, full_)
    const_curves(sock_.id_data)
for fc in fcs(red.data):
    while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0])
for f, k in ((1, 0), (433, 0), (444, 0), (445, 1.0), (446, 0.35), (447, 1.0), (449, 0.7), (450, 1.0)):
    red.data.energy = 6.0 * k; red.data.keyframe_insert("energy", frame=f)
const_curves(red.data)
# reels: playing in S1, stopped at 433, spinning up from 445
def spin(o, segs):
    o.rotation_mode = "XYZ"; z0 = o.rotation_euler.z; z = z0
    for f0, f1, w in segs:
        o.rotation_euler.z = z; o.keyframe_insert("rotation_euler", index=2, frame=f0)
        z -= w * (f1 - f0) / 24.0
        o.rotation_euler.z = z; o.keyframe_insert("rotation_euler", index=2, frame=f1)
    for fc in fcs(o):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
spin(r1, [(1, 84, 2.2), (433, 445, 0.0), (445, 460, 1.4), (460, 528, 2.6)])
spin(r2, [(1, 84, 2.9), (433, 445, 0.0), (445, 460, 1.9), (460, 528, 3.4)])
# VU needle rides the voice
def needle(f0, f1, lo, hi):
    for f in range(f0, f1 + 1, 2):
        v = lo + (hi - lo) * (0.5 + 0.5 * math.sin(f * 0.9) * rnd2.uniform(0.4, 1.0))
        nd.rotation_euler.z = math.radians(-v); nd.keyframe_insert("rotation_euler", index=2, frame=f)
nd.rotation_mode = "XYZ"
needle(1, 84, -5, 25); nd.rotation_euler.z = math.radians(25); nd.keyframe_insert("rotation_euler", index=2, frame=433); nd.keyframe_insert("rotation_euler", index=2, frame=445)
needle(447, 528, -15, 25)
# cameras: S1 slides right low over the deck; S6 pushes in under the sign
cam = camera(pos=(-0.85, -0.2, 1.12), target=(-0.4, 0.75, 1.1), lens=30, fstop=2.8, focus=(-0.35, 0.5, 0.95))
camera_move(cam, [{"frame": 1, "pos": (-0.88, -0.12, 1.22), "target": (-0.42, 0.62, 0.86), "lens": 30, "fstop": 2.8, "focus": (-0.35, 0.5, 0.95)},
                  {"frame": 84, "pos": (-0.62, -0.12, 1.22), "target": (-0.3, 0.62, 0.86), "lens": 30, "fstop": 2.8, "focus": (-0.35, 0.5, 0.95)}], easing="inout", drift=0.4, seed=31)
camera_move(cam, [{"frame": 433, "pos": (-0.22, -0.55, 1.4), "target": (-0.62, 0.9, 1.6), "lens": 40, "fstop": 4.0, "focus": (-0.6, 0.85, 1.62)},
                  {"frame": 466, "pos": (-0.22, -0.5, 1.4), "target": (-0.6, 0.9, 1.58), "lens": 40, "fstop": 4.0, "focus": (-0.6, 0.85, 1.62)},
                  {"frame": 528, "pos": (-0.25, -0.3, 1.36), "target": (-0.36, 0.6, 0.98), "lens": 32, "fstop": 4.0, "focus": (-0.35, 0.5, 0.95)}], easing="inout", drift=0.4, seed=32)
const_curves(cam); const_curves(cam.data)
bpy.context.scene.render.motion_blur_position = "START"
render(a)
