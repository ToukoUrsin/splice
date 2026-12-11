"""Radio Ashford 1340, the back door at 12:10 am. 1 closed (knock), 2 open: snow, the lamp, his shadow."""
import sys, random; sys.path.insert(0, "art/scenes")
from sw import *
a = k3d.args()
s = k3d.studio(frames=(1, 2), look="medium", bloom=0.2, motion_blur=False)
NF = 2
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
random.seed(7)
W2, DY, HT = 0.75, 3.0, 2.6
# ---------------------------------------------------------------- corridor
plaster = tex_mat("plaster", "painted_plaster_wall", 1.5, 1.0, tint=(0.78, 0.8, 0.72))
wain = tex_mat("wain", "dark_paneled_wood", 1.0, 1.0, tint=(0.5, 0.4, 0.3))
for side, x0, x1 in (("l", -W2 - 0.1, -W2), ("r", W2, W2 + 0.1)):
    box_uv("wall_" + side, (x0 + (-0.03 if side == "l" else 0.03), -2, 0), (x1 + (-0.03 if side == "l" else 0.03), DY + 0.15, HT), plaster)
    box_uv("wain_" + side, (x0 + (0.02 if side == "r" else 0), -2, 0), (x1 - (0.02 if side == "l" else 0), DY, 1.0), wain)
box_uv("ceiling", (-W2, -2, HT), (W2, DY, HT + 0.1), plaster)
plane("floor", (2 * W2 + 0.2, 6), (0, 0.5, 0), (0, 0, 0), tex_mat("lino", "old_linoleum_flooring_01", 1.6, 1.0, tint=(0.5, 0.45, 0.38)))
# end wall with the door opening x -0.45..0.45, z 0..2.05
for lo_, hi_ in (((-W2, DY, 0), (-0.47, DY + 0.15, HT)), ((0.47, DY, 0), (W2, DY + 0.15, HT)), ((-0.47, DY, 2.07), (0.47, DY + 0.15, HT))):
    box_uv("endwall", lo_, hi_, plaster)
trim = principled("trim", srgb(70, 52, 36), rough=0.45, coat=0.2)
for lo_, hi_ in (((-0.52, DY - 0.03, 0), (-0.45, DY + 0.02, 2.12)), ((0.45, DY - 0.03, 0), (0.52, DY + 0.02, 2.12)), ((-0.52, DY - 0.03, 2.05), (0.52, DY + 0.02, 2.12))):
    box_uv("doortrim", lo_, hi_, trim, bevel=0.004)
# the door: painted wood, a frosted pane, brass knob; hinge at x=-0.45, opens inward
door = bpy.data.objects.new("door", None); s.collection.objects.link(door); door.location = (-0.45, DY + 0.02, 0)
dpaint = principled("doorpaint", srgb(72, 88, 78), rough=0.5, coat=0.15)
for lo_, hi_ in (((0, -0.045, 0.005), (0.9, 0, 1.15)), ((0, -0.045, 1.85), (0.9, 0, 2.045)), ((0, -0.045, 1.15), (0.15, 0, 1.85)), ((0.75, -0.045, 1.15), (0.9, 0, 1.85))):
    p_ = pbox("door_panel", lo_, hi_, dpaint, bevel=0.004); p_.parent = door
