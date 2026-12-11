"""Radio Ashford 1340, Studio B: the edit bench. Frames are plates:
1 5:12 pm, ON AIR off   2 11:00 pm, ON AIR off   3 11:00 pm, ON AIR on   4 1:00 am, ON AIR on
"""
import sys, random; sys.path.insert(0, "art/scenes")
from sw import *
a = k3d.args()
s = k3d.studio(frames=(1, 4), look="medium", bloom=0.15, motion_blur=False)
NF = 4
def vis(objs, on):
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
        st = [o]
        while st:
            x = st.pop(); st += list(x.children)
            if x.get("hole"): continue
            for f in range(1, NF + 1):
                x.hide_render = f not in on; x.keyframe_insert("hide_render", frame=f)
def keyv(sock, vals):
    for f, v in enumerate(vals, 1):
        sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
def keyl(L, vals):
    for f, v in enumerate(vals, 1):
        L.data.energy = v; L.data.keyframe_insert("energy", frame=f)

BW, BY, HT = 2.0, 0.9, 2.7
# ---------------------------------------------------------------- walls: wood wainscot, acoustic tile above
wain = tex_mat("wain", "dark_paneled_wood", 1.0, 1.0, tint=(0.55, 0.42, 0.32))
tile = bpy.data.materials.new("acoustic"); nt = k3d_base._tree(tile); p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
br.inputs["Scale"].default_value = 3.3; br.inputs["Mortar Size"].default_value = 0.006; br.offset = 0.0; br.squash = 1.0
br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 1.0
br.inputs["Color1"].default_value = (*srgb(214, 206, 186)[:3], 1); br.inputs["Color2"].default_value = (*srgb(206, 198, 178)[:3], 1); br.inputs["Mortar"].default_value = (*srgb(170, 162, 145)[:3], 1)
nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
dots = nt.nodes.new("ShaderNodeTexVoronoi"); dots.inputs["Scale"].default_value = 160.0; dots.inputs["Randomness"].default_value = 0.0
nt.links.new(tc.outputs["UV"], dots.inputs["Vector"])
dr = nt.nodes.new("ShaderNodeMath"); dr.operation = "LESS_THAN"; dr.inputs[1].default_value = 0.16; nt.links.new(dots.outputs["Distance"], dr.inputs[0])
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[7].default_value = (0.05, 0.045, 0.04, 1)
nt.links.new(dr.outputs[0], mx.inputs["Factor"]); nt.links.new(br.outputs["Color"], mx.inputs[6]); nt.links.new(mx.outputs[2], p.inputs["Base Color"])
p.inputs["Roughness"].default_value = 0.95
box_uv("wall_lo", (-BW, BY, 0), (BW, BY + 0.1, 1.0), wain)
for i_, (lo_, hi_) in enumerate((((-BW, BY, 1.0), (0.55, BY + 0.1, HT)), ((1.75, BY, 1.0), (BW, BY + 0.1, HT)), ((0.55, BY, 1.0), (1.75, BY + 0.1, 1.25)), ((0.55, BY, 2.05), (1.75, BY + 0.1, HT)))):
    box_uv("wall_hi%d" % i_, lo_, hi_, tile)
box_uv("wall_l", (-BW - 0.1, -3, 0), (-BW, BY, HT), tile)
box_uv("rail", (-BW, BY - 0.03, 0.98), (BW, BY, 1.03), principled("railwood", srgb(70, 44, 28), rough=0.4, coat=0.3), bevel=0.004)
floor = plane("floor", (6, 6), (0, -1.5, 0), (0, 0, 0), tex_mat("lino2", "old_linoleum_flooring_01", 1.6, 1.0, tint=(0.45, 0.5, 0.48)))
# control-room window (dark glass, a faint light beyond)
wf = principled("winframe", srgb(60, 58, 55), metallic=0.5, rough=0.4)
for lo_, hi_ in (((0.55, BY - 0.04, 1.25), (1.75, BY + 0.02, 1.30)), ((0.55, BY - 0.04, 2.00), (1.75, BY + 0.02, 2.05)), ((0.55, BY - 0.04, 1.25), (0.60, BY + 0.02, 2.05)), ((1.70, BY - 0.04, 1.25), (1.75, BY + 0.02, 2.05))):
    box_uv("cwin_frame", lo_, hi_, wf, bevel=0.004)
