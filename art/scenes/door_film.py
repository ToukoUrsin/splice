"""SPLICE film: the back door (global film frames 709-804, 24 fps). S9: the door swings in, snow, Frank on the step (legs and long shadow)."""
import sys, random, math; sys.path.insert(0, "art/scenes")
SRC = open("art/scenes/door_p.py").read()
SRC = SRC[:SRC.find("# frame 1: the pane glows")]
exec(compile(SRC, "door_p.py", "exec"))
import bpy
sc = bpy.context.scene
sc.frame_set(2)
for coll in (bpy.data.objects, bpy.data.lights, bpy.data.materials, bpy.data.cameras):
    for idb in coll:
        if idb.animation_data: idb.animation_data_clear()
        nt = getattr(idb, "node_tree", None)
        if nt is not None and nt.animation_data: nt.animation_data_clear()
k3d.sky_fill(strength=0.02, color=(0.35, 0.42, 0.6))
sc.frame_start, sc.frame_end = 709, 804
sc.render.use_motion_blur = True; sc.render.motion_blur_position = "START"
# the door swings in from closed
def ease(t): return t * t * (3 - 2 * t)
for f in range(709, 741, 2):
    t = ease(min(1.0, max(0.0, (f - 711) / 26.0)))
    door.rotation_euler = (0, 0, math.radians(-86) * t); door.keyframe_insert("rotation_euler", frame=f)
door.rotation_euler = (0, 0, math.radians(-86)); door.keyframe_insert("rotation_euler", frame=804)
# snow falls and drifts in through the open door
rnd = random.Random(9)
for o in bpy.data.objects:
    if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("flake"):
        x, y, z = o.location; sp = rnd.uniform(0.35, 0.6); dx = rnd.uniform(-0.05, 0.12)
        o.keyframe_insert("location", frame=709)
        o.location = (x + dx * 4, y - rnd.uniform(0.0, 0.25), z - sp * 4); o.keyframe_insert("location", frame=804)
        ad = o.animation_data; act = ad.action
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot) if not hasattr(act, "fcurves") else act
        for fc in cb.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
# Frank on the step: shifts his weight, lifts his head as the door opens
P0 = {"uarm.L": (0.1, -0.08, -1), "uarm.R": (-0.12, -0.05, -1), "farm.L": (0.0, -0.3, -1), "farm.R": (-0.02, -0.2, -1), "hand.L": (0, -0.2, -1), "hand.R": (0, -0.1, -1), "neck": (0, -0.3, 1), "head": (0, -0.45, 0.9)}
P1 = dict(P0); P1.update({"neck": (0, -0.15, 1), "head": (0, -0.12, 1), "farm.R": (-0.05, -0.45, -0.9), "hand.R": (0, -0.5, -0.85)})
pp.pose(fk, P0, frame=709); pp.pose(fk, P0, frame=724); pp.pose(fk, P1, frame=748); pp.pose(fk, P1, frame=804)
fk.location = (0.08, DY + 0.42, -0.02); fk.keyframe_insert("location", frame=709)
fk.location = (0.08, DY + 0.36, -0.02); fk.keyframe_insert("location", frame=760)
cam = camera(pos=(0.1, 0.55, 1.5), target=(0.0, DY, 0.35), lens=28, fstop=4.0, focus=(0.0, DY + 0.3, 0.6))
k3d.camera_move(cam, [{"frame": 709, "pos": (0.14, 0.35, 1.52), "target": (0.0, DY, 0.4), "lens": 28, "fstop": 4.0, "focus": (0.0, DY + 0.3, 0.6)},
                      {"frame": 804, "pos": (0.1, 0.85, 1.44), "target": (0.0, DY, 0.36), "lens": 29, "fstop": 4.0, "focus": (0.0, DY + 0.3, 0.6)}], easing="inout", drift=0.4, seed=41)
render(a)
