"""People for the SPLICE scenes: Blender Studio's CC0 Human Base Meshes, rigged here (bones placed from the mesh,
heat weights), dressed by region (shirt or dress, trousers, shoes, skin, hair), posed by aiming bones at directions.
Faces are never the subject: figures are seen from behind, side-on in shadow, or as silhouettes."""
import bpy, math, numpy as np, mathutils
from mathutils import Vector, Matrix, Quaternion
HBF = "assets/human-base/human_base_meshes_bundle.blend"

def _load(name):
    with bpy.data.libraries.load(HBF, link=False) as (src, dst):
        dst.objects = [name]
    o = dst.objects[0]
    bpy.context.scene.collection.objects.link(o)
    o.location = (0, 0, 0)
    eyes = list(o.children)
    for c in eyes: c.parent = None
    return o, eyes

def _bake(o, level):
    """the multires level as a plain mesh"""
    for m in o.modifiers:
        if m.type == "MULTIRES": m.levels = m.render_levels = m.sculpt_levels = level
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    nm = o.name; bpy.data.objects.remove(o, do_unlink=True)
    ob = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    return ob

def _joints(V):
    """joint positions for an A-pose base mesh facing -Y, feet at z=0 (V: n x 3)"""
    z0 = V[:, 2].min(); H = V[:, 2].max() - z0
    def slab(z, xlo=-9, xhi=9, w=0.012):
        s = V[(np.abs(V[:, 2] - (z0 + z * H)) < w * H) & (V[:, 0] > xlo) & (V[:, 0] < xhi)]
        return s.mean(0) if len(s) else np.array([0, 0, z0 + z * H])
    def near(p, r):
        s = V[np.linalg.norm(V - p, axis=1) < r]
        return s.mean(0) if len(s) else p
    J = {}
    for k, z in (("hips", 0.53), ("spine", 0.60), ("spine1", 0.68), ("chest", 0.75), ("neck", 0.835), ("head", 0.875)):
        c = slab(z, -0.085 * H, 0.085 * H); J[k] = np.array([0.0, c[1], c[2]])
    J["top"] = np.array([0.0, J["head"][1] - 0.01, z0 + H])
    for sd, sg in (("L", 1), ("R", -1)):
        side = V[sg * V[:, 0] > 0]
        tip = side[np.argmax(sg * side[:, 0])]
        sh = np.array([sg * 0.105 * H, J["chest"][1] + 0.005, z0 + 0.815 * H])
        d = tip - sh; L = np.linalg.norm(d); u = d / L
        wr = tip - u * 0.105 * H; el = sh + (wr - sh) * 0.55
        J["shoulder." + sd] = near(sh, 0.035 * H) * 0.5 + sh * 0.5
        J["elbow." + sd] = near(el, 0.035 * H); J["wrist." + sd] = near(wr, 0.03 * H)
        J["hand." + sd] = J["wrist." + sd] + (tip - J["wrist." + sd]) * 0.75
        J["clav." + sd] = np.array([sg * 0.02 * H, J["chest"][1] - 0.01, z0 + 0.82 * H])
        legs = V[(sg * V[:, 0] > 0.01 * H) & (np.abs(V[:, 0]) < 0.15 * H)]
        def lslab(z, w=0.012):
            s = legs[np.abs(legs[:, 2] - (z0 + z * H)) < w * H]
            return s.mean(0)
        J["hip." + sd] = lslab(0.50) * np.array([1, 1, 1]); J["hip." + sd][2] = z0 + 0.515 * H
        J["knee." + sd] = lslab(0.285); J["ankle." + sd] = lslab(0.045, 0.01)
        ft = legs[legs[:, 2] < z0 + 0.03 * H]; toe = ft[np.argmin(ft[:, 1])]
        J["toe." + sd] = np.array([J["ankle." + sd][0], toe[1] + 0.02 * H, z0 + 0.012 * H])
    return J, H

