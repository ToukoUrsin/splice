"""SPLICE edit booth macro: splicing block, tape, razor, chinagraph pencil under the lamp. Look test."""
import sys, math, pathlib
sys.path.insert(0, "lib")
import bpy, numpy as np
from mathutils import Vector
import k3d, k3d_base
from k3d import *

AS = "assets"
def _x(p):
    p.add_argument("--key", type=float, default=6.0)
    p.add_argument("--cam", default="0.15,-0.30,0.25")
    p.add_argument("--lens", type=float, default=50)
    p.add_argument("--fstop", type=float, default=4.0)
a = k3d.args(_x)
CAM = tuple(float(v) for v in a.cam.split(","))
s = k3d.studio(frames=(1, 48), exposure=0.0, look="medium", bloom=0.08)

def tex_mat(name, folder, scale=1.0, rough_mult=1.0, tint=None, bump=1.0):
    m = bpy.data.materials.new(name); nt = k3d_base._tree(m); nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(p.outputs[0], out.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale); nt.links.new(tc.outputs["UV"], mp.inputs[0])
    d = pathlib.Path(AS) / folder / "textures"
    def img(suffix, colour):
        f = next(iter(sorted(d.glob("*_" + suffix + "_1k.jpg"))), None)
        if not f: return None
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(f))
        if not colour: t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs[0], t.inputs[0]); return t
    dif = img("diff", True)
    if dif:
        if tint:
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
            mx.inputs["Factor"].default_value = 1.0; mx.inputs[7].default_value = (*tint, 1)
            nt.links.new(dif.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], p.inputs["Base Color"])
        else:
            nt.links.new(dif.outputs[0], p.inputs["Base Color"])
    ro = img("rough", False)
    arm = img("arm", False)
    if ro or arm:
        mr = nt.nodes.new("ShaderNodeMath"); mr.operation = "MULTIPLY"; mr.inputs[1].default_value = rough_mult
        if ro: nt.links.new(ro.outputs[0], mr.inputs[0])
        else:
            sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(arm.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], mr.inputs[0])
        nt.links.new(mr.outputs[0], p.inputs["Roughness"])
    nr = img("nor_gl", False)
    if nr:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
        nt.links.new(nr.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], p.inputs["Normal"])
    return m

def plane(name, size, loc, rot, mat, uv_scale=1.0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat); return o

def import_gltf(name, loc, height=None, width=None, rot_z=0.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(next((pathlib.Path(AS) / name).glob("*.gltf"))))
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    bpy.context.view_layer.update()
    pts = []
    for o in new:
        if o.type == "MESH":
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    P = np.array([tuple(p) for p in pts]); lo, hi = P.min(0), P.max(0)
    k = 1.0
    if height: k = height / (hi[2] - lo[2])
    if width: k = width / max(hi[0] - lo[0], hi[1] - lo[1])
    emp = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(emp)
    for r in roots: r.parent = emp
    c = (lo + hi) / 2
    for r in roots: r.location = Vector(r.location) - Vector((c[0], c[1], lo[2]))
    emp.scale = (k, k, k); emp.location = loc; emp.rotation_euler = (0, 0, rot_z)
    return emp

# ---------------------------------------------------------------- the desk, the wall
desk = plane("desk", (1.6, 1.2), (0, 0.15, 0), (0, 0, 0), tex_mat("desk", "wood_table_worn", 1.4, 1.0, tint=(0.55, 0.42, 0.32)))
wall = plane("wall", (2.0, 1.2), (0, 0.62, 0.5), (math.pi / 2, 0, 0), tex_mat("wall", "dark_paneled_wood", 1.5, 1.0, tint=(0.5, 0.45, 0.4)))

# ---------------------------------------------------------------- splicing block (EditAll style, 1/4 inch)
alu = pbr("alu", srgb(185, 187, 190), metallic=1.0, rough=0.38, rough_var=0.08, bump=0.15, bevel=0.0004)
L, Wd, H, TW = 0.152, 0.032, 0.0115, 0.00640
solid_box("block_base", (-L / 2, -Wd / 2, 0), (L / 2, Wd / 2, H - 0.0009), alu, bevel=0.0006)
solid_box("lip_a", (-L / 2, -Wd / 2, H - 0.0009), (L / 2, -TW / 2, H), alu, bevel=0.0004)
solid_box("lip_b", (-L / 2, TW / 2, H - 0.0009), (L / 2, Wd / 2, H), alu, bevel=0.0004)
slot = pbr("slot", (0.01, 0.01, 0.01, 1), rough=0.6)
for ang, x in ((45, 0.012), (90, -0.035), (60, 0.050)):
    o = solid_box("slot%d" % ang, (-0.00035, -Wd / 2 / math.sin(math.radians(ang)) - 0.0005, -0.0012), (0.00035, Wd / 2 / math.sin(math.radians(ang)) + 0.0005, 0.0003), slot)
    o.location = (x, 0, H - 0.0002); o.rotation_euler = (0, 0, math.radians(90 - ang))
# screws
for x in (-L / 2 + 0.008, L / 2 - 0.008):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0022, depth=0.0006, location=(x, Wd / 2 - 0.0055, H + 0.0002))
    sc = bpy.context.active_object; sc.data.materials.append(pbr("screw", srgb(90, 90, 92), metallic=1, rough=0.4))

