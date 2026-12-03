"""Outdoor environments for the RIVON weekly series: Polish gardens, yards and allotments around the (unchanged) pergola.
Everything is modelled here or comes from Poly Haven (CC0 scanned plants/props, fetched at build time into ./ph, see ph_assets.txt).
No photo panoramas: the sky is the series' procedural sky, the horizon is hidden by modelled trees and haze.
Kinds:  ogrod (lawn garden, flower bed, hedge, trees) · podworko (house wall + terrace, gravel, fence) · dzialka (allotment: beds,
raised boxes, chain-link fence, small wooden shed).  build(kind, seed) -> dict.  The pergola stands at the origin on its paving pad
(x +-1.92, y +-3.17), the kit lies on the ground at x 2.9..5.8 (keep clear), cameras mostly look from -y / +x."""
import math, glob, os
from pathlib import Path
import numpy as np
import bpy, mathutils
from mathutils import Vector, Matrix
import film_lib as FL

HERE = Path(__file__).resolve().parent
PH = Path(os.environ.get("RIVON_PH", HERE / "ph"))
GROUND_Z = -0.25
KEEP = [(-2.3, 2.3, -3.6, 3.6), (2.6, 6.3, -3.6, 3.2)]            # pad + kit area: nothing grows/stands there
_lib = {}


CAMS = []                                                            # camera positions of the episode: keep 1.3 m clear


def _clear(x, y, extra=0.0):
    if any((x - cx) ** 2 + (y - cy) ** 2 < 1.7 for cx, cy in CAMS): return False
    return not any(a - extra <= x <= b + extra and c - extra <= y <= d + extra for a, b, c, d in KEEP)


# ------------------------------------------------------------------------------------------------ Poly Haven assets
def _import(name):
    if name in _lib: return _lib[name]
    g = glob.glob(str(PH / name / "*.gltf"))
    if not g: raise FileNotFoundError(f"Poly Haven asset {name} missing in {PH}")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=g[0])
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    lib = FL.collection("PH_LIBRARY")
    meshes = []
    for o in new:
        if o.type == "MESH":
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
            o.data.transform(mw); o.matrix_world = Matrix.Identity(4)       # bake transforms into the mesh
            meshes.append(o)
    for o in new:
        if o.type != "MESH": bpy.data.objects.remove(o, do_unlink=True)
    for o in meshes:
        FL.link(o, lib)
    _lib[name] = meshes
    return meshes


def variants(name):
    """each mesh of a multi-variant asset sheet becomes its own variant, origin moved to its bottom centre"""
    key = name + "#v"
    if key in _lib: return _lib[key]
    out = []
    for o in _import(name):
        v = np.array([p.co[:] for p in o.data.vertices])
        lo, hi = v.min(0), v.max(0); c = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0.0))     # scans stand on z = 0
        me = o.data.copy(); me.transform(Matrix.Translation(-c)); out.append(me)
    _lib[key] = out
    return out


def group(name):
    """whole asset as one unit (furniture sets, fence kits): a hidden collection, origin at bottom centre"""
    key = name + "#g"
    if key in _lib: return _lib[key]
    obs = _import(name)
    v = np.vstack([np.array([p.co[:] for p in o.data.vertices]) for o in obs])
    lo, hi = v.min(0), v.max(0); c = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0.0))
    col = bpy.data.collections.new("G_" + name)
    for o in obs:
        d = bpy.data.objects.new(o.name + "_g", o.data); d.location = -c; col.objects.link(d)
    _lib[key] = (col, hi - lo)
    return _lib[key]


def put_mesh(me, coll, loc, rot=0.0, s=1.0, name="inst"):
    ob = bpy.data.objects.new(name, me); ob.location = loc; ob.rotation_euler = (0, 0, rot); ob.scale = (s, s, s)
    coll.objects.link(ob); return ob