BONES = [  # name, head joint, tail joint, parent, connected
    ("hips", "hips", "spine", None, False), ("spine", "spine", "spine1", "hips", True), ("spine1", "spine1", "chest", "spine", True),
    ("chest", "chest", "neck", "spine1", True), ("neck", "neck", "head", "chest", True), ("head", "head", "top", "neck", True)]
for _s in ("L", "R"):
    BONES += [("clav." + _s, "clav." + _s, "shoulder." + _s, "chest", False), ("uarm." + _s, "shoulder." + _s, "elbow." + _s, "clav." + _s, True),
              ("farm." + _s, "elbow." + _s, "wrist." + _s, "uarm." + _s, True), ("hand." + _s, "wrist." + _s, "hand." + _s, "farm." + _s, True),
              ("thigh." + _s, "hip." + _s, "knee." + _s, "hips", False), ("shin." + _s, "knee." + _s, "ankle." + _s, "thigh." + _s, True),
              ("foot." + _s, "ankle." + _s, "toe." + _s, "shin." + _s, True)]

def _mat(name, rgb, rough=0.8, sheen=0.0, bump=0.0, scale=300.0, folds=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*rgb, 1); p.inputs["Roughness"].default_value = rough
    if sheen: p.inputs["Sheen Weight"].default_value = sheen
    if bump:
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 4
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.002
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        if folds:
            nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 18.0; nz2.inputs["Detail"].default_value = 2
            bp2 = nt.nodes.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value = folds; bp2.inputs["Distance"].default_value = 0.01
            nt.links.new(nz2.outputs["Fac"], bp2.inputs["Height"]); nt.links.new(bp2.outputs["Normal"], bp.inputs["Normal"])
        nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def _skin(name, rgb):
    m = _mat(name, rgb, rough=0.5)
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Subsurface Weight"].default_value = 0.25; p.inputs["Subsurface Radius"].default_value = (0.012, 0.005, 0.003)
    return m

def _dist_weights(o, arm, V, H):
    bones = [(b.name, np.array(b.head_local[:]), np.array(b.tail_local[:])) for b in arm.data.bones]
    D = np.zeros((len(V), len(bones)))
    for j, (bn, h, t) in enumerate(bones):
        d = t - h; L2 = max(1e-9, d @ d); u = np.clip(((V - h) @ d) / L2, 0, 1)
        D[:, j] = np.linalg.norm(V - (h + u[:, None] * d), axis=1)
        if bn.endswith(".L"): D[V[:, 0] < -0.01 * H, j] = 9
        if bn.endswith(".R"): D[V[:, 0] > 0.01 * H, j] = 9
    dmin = D.min(1, keepdims=True); W = np.exp(-(D - dmin) / (0.012 * H)); W[D - dmin > 0.05 * H] = 0
    W /= W.sum(1, keepdims=True)
    for j, (bn, _, _) in enumerate(bones):
        g = o.vertex_groups.get(bn) or o.vertex_groups.new(name=bn)
        g.remove(list(range(len(V))))
        for i in np.nonzero(W[:, j] > 0.01)[0]: g.add([int(i)], float(W[i, j]), "REPLACE")

def lin(c): return tuple(((x / 255.0 + 0.055) / 1.055) ** 2.4 if x / 255.0 > 0.04045 else x / 255.0 / 12.92 for x in c)

def _curl(V, J, H, amt):
    """bend the fingers toward the palm (a relaxed, closed hand), before rigging"""
    for sd, sg in (("L", 1), ("R", -1)):
        w = J["wrist." + sd]; tip = w + (J["hand." + sd] - w) / 0.75; u = tip - w; Lh = np.linalg.norm(u); u /= Lh
        nc = np.array([-sg, 0.0, 0.0]); nc -= u * (nc @ u); nc /= np.linalg.norm(nc)
        K = w + u * 0.45 * Lh; fl = 0.55 * Lh; r = fl / amt; C = K + r * nc
        P = V - K; t = P @ u; s = P @ nc
        m = (t > 0) & (np.linalg.norm(V - (w + u * 0.6 * Lh), axis=1) < 0.7 * Lh) & (sg * V[:, 0] > 0)
        lat = P - np.outer(t, u) - np.outer(s, nc)
        th = t[m] / r
        d = -np.outer(np.cos(th), nc) + np.outer(np.sin(th), u)
        V[m] = C + (r - s[m])[:, None] * d + lat[m]
    return V

