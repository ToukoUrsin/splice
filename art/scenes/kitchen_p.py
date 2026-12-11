"""Mulvaney kitchen, Mill Road, Ashford, 14 November 1962. Frames are plates:
1 night, all home, recorder on the table, radio off   2 night, all home, radio off   3 night, all home, radio on
4 night, Frank gone (toolbox + boots gone, his chair out), radio off   5 same, radio on   6 next morning, grey daylight
"""
import sys, random; sys.path.insert(0, "art/scenes")
from sw import *
a = k3d.args()
s = k3d.studio(frames=(1, 6), look="medium", bloom=0.12, motion_blur=False)
rnd = random.Random(7)

def vis(objs, frames_on):
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
        stack = [o]
        while stack:
            x = stack.pop(); stack += list(x.children)
            if x.get("hole"): continue
            for f in range(1, 7):
                x.hide_render = f not in frames_on; x.keyframe_insert("hide_render", frame=f)
def keyv(sock, values):
    for f, v in enumerate(values, 1):
        sock.default_value = v; sock.keyframe_insert("default_value", frame=f)

W2, D2, HT = 2.1, 1.5, 2.6          # half width, back wall y, ceiling
# ---------------------------------------------------------------- room
wallp = tex_mat("wallpaper", "decrepit_wallpaper", 1.2, 1.0, tint=(1.0, 1.0, 1.0), bump=0.6)
_nt = wallp.node_tree; _p = next(n for n in _nt.nodes if n.type == "BSDF_PRINCIPLED")
_src = _p.inputs["Base Color"].links[0].from_socket
_tc = _nt.nodes.new("ShaderNodeTexCoord"); _wv = _nt.nodes.new("ShaderNodeTexWave"); _wv.wave_type = "BANDS"; _wv.bands_direction = "X"
_wv.inputs["Scale"].default_value = 9.0; _wv.inputs["Distortion"].default_value = 0.0
_nt.links.new(_tc.outputs["Object"], _wv.inputs["Vector"])
_cr = _nt.nodes.new("ShaderNodeValToRGB"); _cr.color_ramp.interpolation = "CONSTANT"
_cr.color_ramp.elements[0].color = (*srgb(206, 196, 160)[:3], 1); _cr.color_ramp.elements[1].position = 0.62; _cr.color_ramp.elements[1].color = (*srgb(110, 128, 96)[:3], 1)
_nt.links.new(_wv.outputs["Fac"], _cr.inputs[0])
_mx = _nt.nodes.new("ShaderNodeMix"); _mx.data_type = "RGBA"; _mx.blend_type = "MULTIPLY"; _mx.inputs["Factor"].default_value = 0.85
_nt.links.new(_cr.outputs[0], _mx.inputs[6]); _nt.links.new(_src, _mx.inputs[7]); _nt.links.new(_mx.outputs[2], _p.inputs["Base Color"])
floor = plane("floor", (2 * W2 + 1, 6), (0, -1.0, 0), (0, 0, 0), tex_mat("lino", "old_linoleum_flooring_01", 1.6, 1.0, tint=(0.75, 0.7, 0.62)))
# back wall with a window hole (x -1.15..-0.15, z 0.95..2.05)
wx0, wx1, wz0, wz1 = 0.10, 1.10, 1.02, 2.05
for nm, lo, hi in (("bw_l", (-W2, D2, 0), (wx0, D2 + 0.12, HT)), ("bw_r", (wx1, D2, 0), (W2, D2 + 0.12, HT)),
                   ("bw_b", (wx0, D2, 0), (wx1, D2 + 0.12, wz0)), ("bw_t", (wx0, D2, wz1), (wx1, D2 + 0.12, HT))):
    box_uv(nm, lo, hi, wallp)