def put_group(name, coll, loc, rot=0.0, s=1.0):
    col, _ = group(name)
    e = bpy.data.objects.new("I_" + name, None); e.instance_type = "COLLECTION"; e.instance_collection = col
    e.location = loc; e.rotation_euler = (0, 0, rot); e.scale = (s, s, s); coll.objects.link(e); return e


# ------------------------------------------------------------------------------------------------ materials
def tex_mat(name, base, scale=1.0, tint=None, haze=None, rough_mul=1.0):
    """Poly Haven texture set ph/tex/<base>_{diff,rough,nor}.jpg, object-space box mapping, optional distance haze"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N["Principled BSDF"]; out = N["Material Output"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    L(tc.outputs["Object"], mp.inputs[0])
    def img(suffix, cs):
        p = PH / "tex" / f"{base}_{suffix}.jpg"
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(p), check_existing=True)
        t.image.colorspace_settings.name = cs; t.projection = "BOX"; t.projection_blend = 0.25; L(mp.outputs[0], t.inputs[0]); return t
    d = img("diff", "sRGB"); col = d.outputs[0]
    if tint:
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
        mx.inputs[7].default_value = tint + (1,); L(col, mx.inputs[6]); col = mx.outputs[2]
    L(col, b.inputs["Base Color"])
    r = img("rough", "Non-Color")
    if rough_mul != 1.0:
        mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = rough_mul; L(r.outputs[0], mm.inputs[0]); L(mm.outputs[0], b.inputs["Roughness"])
    else:
        L(r.outputs[0], b.inputs["Roughness"])
    n = img("nor", "Non-Color"); nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.8
    L(n.outputs[0], nm.inputs["Color"]); L(nm.outputs[0], b.inputs["Normal"])
    if haze is not None:                                     # far ground melts into the sky horizon (no hard horizon line)
        cd = N.new("ShaderNodeCameraData"); mr = N.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 45.0; mr.inputs["From Max"].default_value = 160.0
        L(cd.outputs["View Distance"], mr.inputs["Value"])
        em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = haze + (1,)
        lp = N.new("ShaderNodeLightPath"); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"
        L(mr.outputs["Result"], mu.inputs[0]); L(lp.outputs["Is Camera Ray"], mu.inputs[1])
        ms = N.new("ShaderNodeMixShader"); L(mu.outputs[0], ms.inputs[0]); L(b.outputs[0], ms.inputs[1]); L(em.outputs[0], ms.inputs[2])
        L(ms.outputs[0], out.inputs["Surface"])
    return m


def _overlay(m, color, k):
    """replace the scanned albedo by a clean colour with the scan as a soft overlay (keeps texture, fixes dirt / tone)"""
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N["Principled BSDF"]
    diff = [n for n in N if n.type == "TEX_IMAGE" and "diff" in n.image.name][0]
    ov = N.new("ShaderNodeMix"); ov.data_type = "RGBA"; ov.blend_type = "OVERLAY"; ov.inputs[0].default_value = k
    ov.inputs[6].default_value = color + (1,); L(diff.outputs[0], ov.inputs[7]); L(ov.outputs[2], b.inputs["Base Color"])


def lawn_mat(haze):
    """mown lawn seen from above: green colour field (large patches, fine variation, a few dry spots) + scanned grass normals"""
    m = tex_mat("lawn", "leafy_grass", 0.5, haze=haze)
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N["Principled BSDF"]; tc = N["Texture Coordinate"]
    n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 0.12; n1.inputs["Detail"].default_value = 5.0
    n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 9.0; n2.inputs["Detail"].default_value = 6.0
    for n in (n1, n2): L(tc.outputs["Object"], n.inputs["Vector"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "FLOAT"; mx.inputs[0].default_value = 0.35; L(n1.outputs["Fac"], mx.inputs[2]); L(n2.outputs["Fac"], mx.inputs[3])
    cr = N.new("ShaderNodeValToRGB"); E = cr.color_ramp.elements
    E[0].position = 0.28; E[0].color = (0.030, 0.085, 0.012, 1); E[1].position = 0.74; E[1].color = (0.105, 0.215, 0.030, 1)
    x = cr.color_ramp.elements.new(0.52); x.color = (0.060, 0.150, 0.020, 1)
    L(mx.outputs[0], cr.inputs[0])
    diff = [n for n in N if n.type == "TEX_IMAGE" and "diff" in n.image.name][0]
    ov = N.new("ShaderNodeMix"); ov.data_type = "RGBA"; ov.blend_type = "OVERLAY"; ov.inputs[0].default_value = 0.35
    L(cr.outputs[0], ov.inputs[6]); L(diff.outputs[0], ov.inputs[7]); L(ov.outputs[2], b.inputs["Base Color"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    return m


def blade_mat():
    m = bpy.data.materials.get("blade")
    if m: return m
    m = bpy.data.materials.new("blade"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sp.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.5; nz.inputs["Detail"].default_value = 3.0; L(tc.outputs["Object"], nz.inputs[0])
    h = N.new("ShaderNodeMapRange"); h.inputs[1].default_value = GROUND_Z; h.inputs[2].default_value = GROUND_Z + 0.12; L(sp.outputs["Z"], h.inputs[0])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.020, 0.070, 0.008, 1); cr.color_ramp.elements[1].color = (0.17, 0.36, 0.045, 1)
    ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; L(h.outputs[0], ad.inputs[0]); L(nz.outputs["Fac"], ad.inputs[1])
    sc = N.new("ShaderNodeMath"); sc.operation = "MULTIPLY"; sc.inputs[1].default_value = 0.6; L(ad.outputs[0], sc.inputs[0])
    L(sc.outputs[0], cr.inputs[0]); L(cr.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.55
    b.inputs["Transmission Weight"].default_value = 0.0
    return m


def plank_mat(name, color, rough=0.7):
    """painted / stained planks for fences and the shed: pine shader re-tinted"""
    m = bpy.data.materials["pine_planed"].copy(); m.name = name
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
    mx.inputs[7].default_value = color + (1,); L(src, mx.inputs[6]); L(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = 0.0
    return m


# ------------------------------------------------------------------------------------------------ pieces
def scatter_grass(coll, rng, r0=2.0, r1=17.0, n=4200, cx=0.0, cy=0.0, avoid=()):
    """real lawn in the foreground: single-triangle blades (dense near the pergola, thinner further out), plus a few
    dandelions / taller tufts along the edges - a lived-in Polish lawn, not a carpet"""
    def ok(x, y):
        return _clear(x, y, 0.02) and not any(a0 <= x <= b0 and c0 <= y <= d0 for a0, b0, c0, d0 in avoid)
    pts = []
    for rr0, rr1, dens in ((r0, 9.0, 380.0), (9.0, r1, 120.0)):
        area = math.pi * (rr1 ** 2 - rr0 ** 2); m = int(area * dens)
        r = np.sqrt(rng.uniform(rr0 ** 2, rr1 ** 2, m)); a = rng.uniform(0, 2 * math.pi, m)
        P = np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1)
        keep = np.ones(m, bool)
        for (x0, x1, y0, y1) in KEEP + list(avoid):
            keep &= ~((P[:, 0] > x0 - 0.02) & (P[:, 0] < x1 + 0.02) & (P[:, 1] > y0 - 0.02) & (P[:, 1] < y1 + 0.02))
        for (qx, qy) in CAMS:
            keep &= (P[:, 0] - qx) ** 2 + (P[:, 1] - qy) ** 2 > 1.0
        pts.append(P[keep])
    pts = np.vstack(pts); m = len(pts)
    h = rng.uniform(0.045, 0.12, m); a = rng.uniform(0, 2 * math.pi, m); la = rng.uniform(0, 2 * math.pi, m); lean = rng.uniform(0.1, 0.7, m) * h
    w = 0.0055; V = np.zeros((m, 3, 3))
    V[:, 0, 0] = pts[:, 0] - w * np.sin(a); V[:, 0, 1] = pts[:, 1] + w * np.cos(a)
    V[:, 1, 0] = pts[:, 0] + w * np.sin(a); V[:, 1, 1] = pts[:, 1] - w * np.cos(a)
    V[:, 2, 0] = pts[:, 0] + lean * np.cos(la); V[:, 2, 1] = pts[:, 1] + lean * np.sin(la); V[:, 2, 2] = h
    V[:, :, 2] += GROUND_Z
    me = FL.mesh_from_arrays("grass_blades", V.reshape(-1, 3), np.arange(3 * m).reshape(m, 3), False); me.materials.append(blade_mat())
    ob = bpy.data.objects.new("grass_blades", me); coll.objects.link(ob)
    flowers = variants("dandelion_01") + variants("celandine_01"); tufts = variants("grass_medium_01")
    k = 0
    while k < n // 12:
        r = math.sqrt(rng.uniform(r0 * r0, r1 * r1)); a_ = rng.uniform(0, 2 * math.pi)
        x, y = cx + r * math.cos(a_), cy + r * math.sin(a_)
        if not ok(x, y): continue
        me = flowers[rng.integers(len(flowers))] if rng.random() < 0.6 else tufts[rng.integers(len(tufts))]
        put_mesh(me, coll, (x, y, GROUND_Z), rng.uniform(0, 2 * math.pi), rng.uniform(0.7, 1.1), "tuft"); k += 1


def tree_ring(coll, rng, n=26, r0=24.0, r1=58.0, gap=None):
    tree = variants("tree_small_02")[0]; firs = variants("fir_sapling_medium")
    for i in range(n):
        a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / n
        if gap and abs(((a - gap[0] + math.pi) % (2 * math.pi)) - math.pi) < gap[1]: continue
        r = rng.uniform(r0, r1); x, y = r * math.cos(a), r * math.sin(a)
        if rng.random() < 0.35 and r > 34: put_mesh(tree, coll, (x, y, GROUND_Z), rng.uniform(0, 6.3), rng.uniform(1.8, 2.6), "tree")
        else: put_mesh(firs[rng.integers(len(firs))], coll, (x, y, GROUND_Z), rng.uniform(0, 6.3), rng.uniform(0.9, 1.4), "fir")


def shrub(coll, rng, x, y, s=1.0):
    if not _clear(x, y): return
    vs = variants("shrub_02") + variants("shrub_03")
    me = vs[rng.integers(len(vs))]; put_mesh(me, coll, (x, y, GROUND_Z), rng.uniform(0, 6.3), s * rng.uniform(0.8, 1.2), "shrub")


def slat_fence(coll, mat, x0, y0, x1, y1, h=1.6, post_mat=None):
    """modern horizontal-slat wooden fence on square posts (very common on Polish plots)"""
    L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); n = max(1, int(L / 2.4))
    ca, sa = math.cos(a), math.sin(a)
    for i in range(n + 1):
        t = i * L / n; FL.box("fpost", (0.09, 0.09, h + 0.05), (x0 + ca * t, y0 + sa * t, GROUND_Z + (h + 0.05) / 2), post_mat or mat, coll, a, 0.004)
    for j in range(int(h / 0.12)):
        z = GROUND_Z + 0.08 + j * 0.12 + 0.045
        FL.box("fslat", (L, 0.02, 0.095), ((x0 + x1) / 2 + sa * 0.055, (y0 + y1) / 2 - ca * 0.055, z), mat, coll, a, 0.002)


_PANEL = {}


def panel_mesh(color):
    """2.5 x 1.53 m welded wire panel (panel ogrodzeniowy 3D): 5 mm verticals every 5 cm, double horizontals, V-bends"""
    if color in _PANEL: return _PANEL[color]
    V, F = [], []
    def bx(c, s):
        hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2; o = len(V)
        V.extend([[c[0] + sx * hx, c[1] + sy * hy, c[2] + sz * hz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])
        F.extend([[o + i for i in f] for f in ([0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3])])
    W, H = 2.5, 1.53
    for i in range(51):
        x = -W / 2 + i * W / 50
        bx((x, 0.0, H * 0.5), (0.005, 0.005, H))
        for zb in (0.35, 1.05):                                                      # V-bend (stiffening) - small step out
            bx((x, 0.012, zb), (0.005, 0.024, 0.06))
    for z in (0.02, 0.33, 0.37, 0.75, 1.03, 1.07, 1.51):
        bx((0.0, 0.0 if z not in (0.33, 0.37, 1.03, 1.07) else 0.024, z), (W, 0.005, 0.005))
    me = FL.mesh_from_arrays("panel_mesh", np.array(V), F); me.materials.append(FL.simple("panel_" + str(color), color + (1,), 0.45, 0.3))
    _PANEL[color] = me; return me


def chainlink(coll, x0, y0, x1, y1, color=(0.025, 0.06, 0.035)):
    """panel fence on 60x40 posts (the typical fence of Polish allotments): green or anthracite"""
    L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); n = max(1, round(L / 2.55))
    me = panel_mesh(color); post = FL.simple("panel_post", color + (1,), 0.4, 0.3)
    ca, sa = math.cos(a), math.sin(a)
    for i in range(n):
        t = (i + 0.5) * L / n
        put_mesh(me, coll, (x0 + ca * t, y0 + sa * t, GROUND_Z + 0.05), a, 1.0, "panel")
    for i in range(n + 1):
        t = i * L / n
        FL.box("panel_post", (0.06, 0.04, 1.75), (x0 + ca * t, y0 + sa * t, GROUND_Z + 0.85), post, coll, a, 0.003)


def house(coll, rng, cx, cy, w=11.0, d=8.5, h=6.2, rot=0.0, plaster=(0.84, 0.82, 0.77)):
    """Polish single-family house wall: rough white plaster, dark window frames, grey tiled gable roof, plinth."""
    wall = tex_mat("plaster", "white_plaster_rough_01", 0.9)
    _overlay(wall, plaster, 0.30)
    roofm = tex_mat("rooftiles", "grey_roof_tiles", 0.5)
    frame = FL.simple("window_frame_anthracite", (0.03, 0.033, 0.036, 1), 0.4)
    glass = FL.simple("window_glass", (0.02, 0.025, 0.03, 1), 0.03, 0.0, 1.0)
    plinth = FL.simple("plinth_graphite", (0.08, 0.08, 0.085, 1), 0.8)
    c, s = math.cos(rot), math.sin(rot)
    def P(x, y, z): return (cx + x * c - y * s, cy + x * s + y * c, z)
    FL.box("house", (w, d, h), P(0, 0, GROUND_Z + h / 2), wall, coll, rot, 0.01)
    FL.box("plinth", (w + 0.04, d + 0.04, 0.45), P(0, 0, GROUND_Z + 0.22), plinth, coll, rot, 0.004)
    # windows / terrace door on the facade facing the pergola (local -y)
    for x, z0, ww, hh in ((-3.6, 0.95, 1.5, 1.5), (3.6, 0.95, 1.5, 1.5), (0.0, 0.15, 2.4, 2.25), (-3.6, 3.65, 1.3, 1.3), (0.0, 3.65, 1.3, 1.3), (3.6, 3.65, 1.3, 1.3)):
        zc = GROUND_Z + z0 + hh / 2
        FL.box("win_frame", (ww, 0.12, hh), P(x, -d / 2 + 0.02, zc), frame, coll, rot, 0.006)
        FL.box("win_glass", (ww - 0.14, 0.12, hh - 0.14), P(x, -d / 2 + 0.005, zc), glass, coll, rot, 0.0)
        if ww > 2: FL.box("mullion", (0.06, 0.13, hh), P(x, -d / 2 + 0.0, zc), frame, coll, rot, 0.0)
        FL.box("sill", (ww + 0.1, 0.2, 0.04), P(x, -d / 2 - 0.06, GROUND_Z + z0 - 0.02), frame, coll, rot, 0.003)
    # gable roof (ridge along x), 40 deg, overhang
    pitch = math.radians(38); half = d / 2 + 0.45; rh = math.tan(pitch) * (d / 2)
    for sgn in (-1, 1):
        L = half / math.cos(pitch)
        o = FL.box("roof", (w + 0.9, L, 0.12), P(0, sgn * half / 2, GROUND_Z + h + rh / 2 + 0.02), roofm, coll, rot, 0.01)
        o.rotation_euler = (-sgn * pitch, 0, rot)
    for sgn in (-1, 1):                                                     # gable triangles
        v = [(sgn * w / 2, -d / 2, 0), (sgn * w / 2, d / 2, 0), (sgn * w / 2, 0, rh)]
        me = FL.mesh_from_arrays("gable", np.array(v), [[0, 1, 2]]); me.materials.append(wall)
        ob = bpy.data.objects.new("gable", me); ob.location = (cx, cy, GROUND_Z + h); ob.rotation_euler = (0, 0, rot); coll.objects.link(ob)


def shed(coll, rng, cx, cy, rot=0.0):
    """small wooden allotment shed (altanka działkowa): vertical boards, door, window, tar-paper mono-pitch roof"""
    boards = plank_mat("shed_boards", (0.55, 0.42, 0.32), 0.75)
    trim = plank_mat("shed_trim", (0.9, 0.9, 0.88), 0.6)
    tar = FL.simple("tar_paper", (0.03, 0.03, 0.032, 1), 0.85)
    glass = FL.simple("shed_glass", (0.02, 0.025, 0.03, 1), 0.05, 0.0, 1.0)
    w, d, h = 2.6, 2.0, 2.2
    c, s = math.cos(rot), math.sin(rot)
    def P(x, y, z): return (cx + x * c - y * s, cy + x * s + y * c, z)
    for i in range(int(w / 0.14)):
        x = -w / 2 + 0.07 + i * 0.14
        FL.box("board", (0.13, 0.025, h), P(x, -d / 2, GROUND_Z + h / 2), boards, coll, rot, 0.003)
    FL.box("shed_body", (w - 0.05, d - 0.05, h - 0.02), P(0, 0, GROUND_Z + h / 2), boards, coll, rot, 0.005)
    FL.box("door", (0.85, 0.04, 1.9), P(0.6, -d / 2 - 0.02, GROUND_Z + 0.97), trim, coll, rot, 0.006)
    FL.box("win", (0.6, 0.04, 0.5), P(-0.6, -d / 2 - 0.02, GROUND_Z + 1.45), trim, coll, rot, 0.004)
    FL.box("win_g", (0.5, 0.05, 0.4), P(-0.6, -d / 2 - 0.025, GROUND_Z + 1.45), glass, coll, rot, 0.0)
    o = FL.box("shed_roof", (w + 0.4, d + 0.5, 0.06), P(0, 0, GROUND_Z + h + 0.12), tar, coll, rot, 0.006); o.rotation_euler = (math.radians(7), 0, rot)


def bed(coll, rng, cx, cy, L=3.2, W=1.1, rot=0.0, soil=None, raised=True):
    """vegetable bed: soil, plank border (raised) and rows of young plants"""
    border = plank_mat("bed_boards", (0.6, 0.5, 0.4), 0.8)
    c, s = math.cos(rot), math.sin(rot)
    def P(x, y, z): return (cx + x * c - y * s, cy + x * s + y * c, z)
    hz = 0.28 if raised else 0.04
    FL.box("soil", (L, W, hz), P(0, 0, GROUND_Z + hz / 2), soil, coll, rot, 0.01)
    if raised:
        for sx, sy, lx, ly in ((0, -W / 2, L + 0.05, 0.04), (0, W / 2, L + 0.05, 0.04), (-L / 2, 0, 0.04, W), (L / 2, 0, 0.04, W)):
            FL.box("bedb", (lx, ly, hz + 0.04), P(sx, sy, GROUND_Z + (hz + 0.04) / 2), border, coll, rot, 0.003)
    plants = variants("shrub_03") + variants("grass_medium_02")
    for row in (-W / 4, W / 4):
        for k in range(int(L / 0.32)):
            x = -L / 2 + 0.18 + k * 0.32 + rng.uniform(-0.04, 0.04)
            me = plants[rng.integers(len(plants))]
            put_mesh(me, coll, P(x, row + rng.uniform(-0.03, 0.03), GROUND_Z + hz), rng.uniform(0, 6.3), rng.uniform(0.45, 0.7), "veg")


# ------------------------------------------------------------------------------------------------ kinds
def build(kind, seed, haze=(0.80, 0.86, 0.95), cams=()):
    rng = np.random.default_rng(seed)
    CAMS[:] = [(c[0], c[1]) for c in cams]
    coll = FL.collection("GARDEN")
    lib = FL.collection("PH_LIBRARY")
    lc = bpy.context.view_layer.layer_collection.children.get("PH_LIBRARY")
    ground = bpy.data.objects.new("ground", FL.mesh_from_arrays("ground", np.array([[-300, -300, 0], [300, -300, 0], [300, 300, 0], [-300, 300, 0]]), [[0, 1, 2, 3]]))
    ground.location = (0, 0, GROUND_Z); coll.objects.link(ground); ground.data.materials.append(lawn_mat(haze))
    flip = 1 if rng.random() < 0.5 else -1                    # mirror the layout left/right
    if kind == "ogrod":
        fence = plank_mat("fence_graphite", (0.12, 0.11, 0.10), 0.7)
        slat_fence(coll, fence, -13, 11, 13, 11, 1.7); slat_fence(coll, fence, 13 * flip, -12, 13 * flip, 11, 1.7)
        soil = tex_mat("bark_mulch", "wood_chip_path", 0.8)
        FL.box("flowerbed", (24, 2.2, 0.06), (0, 9.7, GROUND_Z + 0.03), soil, coll, 0.0, 0.02)
        for i in range(16): shrub(coll, rng, -11.5 + i * 1.5 + rng.uniform(-0.3, 0.3), 9.6 + rng.uniform(-0.5, 0.5), 1.0)
        for i in range(10): shrub(coll, rng, 11.8 * flip + rng.uniform(-0.4, 0.4), -10 + i * 2.0, 0.9)
        firs = variants("fir_sapling_medium")
        for i in range(9): put_mesh(firs[i % len(firs)], coll, (-12 + i * 3.0, 12.2, GROUND_Z), rng.uniform(0, 6.3), rng.uniform(0.5, 0.7), "thuja")
        put_mesh(firs[1], coll, (-8.0 * flip, 6.5, GROUND_Z), 1.0, 0.75, "spruce")
        put_group("painted_wooden_bench", coll, (-6.5 * flip, 8.0, GROUND_Z), math.pi, 1.0)
        put_group("garden_gnome", coll, (-4.2 * flip, 8.6, GROUND_Z), math.pi + 0.4, 1.0)
        for i in range(3): put_group("planter_pot_clay", coll, (2.6 * flip + i * 0.35, 4.2, GROUND_Z), rng.uniform(0, 6), rng.uniform(1.2, 1.8))
        avoid = [(-13, 13, 8.4, 12.5)]
        scatter_grass(coll, rng, 2.0, 15.0, 4200, avoid=avoid)
        tree_ring(coll, rng, 24, 22, 55)
    elif kind == "podworko":
        house(coll, rng, 0.0, 9.6, 12.0, 8.0, 6.2, 0.0)
        grav = tex_mat("gravel", "gravel_floor_02", 0.7)
        FL.box("gravel_strip", (12.4, 1.2, 0.05), (0, 5.0, GROUND_Z + 0.025), grav, coll, 0.0, 0.01)
        paving = tex_mat("drive_paving", "rectangular_paving", 0.35)
        FL.box("drive", (4.2, 14, 0.04), (7.0 * flip, -2.0, GROUND_Z + 0.02), paving, coll, 0.0, 0.01)
        fence = plank_mat("fence_wood", (0.55, 0.38, 0.25), 0.7)
        slat_fence(coll, fence, -10.5 * flip, -12, -10.5 * flip, 6, 1.6)
        for i in range(6): shrub(coll, rng, -5.5 + i * 2.2, 5.0 + rng.uniform(-0.2, 0.2), 0.75)
        for i in range(4): put_group("potted_plant_01", coll, (2.4 * flip, -3.0 + i * 0.9, GROUND_Z), rng.uniform(0, 6.3), rng.uniform(0.7, 0.95))
        put_mesh(variants("fir_sapling_medium")[0], coll, (-8.0 * flip, -4.0, GROUND_Z), 2.0, 0.8, "spruce")
        put_group("watering_can_metal_01", coll, (-3.2 * flip, 4.4, GROUND_Z), 0.7, 1.0)
        scatter_grass(coll, rng, 2.0, 14.0, 3000, avoid=[(-6.5, 6.5, 4.3, 14), (5.0 * flip - 2.3, 5.0 * flip + 11, -9, 5.5)])
        tree_ring(coll, rng, 22, 22, 55, gap=(math.pi / 2, 0.35))
    elif kind == "dzialka":
        soil = tex_mat("soil", "farm_soil", 0.6)
        chainlink(coll, -11, 10.5, 11, 10.5); chainlink(coll, -11 * flip, -11, -11 * flip, 10.5); chainlink(coll, 11 * flip, -11, 11 * flip, 10.5)
        shed(coll, rng, 7.0 * flip, 7.2, math.pi + 0.15 * flip)
        for i, x in enumerate((-8.0, -4.6, -1.2)):
            bed(coll, rng, x * flip, 7.0, 3.0, 1.1, math.pi / 2, soil, raised=i != 1)
        for i in range(2): put_group("planter_box_01", coll, (-3.0 * flip + i * 1.1, 4.4, GROUND_Z), 0.0, 1.0)
        put_group("wicker_basket_01", coll, (-2.2 * flip, 3.9, GROUND_Z), 0.4, 1.0)
        put_group("rusted_spade_01", coll, (5.6 * flip, 5.9, GROUND_Z), 0.2, 1.0)
        put_group("watering_can_metal_01", coll, (4.6 * flip, 5.6, GROUND_Z), 1.1, 1.0)
        put_group("stone_fire_pit", coll, (-6.2 * flip, -6.0, GROUND_Z), 0.0, 1.0)
        for i in range(7): shrub(coll, rng, -10.2 * flip, -9 + i * 2.6, 0.9)
        scatter_grass(coll, rng, 2.0, 14.0, 3600, avoid=[(-9.8, -0.4, 6.2, 7.8) if flip > 0 else (0.4, 9.8, 6.2, 7.8), (4.8 * flip - 2, 4.8 * flip + 3.5, 5.6, 8.8)])
        tree_ring(coll, rng, 26, 20, 52)
    lc_ = bpy.context.view_layer.layer_collection.children.get("PH_LIBRARY")
    if lc_ is not None: lc_.exclude = True
    return dict(kind=kind, flip=flip)
