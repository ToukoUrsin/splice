"""Splice world helpers: textured materials from Poly Haven folders, glTF import sized to the world, procedural 1962 props."""
import sys, math, pathlib
sys.path.insert(0, "lib")
import bpy, numpy as np
from mathutils import Vector
import k3d, k3d_base
from k3d import *

AS = pathlib.Path("assets")
FONTS = pathlib.Path("art/fonts")

def tex_mat(name, folder, scale=1.0, rough_mult=1.0, tint=None, bump=1.0, rough_add=0.0):
    m = bpy.data.materials.new(name); nt = k3d_base._tree(m); nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(p.outputs[0], out.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale); nt.links.new(tc.outputs["UV"], mp.inputs[0])
    d = AS / folder / "textures"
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
    ro = img("rough", False); arm = img("arm", False)
    if ro or arm:
        mr = nt.nodes.new("ShaderNodeMath"); mr.operation = "MULTIPLY_ADD"; mr.inputs[1].default_value = rough_mult; mr.inputs[2].default_value = rough_add
        if ro: nt.links.new(ro.outputs[0], mr.inputs[0])
        else:
            sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(arm.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], mr.inputs[0])
        nt.links.new(mr.outputs[0], p.inputs["Roughness"])
    nr = img("nor_gl", False)
    if nr:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
        nt.links.new(nr.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], p.inputs["Normal"])
    return m

def plane(name, size, loc, rot, mat):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    if mat: o.data.materials.append(mat)
    return o

def box_uv(name, lo, hi, mat, bevel=0.0):
    """A box with cube-projected UVs (for tiled textures, 1 UV unit = 1 m)."""
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]; sz = [hi[i] - lo[i] for i in range(3)]
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.active_object; o.name = name
    o.scale = sz; bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=1.0); bpy.ops.object.mode_set(mode="OBJECT")
    if mat: o.data.materials.append(mat)
    if bevel: k3d_base._bevel(o, bevel, 3)
    return o

def import_gltf(name, loc, height=None, width=None, length=None, rot_z=0.0, rot=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(next((AS / name).glob("*.gltf"))))
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    P = np.array([tuple(p) for p in pts]); lo, hi = P.min(0), P.max(0)
    k = 1.0
    if height: k = height / (hi[2] - lo[2])
    if width: k = width / max(hi[0] - lo[0], hi[1] - lo[1])
    if length: k = length / (hi[0] - lo[0])
    emp = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(emp)
    c = (lo + hi) / 2
    for r in roots:
        r.parent = emp; r.location = Vector(r.location) - Vector((c[0], c[1], lo[2]))
    emp.scale = (k, k, k); emp.location = loc
    emp.rotation_euler = rot if rot else (0, 0, rot_z)
    emp["size"] = tuple(float(v) for v in (hi - lo) * k)
    return emp

def principled(name, color, rough=0.5, metallic=0.0, coat=0.0, emission=None, transmission=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); nt = k3d_base._tree(m)
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*color[:3], 1); p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metallic; p.inputs["Coat Weight"].default_value = coat
    if transmission: p.inputs["Transmission Weight"].default_value = transmission
    if alpha < 1: p.inputs["Alpha"].default_value = alpha
    if emission: p.inputs["Emission Color"].default_value = (*emission[0][:3], 1); p.inputs["Emission Strength"].default_value = emission[1]
    return m