box_uv("lw", (-W2 - 0.12, -4, 0), (-W2, D2, HT), wallp)
box_uv("rw", (W2, -4, 0), (W2 + 0.12, D2, HT), wallp)
box_uv("ceil", (-W2, -4, HT), (W2, D2, HT + 0.1), principled("ceil", srgb(200, 192, 175), rough=0.9))
# skirting
paint = principled("trim", srgb(222, 214, 196), rough=0.45, coat=0.1)
box_uv("skirt", (-W2, D2 - 0.02, 0), (W2, D2, 0.12), paint)
# window frame + sash bars + glass
fr = 0.05
for nm, lo, hi in (("wf_l", (wx0 - fr, D2 - 0.04, wz0 - fr), (wx0, D2 + 0.06, wz1 + fr)), ("wf_r", (wx1, D2 - 0.04, wz0 - fr), (wx1 + fr, D2 + 0.06, wz1 + fr)),
                   ("wf_t", (wx0, D2 - 0.04, wz1), (wx1, D2 + 0.06, wz1 + fr)), ("sill", (wx0 - 0.1, D2 - 0.12, wz0 - 0.04), (wx1 + 0.1, D2 + 0.06, wz0)),
                   ("bar_v", ((wx0 + wx1) / 2 - 0.018, D2 + 0.01, wz0), ((wx0 + wx1) / 2 + 0.018, D2 + 0.05, wz1)),
                   ("bar_h", (wx0, D2 + 0.01, (wz0 + wz1) / 2 - 0.018), (wx1, D2 + 0.05, (wz0 + wz1) / 2 + 0.018))):
    box_uv(nm, lo, hi, paint, bevel=0.004)
glass = principled("winglass", (0.9, 0.95, 1.0), rough=0.04, transmission=1.0)
gl_ = plane("glass", (wx1 - wx0, wz1 - wz0), ((wx0 + wx1) / 2, D2 + 0.03, (wz0 + wz1) / 2), (math.pi / 2, 0, 0), glass); gl_.visible_shadow = False
# outside: night backdrop + snow
night = principled("night", (0, 0, 0), emission=((0.05, 0.07, 0.13), 1.0))
plane("outside", (8, 5), (0.6, D2 + 3.0, 1.5), (math.pi / 2, 0, 0), night)
snowm = principled("snow", (1, 1, 1), emission=((0.75, 0.8, 0.9), 0.6))
snow = []
for i in range(260):
    x = rnd.uniform(wx0 - 1.2, wx1 + 1.2); y = rnd.uniform(D2 + 0.3, D2 + 2.8); z = rnd.uniform(-0.3, 3.2)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rnd.uniform(0.004, 0.009), location=(x, y, z))
    o = bpy.context.active_object; o.data.materials.append(snowm); snow.append(o)
# a far street lamp through the window
lampm = principled("farlamp", (0, 0, 0), emission=((1.0, 0.55, 0.2), 40.0))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.018, location=(0.95, D2 + 2.6, 1.30)); bpy.context.active_object.data.materials.append(lampm)
wf_ = light("winfill", ((wx0 + wx1) / 2, D2 + 0.8, 1.6), ((wx0 + wx1) / 2, 0, 0.8), 10.0, "AREA", size=(1.0, 1.1), color=(0.55, 0.65, 1.0))
# cafe curtain (lower half), gathered
cur = principled("curtain", srgb(196, 64, 52), rough=0.8); cur.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.6
xs = np.linspace(wx0 - 0.02, wx1 + 0.02, 120); V = []; F = []
for i, x in enumerate(xs):
    y = D2 - 0.03 - 0.018 * (1 + math.sin(x * 60))
    V += [(x, y, wz0 + 0.02), (x, y, wz0 + 0.50)]
    if i: F.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
mesh_object("curtain", np.array(V), F, smooth_angle=80, material=cur)
cyl("rod", 0.008, wx1 - wx0 + 0.1, ((wx0 + wx1) / 2, D2 - 0.04, wz0 + 0.51), pbr("brass", srgb(180, 140, 70), metallic=1, rough=0.3), rot=(0, math.pi / 2, 0), verts=16)

# ---------------------------------------------------------------- doorway (left wall), dark hall beyond
box_uv("door_jamb", (-W2 + 0.0, -0.9, 0), (-W2 + 0.03, -0.0, 2.1), paint)