gw = plane("cwin", (1.1, 0.7), (1.15, BY - 0.045, 1.65), (math.pi / 2, 0, 0), principled("cwin_glass", (0.9, 0.95, 0.95), rough=0.03, transmission=1.0)); gw.visible_shadow = False
# the control room beyond: dark, one warm desk lamp, a rack of meters
box_uv("cr_back", (0.3, BY + 1.6, 0), (2.2, BY + 1.7, HT), principled("crwall", srgb(50, 46, 42), rough=0.9))
box_uv("cr_desk", (0.4, BY + 0.6, 0.72), (2.0, BY + 1.3, 0.78), principled("crdesk", srgb(60, 44, 32), rough=0.5))
for i in range(6):
    box_uv("cr_meter%d" % i, (0.55 + i * 0.22, BY + 1.55, 1.2), (0.72 + i * 0.22, BY + 1.6, 1.32), principled("crm%d" % i, srgb(120, 100, 70), emission=((1.0, 0.65, 0.25), 0.12)))
crl = light("cr_lamp", (1.4, BY + 1.0, 1.4), (1.4, BY + 1.0, 0.78), 25.0, "POINT", radius=0.05, color=(1.0, 0.75, 0.45))

# ---------------------------------------------------------------- the bench
benchm = tex_mat("bench", "wood_table_worn", 1.2, 1.0, tint=(0.55, 0.42, 0.32))
box_uv("benchtop", (-1.7, BY - 0.75, 0.74), (1.9, BY, 0.78), benchm, bevel=0.005)
box_uv("bench_front", (-1.7, BY - 0.75, 0.55), (1.9, BY - 0.72, 0.74), principled("benchfront", srgb(60, 40, 28), rough=0.6))

# ---------------------------------------------------------------- the deck (Ampex-style console top on the bench, tilted)
deck = bpy.data.objects.new("deck", None); s.collection.objects.link(deck)
grey = principled("deckgrey", srgb(120, 124, 122), metallic=0.3, rough=0.45)
dark = principled("deckdark", srgb(30, 30, 30), rough=0.4)
box_uv("deck_body", (-0.48, -0.30, 0), (0.48, 0.30, 0.16), grey, bevel=0.01).parent = deck
plate = box_uv("deck_plate", (-0.46, -0.28, 0.16), (0.46, 0.28, 0.17), principled("deckplate2", srgb(150, 152, 150), metallic=0.6, rough=0.35), bevel=0.003); plate.parent = deck
tape_m = principled("tape", srgb(96, 56, 30), rough=0.45, coat=0.2)
r1 = reel("reel_l", (-0.25, 0.03, 0.19), r=0.133, pack=0.82, tape_m=tape_m); r1.parent = deck
r2 = reel("reel_r", (0.25, 0.03, 0.19), r=0.133, pack=0.50, tape_m=tape_m); r2.parent = deck
for x_, rr_, m_ in ((0.15, 0.006, chrome0 := pbr("capchrome", srgb(220, 220, 222), metallic=1.0, rough=0.12)), (0.175, 0.016, dark), (-0.14, 0.008, chrome0), (0.12, 0.008, chrome0)):
    c_ = cyl("guide", rr_, 0.03, (x_, -0.157 + (0.018 if rr_ == 0.016 else 0), 0.185), m_, verts=32); c_.parent = deck
np_ = box_uv("nameplate", (-0.12, -0.29, 0.06), (0.12, -0.301, 0.1), pbr("np", srgb(200, 180, 120), metallic=1.0, rough=0.3)); np_.parent = deck
hc = box_uv("headcover", (-0.07, -0.21, 0.17), (0.07, -0.12, 0.22), dark, bevel=0.01); hc.parent = deck
for x in (-0.2, -0.1, 0.0, 0.1, 0.2):
    k_ = cyl("deckkey", 0.018, 0.02, (x, -0.245, 0.18), principled("keyblack", srgb(20, 20, 20), rough=0.3), verts=24); k_.parent = deck
# VU meter with amber glow
vum = principled("vu", srgb(235, 200, 120), rough=0.4, emission=((1.0, 0.7, 0.3), 1.5))
vu = box_uv("vu_face", (0.32, -0.27, 0.17), (0.43, -0.19, 0.175), vum); vu.parent = deck
nd = pbox("vu_needle", (-0.0008, 0, 0), (0.0008, 0.06, 0.001), principled("vuneedle", (0.02, 0.02, 0.02))); nd.location = (0.375, -0.265, 0.176); nd.rotation_euler = (0, 0, math.radians(-25)); nd.parent = deck
# tape path between the reels through the heads
tp = pbox("tapepath", (-0.25, -0.16, 0.185), (0.25, -0.1587, 0.19), tape_m); tp.parent = deck
deck.location = (-0.35, BY - 0.38, 0.78); deck.rotation_euler = (math.radians(14), 0, 0)
# splicing block screwed to the bench front, tape in it
alu = pbr("alu", srgb(185, 187, 190), metallic=1.0, rough=0.38, rough_var=0.08, bump=0.15, bevel=0.0004)
sb = box_uv("splice_block", (0.25, BY - 0.68, 0.78), (0.40, BY - 0.648, 0.7915), alu, bevel=0.0006)
# ---------------------------------------------------------------- the microphone (ribbon type, on a desk stand)
chrome = pbr("chrome", srgb(210, 210, 212), metallic=1.0, rough=0.15)
mic = bpy.data.objects.new("mic", None); s.collection.objects.link(mic)
cyl("mic_base", 0.08, 0.02, (0, 0, 0.01), dark, verts=48, bevel=0.005).parent = mic
cyl("mic_pole", 0.008, 0.32, (0, 0, 0.17), chrome, verts=16).parent = mic
body = box_uv("mic_body", (-0.045, -0.03, 0.33), (0.045, 0.03, 0.50), chrome, bevel=0.03); body.parent = mic
for i in range(9):
    b_ = box_uv("mic_grille", (-0.046, -0.031, 0.355 + i * 0.016), (0.046, 0.031, 0.36 + i * 0.016), dark); b_.parent = mic