pane = pbox("door_pane", (0.15, -0.025, 1.15), (0.75, -0.02, 1.85), principled("frosted", (0.92, 0.94, 0.95), rough=0.35, transmission=1.0)); pane.parent = door; pane.visible_shadow = False
brass = pbr("brass", srgb(190, 150, 80), metallic=1.0, rough=0.3)
kn = cyl("knob", 0.03, 0.05, (0.8, -0.07, 1.0), brass, rot=(math.pi / 2, 0, 0), verts=32, bevel=0.01); kn.parent = door
sign = label("STATION STAFF ONLY", 0.035, (0.45, -0.047, 1.6), (math.pi / 2, 0, 0), principled("signpaint", srgb(230, 225, 210), rough=0.6))
sign.parent = door
door.rotation_euler = (0, 0, 0); door.keyframe_insert("rotation_euler", frame=1)
door.rotation_euler = (0, 0, math.radians(-86)); door.keyframe_insert("rotation_euler", frame=2)
for fc in door.animation_data.action.fcurves if hasattr(door.animation_data.action, "fcurves") else []:
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
# notice board and a coat hook on the left wall
board = box_uv("board", (-W2, 1.2, 1.3), (-W2 + 0.02, 1.9, 1.75), tex_mat("cork", "wood_table_worn", 2.0, 1.0, tint=(0.75, 0.55, 0.35)))
for i, (yy, zz, txt) in enumerate(((1.3, 1.62, "NEWS 6:00 / 11:30"), (1.55, 1.5, "TAPE IN THE SAFE"), (1.72, 1.65, "SIGN-OFF 1:00 AM"))):
    pp = pbox("memo%d" % i, (-W2 + 0.021, yy - 0.075, zz - 0.1), (-W2 + 0.023, yy + 0.075, zz + 0.1), principled("memo%d" % i, srgb(238, 232, 214), rough=0.85))
    label(txt, 0.014, (-W2 + 0.024, yy, zz + 0.06), (math.pi / 2, 0, -math.pi / 2), principled("memoink", srgb(25, 25, 30), rough=0.6))
import_gltf("fishermans_hat", (W2 - 0.12, 2.0, 1.62), width=0.3, rot_z=math.radians(90))
hook = cyl("hook", 0.008, 0.12, (W2 - 0.06, 2.0, 1.72), brass, rot=(0, math.pi / 2, 0), verts=16)
import_gltf("rubber_boots", (W2 - 0.18, 2.6, 0.0), height=0.38, rot_z=math.radians(80))
# bare bulb on the ceiling
import_gltf("lightbulb_01", (0, 1.2, HT - 0.2), height=0.12)
bulb = light("bulb", (0, 1.2, HT - 0.32), (0, 1.2, 0), 0.0, "POINT", radius=0.03, color=(1.0, 0.72, 0.42))
keyl(bulb, [22, 16])
# ---------------------------------------------------------------- outside: step, snow, brick across the street, the lamp
snow = bpy.data.materials.new("snow"); nt = k3d_base._tree(snow); p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
p.inputs["Base Color"].default_value = (0.36, 0.42, 0.52, 1); p.inputs["Roughness"].default_value = 0.7
p.inputs["Subsurface Weight"].default_value = 0.3; p.inputs["Subsurface Radius"].default_value = (0.3, 0.35, 0.4)
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18.0; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25
nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
plane("snow_ground", (30, 30), (0, DY + 15, -0.16), (0, 0, 0), snow)
box_uv("step", (-0.6, DY + 0.15, -0.16), (0.6, DY + 0.6, -0.02), tex_mat("conc", "white_plaster_rough_01", 1.0, 1.0, tint=(0.6, 0.6, 0.62)))
plane("step_snow", (1.15, 0.42), (0, DY + 0.38, -0.015), (0, 0, 0), snow)
brick = tex_mat("brick", "painted_brick", 2.0, 1.0, tint=(0.55, 0.42, 0.36))
box_uv("across", (-8, DY + 9, -0.2), (8, DY + 9.4, 7), brick)
for i in range(5):
    win = box_uv("acrosswin%d" % i, (-4 + i * 2.0, DY + 8.98, 2.2), (-3.2 + i * 2.0, DY + 9.0, 3.4), principled("aw%d" % i, srgb(20, 20, 24), rough=0.1, emission=((1.0, 0.7, 0.4), 0.6 if i == 3 else 0.0)))
lamp = import_gltf("street_lamp_01", (0.35, DY + 6.0, -0.16), height=5.9)
for o_ in lamp.children_recursive: o_.visible_shadow = False; o_.visible_camera = False
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(0.35, DY + 5.85, 5.42)); bpy.context.active_object.visible_camera = False; bpy.context.active_object.data.materials.append(principled("lampglow", (1, 0.8, 0.5), emission=((1.0, 0.65, 0.3), 30.0))); bpy.context.active_object.visible_shadow = False
sl = light("streetlight", (0.35, DY + 5.85, 5.3), (0.1, DY + 1.0, 0), 1300.0, "SPOT", radius=0.1, color=(1.0, 0.62, 0.3), cone=120, blend=0.5)
moon = light("night", (0, DY + 6, 6), (0, DY + 3, 0), 25.0, "AREA", size=(12, 8), color=(0.45, 0.55, 0.85)); moon.visible_camera = False; moon.data.energy = 8.0
# footprints in the fresh snow, coming to the step
for i in range(9):
    side = 0.11 if i % 2 else -0.11
    fp = pbox("print%d" % i, (-0.05, -0.13, -0.025), (0.05, 0.13, 0.0), principled("print", (0.5, 0.55, 0.65), rough=0.9))
    fp.location = (-0.15 + side + i * 0.05, DY + 1.7 + i * 0.6, -0.155); fp.rotation_euler = (0, 0, math.radians(-10))