def person(name, kind="male", height=1.75, level=1, outfit=None, hat=None, hair=None, bun=False, skirt=None, coat=False, curl=1.1):
    """a rigged, dressed figure. Returns (armature, body). outfit: dict of region -> (srgb, rough, sheen, bump)"""
    o0, eyes = _load("GEO-body_%s_realistic" % kind)
    o = _bake(o0, level); o.name = name + "_body"
    me = o.data; V = np.array([v.co[:] for v in me.vertices]); s_ = height / (V[:, 2].max() - V[:, 2].min())
    V *= s_; V[:, 2] -= V[:, 2].min()
    J, H = _joints(V)
    if curl: V = _curl(V, J, H, curl)
    me.vertices.foreach_set("co", V.ravel()); me.update()
    for e in eyes:  # the eyes scale with the body and ride the head bone (set below)
        e.matrix_world = Matrix.Scale(s_, 4) @ e.matrix_world; e.location.z -= 0
    zmin0 = 0.0
    # armature
    ad = bpy.data.armatures.new(name + "_rig"); arm = bpy.data.objects.new(name + "_rig", ad); bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm; arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = {}
    for bn, h, t, par, con in BONES:
        b = ad.edit_bones.new(bn); b.head = Vector(J[h]); b.tail = Vector(J[t])
        if par: b.parent = eb[par]; b.use_connect = con
        b.roll = 0.0; eb[bn] = b
    bpy.ops.object.mode_set(mode="OBJECT")
    # regions -> materials (rest pose)
    oc = {"shirt": (lin((150, 140, 120)), 0.85, 0.4, 0.15), "trousers": (lin((60, 58, 56)), 0.8, 0.3, 0.12), "shoes": (lin((30, 22, 18)), 0.35, 0.0, 0.0),
          "skin": (lin((196, 150, 120)),), "hair": (lin((50, 38, 30)), 0.55, 0.3, 0.4)}
    oc.update(outfit or {})
    mats = {}
    for k, v in oc.items():
        mats[k] = _skin(name + "_skin", v[0]) if k == "skin" else _mat(name + "_" + k, v[0], *v[1:3], bump=v[3] if len(v) > 3 else 0.0, folds=0.35 if k in ("shirt", "trousers") else 0.0)
    order = ["shirt", "trousers", "shoes", "skin", "hair"]
    for k in order: me.materials.append(mats[k])
    wl, wr = J["wrist.L"], J["wrist.R"]; ul = (J["hand.L"] - wl); ur = (J["hand.R"] - wr)
    hc = J["head"]
    def handish(c):
        for w_, u_ in ((wl, ul), (wr, ur)):
            if np.dot(c - w_, u_) > -0.012 * H and np.linalg.norm(c - (w_ + u_ * 0.6)) < 0.095 * H: return True
        return False
    cols = np.zeros(len(me.polygons), dtype=int)
    for i, p in enumerate(me.polygons):
        c = np.array(p.center[:]); z = c[2] / H
        if handish(c): k = "skin"
        elif z > 0.905 and (c[1] > hc[1] - 0.005 * H or z > 0.95) and not (z < 0.93 and c[1] < hc[1] + 0.03 * H and abs(c[0]) > 0.045 * H): k = "hair"
        elif z > 0.83: k = "skin"
        elif z > (0.30 if coat else 0.49): k = "shirt"
        elif z > 0.05: k = "trousers"
        else: k = "shoes"
        cols[i] = order.index(k)
    me.polygons.foreach_set("material_index", cols)
    # cloth stands off the skin a little
    vg = o.vertex_groups.new(name="cloth")
    cl = [v.index for v in me.vertices if 0.02 * H < v.co.z < 0.83 * H and not handish(np.array(v.co[:]))]
    vg.add(cl, 1.0, "REPLACE")
    hv = o.vertex_groups.new(name="hairvg"); hv.add([v.index for v in me.vertices if v.co.z > 0.905 * H and (v.co.y > hc[1] - 0.005 * H or v.co.z > 0.95 * H)], 1.0, "REPLACE")
    # heat weights
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    # heat weighting fails on some meshes: then weight by distance to the bones
    n = len(me.vertices); wsum = np.zeros(n)
    for v in me.vertices:
        for g in v.groups:
            if o.vertex_groups[g.group].name not in ("cloth", "hairvg"): wsum[v.index] += g.weight
    if (wsum < 0.01).mean() > 0.01:
        _dist_weights(o, arm, V, H)
    # clothes hide the anatomy: smooth the clothed skin, then stand it off
    ls = o.modifiers.new("drape", "LAPLACIANSMOOTH"); ls.vertex_group = "cloth"; ls.iterations = 12; ls.lambda_factor = 1.2; ls.use_volume_preserve = True
    d = o.modifiers.new("cloth", "DISPLACE"); d.vertex_group = "cloth"; d.strength = (0.026 if coat else 0.016) * height / 1.75; d.mid_level = 0.0
    d2 = o.modifiers.new("hair", "DISPLACE"); d2.vertex_group = "hairvg"; d2.strength = 0.008; d2.mid_level = 0.0
    hb_ = arm.data.bones["head"]
    for e in eyes:
        e.parent = arm; e.parent_type = "BONE"; e.parent_bone = "head"; e.matrix_parent_inverse = (hb_.matrix_local @ Matrix.Translation((0, hb_.length, 0))).inverted()
        if not e.data.materials: e.data.materials.append(_mat("eyewhite", (0.6, 0.58, 0.55), 0.2))
    arm.hide_render = True
    extras = []
    if skirt:  # a gathered skirt hanging from the hips, its own mesh on the hips bone
        rgb, ln = skirt
        hz = J["hip.L"][2] + 0.05 * H; r0 = 0.105 * H * (1.0 if kind == "female" else 0.95); r1 = r0 * 1.45
        n = 64; rows = 12; Vs = []; Fs = []
        for j in range(rows + 1):
            t = j / rows; zz = hz - t * ln; rr = r0 + (r1 - r0) * t
            for i in range(n):
                a = 2 * math.pi * i / n; w = 1 + 0.04 * t * math.sin(a * 9)
                Vs.append((rr * w * math.cos(a), J["hips"][1] + rr * 0.8 * w * math.sin(a), zz))
                if j: Fs.append(((j - 1) * n + i, (j - 1) * n + (i + 1) % n, j * n + (i + 1) % n, j * n + i))
        sm = bpy.data.meshes.new(name + "_skirt"); sm.from_pydata(Vs, [], Fs); sm.update()
        for p in sm.polygons: p.use_smooth = True
        so = bpy.data.objects.new(name + "_skirt", sm); bpy.context.scene.collection.objects.link(so)
        so.data.materials.append(_mat(name + "_skirtm", rgb, 0.85, 0.5, 0.12))
        so.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        so.parent = arm; so.parent_type = "BONE"; so.parent_bone = "hips"
        so.matrix_parent_inverse = (arm.matrix_world @ arm.pose.bones["hips"].matrix @ Matrix.Translation((0, arm.data.bones["hips"].length, 0))).inverted() if False else (arm.matrix_world @ Matrix.Translation(arm.data.bones["hips"].tail_local)).inverted() @ Matrix.Identity(4)
        so.matrix_parent_inverse = Matrix.Identity(4)
        hb = arm.data.bones["hips"]
        so.matrix_parent_inverse = (hb.matrix_local @ Matrix.Translation((0, hb.length, 0))).inverted()
        extras.append(so)
    if hat:  # a flat cap or a felt hat on the head bone
        style, rgb = hat
        hb = arm.data.bones["head"]; top = J["top"]; hr = 0.05 * H
        if style == "cap":
            bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1, location=(0, 0, 0)); c = bpy.context.active_object
            c.scale = (hr * 1.0, hr * 1.15, hr * 0.38); c.location = (0, top[1] + 0.004 * H, top[2] - 0.03 * H)
            bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1, depth=0.004, location=(0, top[1] - hr * 0.95, top[2] - 0.045 * H)); br = bpy.context.active_object
            br.scale = (hr * 0.75, hr * 0.42, 1); br.rotation_euler = (math.radians(-12), 0, 0); parts = [c, br]
        else:
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=hr * 1.9, depth=0.006, location=(0, top[1], top[2] - 0.045 * H)); br = bpy.context.active_object
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=hr * 1.02, depth=0.075 * H, location=(0, top[1], top[2] - 0.01 * H)); cr = bpy.context.active_object
            parts = [br, cr]
        hm = _mat(name + "_hat", rgb, 0.95, 0.6, 0.15)
        for p_ in parts:
            p_.data.materials.append(hm); bpy.ops.object.shade_smooth() if False else None
            for pl in p_.data.polygons: pl.use_smooth = True
            mw = p_.matrix_world.copy(); p_.parent = arm; p_.parent_type = "BONE"; p_.parent_bone = "head"
            p_.matrix_parent_inverse = (hb.matrix_local @ Matrix.Translation((0, hb.length, 0))).inverted()
            extras.append(p_)
    if bun:
        hb = arm.data.bones["head"]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.045 * H / 1.0 * 0.6, location=(0, J["head"][1] + 0.06 * H, J["head"][2] + 0.05 * H)); b_ = bpy.context.active_object
        b_.data.materials.append(mats["hair"])
        for pl in b_.data.polygons: pl.use_smooth = True
        b_.parent = arm; b_.parent_type = "BONE"; b_.parent_bone = "head"; b_.matrix_parent_inverse = (hb.matrix_local @ Matrix.Translation((0, hb.length, 0))).inverted(); extras.append(b_)
    arm["H"] = H
    return arm, o, extras