# ---------------------------------------------------------------- counter, stove, cabinet
ctr = tex_mat("counter", "kitchen_wood", 1.0, 1.0, tint=(0.8, 0.75, 0.7))
box_uv("counter", (-0.05, D2 - 0.62, 0), (1.32, D2, 0.88), principled("ctrbody", srgb(214, 206, 186), rough=0.5, coat=0.15), bevel=0.01)
for dx in (0.0, 0.46, 0.92):
    box_uv("cdoor_gap", (-0.03 + dx, D2 - 0.625, 0.10), (0.41 + dx, D2 - 0.618, 0.82), principled("gap", srgb(40, 34, 28), rough=0.8))
    box_uv("cdoor", (-0.02 + dx, D2 - 0.632, 0.11), (0.40 + dx, D2 - 0.622, 0.81), principled("ctrbody2", srgb(218, 210, 190), rough=0.45, coat=0.2), bevel=0.003)
    cyl("handle", 0.008, 0.11, (0.33 + dx, D2 - 0.645, 0.70), pbr("chrome2", srgb(210, 210, 210), metallic=1, rough=0.15), rot=(0, 0, 0), verts=16)
box_uv("countertop", (-0.08, D2 - 0.66, 0.88), (1.34, D2, 0.92), principled("formica", srgb(190, 70, 60), rough=0.35, coat=0.3), bevel=0.006)
import_gltf("electric_stove", (1.62, D2 - 0.33, 0), height=0.92, rot_z=math.pi)
shelfm = principled("shelfpaint", srgb(212, 204, 182), rough=0.45)
box_uv("shelf", (-1.25, D2 - 0.20, 1.62), (-0.45, D2, 1.65), shelfm)
import_gltf("mantel_clock_01", (-0.68, D2 - 0.12, 1.65), height=0.24, rot_z=math.pi)
import_gltf("ceramic_pot", (-1.05, D2 - 0.11, 1.65), height=0.16)
# a calendar on the wall: November 1962
calm = principled("calpaper", srgb(232, 226, 210), rough=0.8)
cal = plane("calendar", (0.30, 0.42), (-0.85, D2 - 0.004, 1.15), (math.pi / 2, 0, 0), calm)
ink2 = principled("calink", srgb(25, 22, 20), rough=0.6); red2 = principled("calred", srgb(160, 30, 25), rough=0.6)
label("NOVEMBER", 0.045, (-0.85, D2 - 0.006, 1.31), (math.pi / 2, 0, 0), red2)
label("1962", 0.03, (-0.85, D2 - 0.006, 1.265), (math.pi / 2, 0, 0), ink2)
for r_ in range(5):
    for c_ in range(7):
        dnum = r_ * 7 + c_ - 3 + 1
        if 1 <= dnum <= 30:
            label(str(dnum), 0.022, (-0.85 - 0.11 + c_ * 0.037, D2 - 0.006, 1.215 - r_ * 0.04), (math.pi / 2, 0, 0), red2 if dnum == 14 else ink2)
import_gltf("vintage_electric_kettle", (1.52, D2 - 0.40, 0.92), height=0.24, rot_z=math.radians(150))
import_gltf("pot_enamel_01", (1.78, D2 - 0.25, 0.92), height=0.15)
import_gltf("wooden_bowl_01", (0.15, D2 - 0.3, 0.92), width=0.24)

# ---------------------------------------------------------------- the radio (Bakelite table set), on the counter
bake = principled("bakelite", srgb(74, 38, 20), rough=0.22, coat=0.6)
radio = bpy.data.objects.new("radio", None); s.collection.objects.link(radio)
rb = box_uv("radio_body", (-0.17, -0.09, 0), (0.17, 0.09, 0.20), bake, bevel=0.028); rb.parent = radio
grille = principled("grille", srgb(150, 118, 80), rough=0.95); grille.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.8
gr = box_uv("radio_grille", (-0.15, -0.093, 0.035), (0.01, -0.085, 0.17), grille); gr.parent = radio
for i in range(5):
    b = box_uv("radio_bar%d" % i, (-0.15, -0.097, 0.05 + i * 0.026), (0.01, -0.091, 0.057 + i * 0.026), bake, bevel=0.002); b.parent = radio