# falling snow
flake = principled("flake", (1, 1, 1), rough=0.5, emission=((1, 1, 1), 0.3))
for i in range(260):
    x = random.uniform(-3, 4); y = random.uniform(DY + 0.4, DY + 8); z = random.uniform(0, 4.5)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.006, 0.014), location=(x, y, z)); bpy.context.active_object.data.materials.append(flake)
    bpy.context.active_object.visible_shadow = False
# ---------------------------------------------------------------- Frank: never seen. Only his shadow, thrown in by the lamp.
man = bpy.data.objects.new("man", None); s.collection.objects.link(man)
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.27, radius2=0.19, depth=0.95, location=(0, 0, 0.92)); coat = bpy.context.active_object
parts = [coat, cyl("m_legl", 0.065, 0.5, (-0.1, 0, 0.25), None, verts=12), cyl("m_legr", 0.065, 0.5, (0.1, 0, 0.25), None, verts=12),
         solid_box("m_shoulders", (-0.24, -0.11, 1.28), (0.24, 0.11, 1.42), None, bevel=0.05), cyl("m_neck", 0.05, 0.1, (0, 0, 1.46), None, verts=16),
         cyl("m_arml", 0.055, 0.7, (-0.27, 0, 1.05), None, rot=(0, math.radians(-6), 0), verts=12), cyl("m_armr", 0.055, 0.7, (0.27, 0, 1.05), None, rot=(0, math.radians(6), 0), verts=12),
         cyl("m_hatbrim", 0.15, 0.012, (0, 0, 1.66), None, verts=32), cyl("m_hattop", 0.095, 0.12, (0, 0, 1.73), None, verts=24)]
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.095, location=(0, 0, 1.57)); parts.append(bpy.context.active_object)
for p_ in parts:
    p_.parent = man; p_.visible_camera = False; p_.visible_glossy = False; p_.visible_transmission = False; p_.visible_diffuse = False
man.location = (0.12, DY + 1.25, -0.16)
vis(man, [])
import people as pp
fk, fkb, fkx = pp.person("frank", "male", 1.77, outfit={"shirt": (pp.lin((40, 38, 36)), 0.85, 0.5, 0.25), "trousers": (pp.lin((34, 33, 34)), 0.8, 0.3, 0.12), "shoes": (pp.lin((20, 16, 14)), 0.4, 0.0, 0.0)},
                         hat=("cap", pp.lin((44, 40, 36))), coat=True)
pp.pose(fk, {"uarm.L": (0.1, -0.08, -1), "uarm.R": (-0.12, -0.05, -1), "farm.L": (0.0, -0.3, -1), "farm.R": (-0.02, -0.2, -1), "hand.L": (0, -0.2, -1), "hand.R": (0, -0.1, -1),
             "neck": (0, -0.3, 1), "head": (0, -0.3, 1)})
fk.location = (0.08, DY + 0.42, -0.02)
vis(fk, [2])
# frame 1: the pane glows with the lamp; a line of cold light under the door
cam = camera(pos=(0.12, 0.7, 1.3), target=(0.0, DY, 0.9), lens=28, fstop=4.0, focus=(0.0, DY, 1.0))
k3d.camera_move(cam, [{"frame": 1, "pos": (0.12, 0.7, 1.3), "target": (0.0, DY, 0.9), "focus": (0.0, DY, 1.0)}, {"frame": 2, "pos": (0.1, 0.55, 1.5), "target": (0.0, DY, 0.35), "focus": (0.0, DY + 0.3, 0.6)}])
k3d.sky_fill(strength=0.02, color=(0.35, 0.42, 0.6))
render(a)