# ---------------------------------------------------------------- the tape: a ribbon lying in the channel, falling to the desk
tape_m = bpy.data.materials.new("tape"); nt = k3d_base._tree(tape_m)
pt = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
pt.inputs["Base Color"].default_value = (*srgb(112, 64, 34)[:3], 1); pt.inputs["Roughness"].default_value = 0.42
pt.inputs["Coat Weight"].default_value = 0.25; pt.inputs["Coat Roughness"].default_value = 0.2
xs = np.linspace(-0.62, 0.62, 400)
zfloor, zch = 0.00008, H - 0.0009 + 0.00005
def zof(x):
    ax = abs(x)
    if ax <= L / 2: return zch
    u = min(1.0, (ax - L / 2) / 0.07)
    return zfloor + (zch - zfloor) * (1 - (3 * u * u - 2 * u * u * u))
gap = (0.0122 - 0.0001, 0.0122 + 0.0001)   # the 45 degree cut: a hairline
V, F = [], []
for i, x in enumerate(xs):
    yoff = 0.0 if abs(x) < 0.2 else (abs(x) - 0.2) ** 2 * 0.25 * np.sign(x)
    z = zof(x)
    V += [(x, -TW / 2 + 0.00003 + yoff, z), (x, TW / 2 - 0.00003 + yoff, z)]
    if i: F.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
tape = mesh_object("tape", np.array(V), F, smooth_angle=60, material=tape_m)
so = tape.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.00005

# chinagraph marks on the tape (where the word "not" starts and ends)
mark = pbr("china", srgb(235, 232, 222), rough=0.85, rough_var=0.1, bump=0.3, bump_scale=3000)
for x in (0.0122, 0.031):
    solid_box("mark%.3f" % x, (x - 0.0004, -TW / 2 + 0.0004, zch + 0.00006), (x + 0.0004, TW / 2 - 0.0004, zch + 0.00012), mark)

# the cut sliver lying on the desk
sl = solid_box("sliver", (-0.0095, -TW / 2, 0), (0.0095, TW / 2, 0.00005), tape_m)
sl.location = (0.05, -0.05, 0.0001); sl.rotation_euler = (0, 0, math.radians(-23))

# ---------------------------------------------------------------- razor blade (single edge, steel spine)
steel = pbr("steel", srgb(200, 202, 205), metallic=1.0, rough=0.26, rough_var=0.05, bevel=0.0001)
spine = pbr("spine", srgb(70, 72, 75), metallic=1.0, rough=0.35)
rz = bpy.data.objects.new("razor", None); s.collection.objects.link(rz)
b1 = solid_box("blade", (-0.019, -0.0095, 0), (0.019, 0.0060, 0.00025), steel); b1.parent = rz
b2 = solid_box("rspine", (-0.019, 0.0055, 0), (0.019, 0.0095, 0.0011), spine, bevel=0.0002); b2.parent = rz
rz.location = (0.055, -0.042, 0.0); rz.rotation_euler = (0, 0, math.radians(18))

# ---------------------------------------------------------------- chinagraph pencil (paper-wrapped, red)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0042, depth=0.15, location=(0, 0, 0))
pen = bpy.context.active_object; pen.data.materials.append(pbr("penpaper", srgb(150, 22, 20), rough=0.55, bump=0.2))
bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.0042, radius2=0.0012, depth=0.012, location=(0, 0, 0.081))
tip = bpy.context.active_object; tip.data.materials.append(pbr("penwax", srgb(235, 230, 220), rough=0.7)); tip.parent = pen
pen.rotation_euler = (math.radians(90), 0, math.radians(72)); pen.location = (-0.05, -0.075, 0.0042)

# ---------------------------------------------------------------- reel of tape behind, flat on the desk
alu2 = pbr("reel", srgb(160, 162, 166), metallic=1.0, rough=0.25)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.089, depth=0.0015, location=(-0.17, 0.17, 0.00075))
r0 = bpy.context.active_object; r0.data.materials.append(alu2)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.068, depth=0.0066, location=(-0.17, 0.17, 0.0048))
r1 = bpy.context.active_object; r1.data.materials.append(tape_m)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.028, depth=0.0068, location=(-0.17, 0.17, 0.0048))
r2 = bpy.context.active_object; r2.data.materials.append(alu2)

# ---------------------------------------------------------------- props from Poly Haven (CC0)
import_gltf("desk_lamp_arm_01", (0.26, 0.34, 0), height=0.42, rot_z=math.radians(200))
import_gltf("cigarette_pack", (0.17, 0.08, 0), width=0.088, rot_z=math.radians(-12))
import_gltf("vintage_lighter", (0.12, 0.13, 0), height=0.05, rot_z=math.radians(30))
import_gltf("mantel_clock_01", (-0.05, 0.50, 0), height=0.22, rot_z=math.radians(-8))

# ---------------------------------------------------------------- light: one lamp pool, a cool rim, near-black fill
key_light((0.14, 0.16, 0.40), (0.01, -0.01, 0.0), power=a.key, cone=55, soft=0.55, radius=0.035)
rim_light((-0.25, 0.45, 0.12), (0.02, 0.0, 0.0), power=6.0, size=(0.3, 0.15))
light("ceiling", (0.05, -0.05, 0.9), (0.0, 0.0, 0.0), 2.5, "AREA", size=(0.9, 0.9), color=(1.0, 0.93, 0.85))
k3d.sky_fill(strength=0.015, color=(0.5, 0.55, 0.7))

cam = camera(pos=CAM, target=(0.0, 0.0, 0.0), lens=a.lens, fstop=a.fstop, focus=(0.012, 0.0, 0.011))
k3d.camera_move(cam, [{"frame": 1, "pos": CAM, "target": (0.0, 0.0, 0.0), "focus": (0.012, 0.0, 0.011)}, {"frame": 48, "pos": tuple(c * 0.94 for c in CAM)}])
render(a)