dialm = principled("dial", srgb(230, 200, 140), rough=0.3, emission=((1.0, 0.62, 0.25), 0.0))
dl = cyl("radio_dial", 0.052, 0.006, (0.09, -0.09, 0.105), dialm, rot=(math.pi / 2, 0, 0), verts=64); dl.parent = radio
ring = cyl("radio_ring", 0.058, 0.004, (0.09, -0.092, 0.105), pbr("chrome", srgb(200, 200, 200), metallic=1, rough=0.12), rot=(math.pi / 2, 0, 0), verts=64); ring.parent = radio
needle = solid_box("radio_needle", (-0.0012, -0.045, 0), (0.0012, 0.045, 0.001), principled("needle", srgb(150, 20, 15))); needle.location = (0.09, -0.097, 0.105); needle.rotation_euler = (math.pi / 2, math.radians(25), 0); needle.parent = radio
for kx in (0.05, 0.13):
    k = cyl("radio_knob", 0.016, 0.02, (kx, -0.095, 0.035), bake, rot=(math.pi / 2, 0, 0), verts=32, bevel=0.003); k.parent = radio
radio.location = (1.08, D2 - 0.30, 0.92); radio.rotation_euler = (0, 0, math.radians(-22))
keyv(dialm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], [0, 0, 18, 0, 18, 0])
rl = light("radio_glow", (1.12, D2 - 0.45, 1.05), (0.8, D2 - 1.5, 0.8), 0.0, "POINT", size=(0.04, 0.04), color=(1.0, 0.6, 0.25))
for f, v in enumerate([0, 0, 7, 0, 7, 0], 1):
    rl.data.energy = v; rl.data.keyframe_insert("energy", frame=f)

# ---------------------------------------------------------------- the table and chairs
cloth = principled("cloth", srgb(225, 220, 205), rough=0.85)
# kitchen table: painted legs, a gingham cloth that falls over the edges
TX, TY, TW_, TD_, TH = -0.5, -0.05, 1.15, 0.78, 0.76
legm = principled("tablepaint", srgb(212, 204, 182), rough=0.45, coat=0.1)
box_uv("tabletop", (TX - TW_ / 2, TY - TD_ / 2, TH - 0.035), (TX + TW_ / 2, TY + TD_ / 2, TH - 0.005), legm, bevel=0.004)
for sx in (-1, 1):
    for sy in (-1, 1):
        box_uv("leg", (TX + sx * (TW_ / 2 - 0.06) - 0.025, TY + sy * (TD_ / 2 - 0.06) - 0.025, 0), (TX + sx * (TW_ / 2 - 0.06) + 0.025, TY + sy * (TD_ / 2 - 0.06) + 0.025, TH - 0.035), legm, bevel=0.004)
ging = bpy.data.materials.new("gingham"); _g = ging.node_tree if ging.node_tree else k3d_base._tree(ging); _gp = next(n for n in _g.nodes if n.type == "BSDF_PRINCIPLED")
_tc2 = _g.nodes.new("ShaderNodeTexCoord")
def _bands(axis):
    sep = _g.nodes.new("ShaderNodeSeparateXYZ"); _g.links.new(_tc2.outputs["UV"], sep.inputs[0])
    m1 = _g.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; m1.inputs[1].default_value = 2 * math.pi / 0.018
    _g.links.new(sep.outputs[axis], m1.inputs[0])
    sn = _g.nodes.new("ShaderNodeMath"); sn.operation = "SINE"; _g.links.new(m1.outputs[0], sn.inputs[0])
    gt = _g.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.0; _g.links.new(sn.outputs[0], gt.inputs[0])
    return gt