def pose(arm, dirs, frame=None, root=None, root_rot=None):
    """aim bones at directions in the figure's own frame (x right of the figure is -x... use figure axes: +x its left, -y its front, +z up).
    dirs: bone -> (x, y, z) direction, applied parent-first; root: hips location offset; root_rot: (rx, ry, rz) degrees for the hips."""
    pb = arm.pose.bones
    for b in pb: b.rotation_mode = "QUATERNION"
    if root is not None: pb["hips"].location = Vector(root)
    if root_rot is not None:
        pb["hips"].rotation_quaternion = mathutils.Euler([math.radians(a) for a in root_rot]).to_quaternion()
    bpy.context.view_layer.update()
    for bn, _, _, _, _ in BONES:
        if bn not in dirs: continue
        b = pb[bn]; bpy.context.view_layer.update()
        cur = (b.matrix.to_3x3() @ Vector((0, 1, 0))).normalized()
        tgt = Vector(dirs[bn]).normalized()
        q = cur.rotation_difference(tgt)
        M = b.matrix.copy(); R = q.to_matrix().to_4x4()
        loc = M.translation.copy(); M.translation = (0, 0, 0); M = R @ M; M.translation = loc
        b.matrix = M
    bpy.context.view_layer.update()
    if frame is not None:
        for b in pb:
            b.keyframe_insert("rotation_quaternion", frame=frame); b.keyframe_insert("location", frame=frame)

def rest(arm):
    for b in arm.pose.bones:
        b.rotation_mode = "QUATERNION"; b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
    bpy.context.view_layer.update()