def cyl(name, r, depth, loc, mat, rot=(0, 0, 0), verts=64, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    if mat: o.data.materials.append(mat)
    if bevel: k3d_base._bevel(o, bevel, 3)
    return o

def label(string, size, loc, rot, mat, font="SpecialElite-Regular.ttf", align="CENTER", extrude=0.0):
    cu = bpy.data.curves.new(string[:10], "FONT"); cu.body = string; cu.size = size; cu.align_x = align; cu.align_y = "CENTER"
    f = FONTS / font
    if f.exists(): cu.font = bpy.data.fonts.load(str(f))
    cu.extrude = extrude
    o = bpy.data.objects.new("txt_" + string[:8], cu); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; cu.materials.append(mat)
    return o

# ------------------------------------------------------------------ procedural props
def reel(name, loc, r=0.089, rot=(0, 0, 0), pack=0.8, tape_m=None, alu=None):
    """A 7 inch tape reel: two flanges with three windows, a hub, a tape pack of radius r*pack."""
    alu = alu or pbr("reel_alu", srgb(170, 172, 176), metallic=1.0, rough=0.28)
    tape_m = tape_m or principled("reel_tape", srgb(96, 56, 30), rough=0.45, coat=0.2)
    emp = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(emp)
    th = 0.0013
    for zz in (-0.0045, 0.0045):
        f = cyl(name + "_fl", r, th, (0, 0, zz), alu, verts=96)
        for i in range(3):
            a0 = i * 2 * math.pi / 3
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r * 0.27, depth=th * 4, location=(math.cos(a0) * r * 0.58, math.sin(a0) * r * 0.58, zz))
            hole = bpy.context.active_object
            bm = f.modifiers.new("win", "BOOLEAN"); bm.object = hole; bm.operation = "DIFFERENCE"
            hole.hide_render = True; hole.hide_viewport = True; hole["hole"] = True; hole.parent = f; hole.matrix_parent_inverse = f.matrix_world.inverted()
        f.parent = emp
    if pack > 0:
        p = cyl(name + "_pack", r * pack, 0.0064, (0, 0, 0), tape_m, verts=96); p.parent = emp
    h = cyl(name + "_hub", r * 0.26, 0.0092, (0, 0, 0), alu, verts=48); h.parent = emp
    emp.location = loc; emp.rotation_euler = rot
    return emp

def pbox(name, lo, hi, mat, bevel=0.0):
    """solid_box whose origin stays at (0,0,0), so location/rotation pivot there (k3d's solid_box centres it)."""
    o = solid_box(name, lo, hi, mat, bevel)
    from mathutils import Matrix
    o.data.transform(Matrix.Translation(o.location)); o.location = (0, 0, 0)
    return o

def wall_clock(name, loc, rot, hh, mm, r=0.16):
    """A plain station wall clock showing hh:mm (rim, white face, 12 ticks, black hands)."""
    emp = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(emp)
    rim = cyl(name + "_rim", r, 0.05, (0, 0, 0), pbr("clockrim", srgb(40, 40, 42), metallic=0.6, rough=0.35), verts=96, bevel=0.006); rim.parent = emp
    face = cyl(name + "_face", r * 0.92, 0.002, (0, 0, 0.025), principled("clockface", srgb(236, 232, 220), rough=0.6), verts=96); face.parent = emp
    glass = cyl(name + "_glass", r * 0.93, 0.004, (0, 0, 0.032), principled("glass", (1, 1, 1), rough=0.02, transmission=1.0), verts=96); glass.parent = emp; glass.visible_shadow = False
    ink = principled("clockink", srgb(16, 16, 16), rough=0.5)
    for i in range(12):
        a = i * math.pi / 6; L = 0.035 if i % 3 == 0 else 0.018
        t = pbox(name + "_tk%d" % i, (-0.004 if i % 3 == 0 else -0.0025, r * 0.82 - L, 0), (0.004 if i % 3 == 0 else 0.0025, r * 0.82, 0.001), ink)
        t.location = (0, 0, 0.0265); t.rotation_euler = (0, 0, -a); t.parent = emp
    ah = -((hh % 12) + mm / 60) * math.pi / 6; am = -mm * math.pi / 30
    hand_h = pbox(name + "_hh", (-0.006, -0.02, 0), (0.006, r * 0.5, 0.002), ink); hand_h.location = (0, 0, 0.0275); hand_h.rotation_euler = (0, 0, ah); hand_h.parent = emp
    hand_m = pbox(name + "_mh", (-0.004, -0.025, 0), (0.004, r * 0.76, 0.002), ink); hand_m.location = (0, 0, 0.0295); hand_m.rotation_euler = (0, 0, am); hand_m.parent = emp
    emp.location = loc; emp.rotation_euler = rot
    return emp