_bx, _by = _bands(0), _bands(1)
_ad = _g.nodes.new("ShaderNodeMath"); _ad.operation = "ADD"; _g.links.new(_bx.outputs[0], _ad.inputs[0]); _g.links.new(_by.outputs[0], _ad.inputs[1])
_cr2 = _g.nodes.new("ShaderNodeValToRGB"); _cr2.color_ramp.interpolation = "CONSTANT"
_e = _cr2.color_ramp.elements; _e[0].color = (*srgb(236, 230, 216)[:3], 1); _e[1].position = 0.3; _e[1].color = (*srgb(214, 120, 110)[:3], 1)
_e3 = _e.new(0.8); _e3.color = (*srgb(150, 36, 34)[:3], 1)
_mr2 = _g.nodes.new("ShaderNodeMath"); _mr2.operation = "MULTIPLY"; _mr2.inputs[1].default_value = 0.5
_g.links.new(_ad.outputs[0], _mr2.inputs[0]); _g.links.new(_mr2.outputs[0], _cr2.inputs[0]); _g.links.new(_cr2.outputs[0], _gp.inputs["Base Color"])
_gp.inputs["Roughness"].default_value = 0.85; _gp.inputs["Sheen Weight"].default_value = 0.5
# cloth: a grid draped by hand: flat on top, falling 0.22 m over each edge with soft folds
cw, cd, drop = TW_ + 0.10, TD_ + 0.10, 0.22
nx, ny = 90, 64
xs_ = np.linspace(-cw / 2 - drop, cw / 2 + drop, nx); ys_ = np.linspace(-cd / 2 - drop, cd / 2 + drop, ny)
Vc, Fc = [], []
for j, yv in enumerate(ys_):
    for i, xv in enumerate(xs_):
        ox = max(0.0, abs(xv) - TW_ / 2); oy = max(0.0, abs(yv) - TD_ / 2)
        cx_ = max(-TW_ / 2 - 0.004, min(TW_ / 2 + 0.004, xv)); cy_ = max(-TD_ / 2 - 0.004, min(TD_ / 2 + 0.004, yv))
        z = TH + 0.002 - (ox + oy) * 0.97
        wob = 0.008 * math.sin(xv * 31 + yv * 7) * min(1, (ox + oy) * 8)
        Vc.append((TX + cx_ + np.sign(xv) * min(ox, 0.012) + wob * (ox > 0), TY + cy_ + np.sign(yv) * min(oy, 0.012) + wob * (oy > 0), z))
        if i and j: Fc.append(((j - 1) * nx + i - 1, (j - 1) * nx + i, j * nx + i, j * nx + i - 1))