mic.location = (0.72, BY - 0.45, 0.78); mic.rotation_euler = (0, 0, math.radians(-20))
# ---------------------------------------------------------------- props
import_gltf("desk_lamp_arm_01", (1.35, BY - 0.25, 0.78), height=0.55, rot_z=math.radians(215))
import_gltf("cigarette_pack", (0.95, BY - 0.55, 0.78), width=0.088, rot_z=math.radians(20))
import_gltf("vintage_lighter", (1.05, BY - 0.6, 0.78), height=0.05, rot_z=math.radians(-10))
import_gltf("wooden_bowl_01", (1.2, BY - 0.6, 0.78), width=0.16)
paper = principled("script", srgb(234, 228, 212), rough=0.85)
for i, (x, y, r) in enumerate(((0.55, -0.62, 0.08), (0.6, -0.58, -0.05))):
    pp = solid_box("page%d" % i, (-0.105, -0.148, 0), (0.105, 0.148, 0.0006), paper); pp.location = (x, BY + y, 0.781 + i * 0.0007); pp.rotation_euler = (0, 0, r)
import_gltf("metal_trash_can", (1.55, BY - 0.55, 0.0), height=0.42)
# ---------------------------------------------------------------- the clock: 5:12, 11:00, 1:00
c1 = wall_clock("clock512", (-1.05, BY, 1.62), (math.pi / 2, 0, 0), 5, 12, r=0.2)
c2 = wall_clock("clock1100", (-1.05, BY, 1.62), (math.pi / 2, 0, 0), 11, 0, r=0.2)
c3 = wall_clock("clock100", (-1.05, BY, 1.62), (math.pi / 2, 0, 0), 1, 0, r=0.2)
vis(c1, [1]); vis(c2, [2, 3]); vis(c3, [4])
# ---------------------------------------------------------------- ON AIR sign
sign = box_uv("onair_box", (-0.62, BY - 0.12, 1.56), (-0.16, BY, 1.77), principled("signbox", srgb(40, 36, 34), rough=0.4), bevel=0.01)
glassm = principled("onair_glass", srgb(120, 20, 15), rough=0.3, emission=((1.0, 0.08, 0.04), 0.0))
box_uv("onair_face", (-0.60, BY - 0.125, 1.58), (-0.18, BY - 0.12, 1.75), glassm)
lettm = principled("onair_letters", (0.9, 0.85, 0.8), rough=0.4, emission=((1.0, 0.9, 0.8), 0.0))
label("ON AIR", 0.11, (-0.39, BY - 0.128, 1.665), (math.pi / 2, 0, 0), lettm, font="SpecialElite-Regular.ttf")
keyv(glassm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], [0, 0, 12, 12])
keyv(lettm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], [0, 0, 6, 6])
red = light("onair_spill", (-0.39, BY - 0.3, 1.66), (-0.39, BY - 1.2, 1.0), 0.0, "AREA", size=(0.4, 0.15), color=(1.0, 0.1, 0.05))
keyl(red, [0, 0, 6, 6]); red.visible_camera = False
# ---------------------------------------------------------------- light: the bench lamp pool + cold room light
key = key_light((1.15, BY - 0.35, 1.25), (0.2, BY - 0.45, 0.78), power=70.0, cone=70, soft=0.6, radius=0.04)
keyl(key, [70, 60, 60, 55])
room = light("room", (0.0, -1.0, 2.6), (0.0, 0.5, 0.5), 0.0, "AREA", size=(2.5, 1.5), color=(0.75, 0.85, 1.0)); room.visible_camera = False
keyl(room, [55, 18, 18, 10])
k3d.sky_fill(strength=0.01, color=(0.5, 0.55, 0.7))
cam = camera(pos=(0.15, -1.25, 1.62), target=(-0.1, BY - 0.2, 1.0), lens=26, fstop=4.0, focus=(-0.3, BY - 0.38, 0.85))
render(a)