clo = mesh_object("cloth", np.array(Vc), Fc, smooth_angle=80, material=ging)
_sol = clo.modifiers.new("t", "SOLIDIFY"); _sol.thickness = 0.002
_uv = clo.data.uv_layers.new(name="flat")
for _lp in clo.data.loops:
    _vi = _lp.vertex_index; _uv.data[_lp.index].uv = (xs_[_vi % nx], ys_[_vi // nx])
ch_frank = import_gltf("painted_wooden_chair_01", (-1.22, -0.05, 0), height=0.95, rot_z=math.radians(-90))
ch_dot = import_gltf("painted_wooden_chair_02", (-0.45, 0.55, 0), height=0.95, rot_z=math.radians(180))
ch_ed = import_gltf("painted_wooden_chair_02", (0.22, -0.02, 0), height=0.95, rot_z=math.radians(90))
# Frank's chair pushed out when he is gone
for f, (loc, rz) in enumerate([((-1.22, -0.05, 0), -1.5708)] * 3 + [((-1.45, -0.35, 0), -1.05)] * 2 + [((-1.22, -0.05, 0), -1.5708)], 1):
    ch_frank.location = loc; ch_frank.rotation_euler = (0, 0, rz)
    ch_frank.keyframe_insert("location", frame=f); ch_frank.keyframe_insert("rotation_euler", frame=f)
for fc in (ch_frank.animation_data.action.fcurves if ch_frank.animation_data and hasattr(ch_frank.animation_data.action, "fcurves") else []):
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
# mugs, an ashtray-bowl, a newspaper
enamel = principled("enamel", srgb(232, 228, 216), rough=0.2, coat=0.5)
rimm = principled("enamelrim", srgb(30, 40, 70), rough=0.2, coat=0.5)
def mug(loc):
    m = cyl("mug", 0.042, 0.095, (loc[0], loc[1], TH + 0.0475), enamel, verts=48, bevel=0.003)
    cyl("mugrim", 0.0425, 0.006, (loc[0], loc[1], TH + 0.093), rimm, verts=48)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.006, location=(loc[0] + 0.05, loc[1], TH + 0.05), rotation=(math.pi / 2, 0, 0))
    bpy.context.active_object.data.materials.append(enamel)
    return m
mug((-0.55, -0.22)); mug((-0.12, 0.05)); mug((-0.75, 0.22))
paper = principled("newsprint", srgb(214, 206, 186), rough=0.9)
np1 = solid_box("newspaper", (-0.2, -0.14, 0), (0.2, 0.14, 0.004), paper); np1.location = (-0.2, 0.28, TH + 0.001); np1.rotation_euler = (0, 0, 0.3)

# the Webcor recorder (prologue only)
rec = bpy.data.objects.new("recorder", None); s.collection.objects.link(rec)
cs = box_uv("rec_case", (-0.19, -0.15, 0), (0.19, 0.15, 0.13), principled("tolex", srgb(62, 70, 64), rough=0.7), bevel=0.012); cs.parent = rec
tp = box_uv("rec_top", (-0.18, -0.14, 0.13), (0.18, 0.14, 0.135), principled("deckplate", srgb(110, 112, 108), metallic=0.7, rough=0.35)); tp.parent = rec
for rx in (-0.09, 0.09):
    r_ = reel("rec_reel", (rx, 0.02, 0.145), r=0.074, pack=0.78 if rx < 0 else 0.5); r_.parent = rec
for kx in (-0.12, -0.04, 0.04, 0.12):
    k = cyl("rec_key", 0.012, 0.02, (kx, -0.11, 0.145), principled("keycap", srgb(230, 225, 210), rough=0.4), verts=24); k.parent = rec
rec.location = (-0.5, 0.05, TH); rec.rotation_euler = (0, 0, math.radians(8))
vis(rec, [1])

# Frank's toolbox by his chair, his boots by the door: there while he is home
tb = import_gltf("metal_toolbox", (-0.95, -0.75, 0), width=0.5, rot_z=math.radians(70))
bt = import_gltf("rubber_boots", (-1.75, -0.55, 0), width=0.35, rot_z=math.radians(80))
peg = cyl("peg", 0.012, 0.08, (-1.38, D2 - 0.04, 1.42), principled("pegwood", srgb(90, 60, 36), rough=0.5), rot=(math.pi / 2, 0, 0), verts=16)
fhat = import_gltf("fishermans_hat", (-1.38, D2 - 0.1, 1.30), width=0.28, rot=(math.radians(75), 0, 0))
vis([tb, bt, fhat], [1, 2, 3, 6])

# ---------------------------------------------------------------- light: the pendant over the table
pend = import_gltf("hanging_industrial_lamp", (-0.45, 0.0, 1.62), height=0.98)
bulbm = principled("bulb", (1, 1, 1), emission=((1.0, 0.78, 0.5), 0.0))
bulb = cyl("bulb", 0.03, 0.05, (-0.45, 0.0, 1.66), bulbm, verts=24)
keyv(bulbm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], [40, 40, 40, 40, 40, 0])
key = light("pendant", (-0.45, 0.0, 1.56), (-0.45, 0.0, 0.0), 0.0, "SPOT", cone=130, blend=0.6, radius=0.03, color=(1.0, 0.78, 0.52))
fill = light("pendant_fill", (-0.45, 0.0, 2.3), (-0.45, 0.0, 2.6), 0.0, "POINT", radius=0.05, color=(1.0, 0.78, 0.52))
for f, (kv, fv) in enumerate([(220, 25)] * 5 + [(0, 0)], 1):
    key.data.energy = kv; key.data.keyframe_insert("energy", frame=f)
    fill.data.energy = fv; fill.data.keyframe_insert("energy", frame=f)
# morning: grey daylight through the window
day = light("daylight", ((wx0 + wx1) / 2, D2 + 0.4, 1.6), ((wx0 + wx1) / 2 + 0.6, -0.5, 0.5), 0.0, "AREA", size=(1.0, 1.1), color=(0.85, 0.9, 1.0))
for L_ in (day, wf_):
    L_.visible_camera = False; L_.visible_transmission = False; L_.visible_glossy = False
for f, v in enumerate([0, 0, 0, 0, 0, 700], 1):
    day.data.energy = v; day.data.keyframe_insert("energy", frame=f)
keyv(night.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], [1, 1, 1, 1, 1, 0])
dayout = plane("outside_day", (8, 5), (0.6, D2 + 2.98, 1.5), (math.pi / 2, 0, 0), principled("dayout", (0, 0, 0), emission=((0.78, 0.82, 0.86), 2.2)))
vis(dayout, [6]); vis(bpy.data.objects[[o.name for o in bpy.data.objects if o.data and getattr(o.data, "materials", None) and len(o.data.materials) and o.data.materials[0].name == "farlamp"][0]], [1, 2, 3, 4, 5])
k3d.sky_fill(strength=0.01, color=(0.5, 0.55, 0.7))


# ---------------------------------------------------------------- the family: Frank at his chair, Eddie at his, Dorothy at the radio
import people as pp
SEAT = 0.47
def seated(arm, head=(0, -0.45, 0.9), arms=None):
    d = {"thigh.L": (0.08, -1, 0.04), "thigh.R": (-0.08, -1, 0.04), "shin.L": (0.02, -0.12, -1), "shin.R": (-0.02, -0.12, -1), "foot.L": (0, -1, -0.3), "foot.R": (0, -1, -0.3),
         "spine": (0, -0.22, 1), "spine1": (0, -0.12, 1), "chest": (0, -0.1, 1), "neck": (0, -0.35, 1), "head": head}
    d.update(arms or {})
    pp.pose(arm, d)
fr, fb, fx_ = pp.person("frank", "male", 1.77, outfit={"shirt": (pp.lin((62, 50, 40)), 0.95, 0.6, 0.25), "trousers": (pp.lin((46, 44, 46)), 0.8, 0.3, 0.12), "hair": (pp.lin((70, 62, 56)), 0.6, 0.3, 0.5)}, hat=("cap", pp.lin((44, 40, 36))))
seated(fr, head=(0, -0.8, 0.55), arms={"uarm.L": (0.06, -0.3, -1), "uarm.R": (-0.06, -0.3, -1), "farm.L": (-0.3, -1, 0.06), "farm.R": (0.3, -1, 0.06), "hand.L": (-0.35, -1, -0.12), "hand.R": (0.35, -1, -0.12)})
fr.location = (-1.29, -0.05, SEAT + 0.07 - 0.515 * fr["H"]); fr.rotation_euler = (0, 0, math.radians(90))
ed, eb_, ex_ = pp.person("eddie", "male", 1.71, outfit={"shirt": (pp.lin((118, 52, 40)), 0.9, 0.5, 0.2), "trousers": (pp.lin((52, 62, 84)), 0.8, 0.3, 0.2), "hair": (pp.lin((40, 30, 22)), 0.6, 0.3, 0.6)})
seated(ed, head=(0, -0.2, 1), arms={"uarm.L": (0.1, -0.45, -1), "uarm.R": (-0.1, -0.45, -1), "farm.L": (-0.55, -0.85, 0.08), "farm.R": (0.55, -0.85, 0.12), "hand.L": (-0.7, -0.6, 0), "hand.R": (0.7, -0.6, 0)})
ed.location = (0.30, -0.02, SEAT + 0.07 - 0.515 * ed["H"]); ed.rotation_euler = (0, 0, math.radians(-90))
dr, db_, dx_ = pp.person("dorothy", "female", 1.63, outfit={"shirt": (pp.lin((92, 112, 110)), 0.85, 0.5, 0.2), "trousers": (pp.lin((176, 140, 118)), 0.6, 0.2, 0.0), "hair": (pp.lin((52, 34, 24)), 0.6, 0.3, 0.6)}, bun=True, skirt=(pp.lin((92, 112, 110)), 0.40))
pp.pose(dr, {"uarm.L": (0.08, -0.12, -1), "farm.L": (0.0, -0.45, -1), "hand.L": (0, -0.3, -1), "uarm.R": (-0.25, -0.35, -0.9), "farm.R": (-0.35, -0.9, 0.05), "hand.R": (-0.3, -1, -0.3),
             "neck": (-0.1, -0.25, 1), "head": (-0.3, -0.45, 0.85)})
dr.location = (0.70, 0.66, 0); dr.rotation_euler = (0, 0, math.radians(205))
vis([fr], [1, 2, 3]); vis([ed, dr], [1, 2, 3, 4, 5])


# ---------------------------------------------------------------- the family in silhouette: dark shapes against the lit room, edges from the pendant
SILK = 0.03
_fam = {fr.name, ed.name, dr.name}
_hold = bpy.data.materials.new("family_holdout"); _hold.use_nodes = True
_hn = _hold.node_tree.nodes; [_hn.remove(n_) for n_ in list(_hn)]
_ho = _hn.new("ShaderNodeHoldout"); _out = _hn.new("ShaderNodeOutputMaterial"); _hold.node_tree.links.new(_ho.outputs[0], _out.inputs["Surface"])
bpy.context.scene.render.film_transparent = True
bpy.context.scene.render.image_settings.color_mode = "RGBA"
for o in bpy.data.objects:
    root = o
    while root.parent: root = root.parent
    if root.name not in _fam or o.type != "MESH": continue
    for ms in o.material_slots: ms.material = _hold
    for ms in []:
        m = ms.material
        if not m or m.get("sil"): continue
        m["sil"] = 1
        p = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not p: continue
        c = p.inputs["Base Color"].default_value
        p.inputs["Base Color"].default_value = (c[0] * SILK, c[1] * SILK, c[2] * SILK, 1)
        for k_, v_ in (("Subsurface Weight", 0.0), ("Sheen Weight", 0.0), ("Specular IOR Level", 0.25)):
            if k_ in p.inputs: p.inputs[k_].default_value = v_
        p.inputs["Roughness"].default_value = max(0.55, p.inputs["Roughness"].default_value)
ww = light("wall_wash", (-0.6, D2 - 0.7, HT - 0.05), (-0.6, D2, 0.9), 60.0, "AREA", size=(3.0, 0.3), color=(1.0, 0.82, 0.6)); ww.visible_camera = False; ww.visible_glossy = False
bounce = light("bounce", (0.0, -1.5, 2.5), (0.0, 0.0, 0.0), 0.0, "AREA", size=(2.5, 2.0), color=(1.0, 0.85, 0.7)); bounce.visible_camera = False
# the lamp, its bulb and the wall wash do not touch the family: they stay shapes against the lit room
_fc = bpy.data.collections.new("family_unlit")
for o in bpy.data.objects:
    r_ = o
    while r_.parent: r_ = r_.parent
    if r_.name in _fam and o.type == "MESH": _fc.objects.link(o)
for co in _fc.collection_objects: co.light_linking.link_state = "EXCLUDE"
for L_ in (key, fill, ww, bounce, bulb):
    L_.light_linking.receiver_collection = _fc

cam = camera(pos=(0.75, -2.45, 1.30), target=(-0.15, 0.8, 0.92), lens=32, fstop=2.8, focus=(-0.5, 0.05, 0.85))
render(a)
