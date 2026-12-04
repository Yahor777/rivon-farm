"""RIVON weekly series engine (MBD-style product CGI) - built on the owner-approved 'Zestaw pergoli' scene.
One fixed, validated assembly (exact STEP meshes, layout.json: 0 collisions, wood screws with sharp tips, Trojak beams filling
the upper socket, Mocowanie belek 2 on the INNER beam faces) and an "assembly clock" (frames 0..960 of the original schedule).
Every episode is a JSON spec: a cut of shots, each mapping film frames to a window of that clock, with its own camera move,
plus a look (sky, sun, paving, timber tone), an optional exploded-view finale and the slatted roof (lamele).
Metal parts only ever move rigidly; nothing is scaled or edited.
Usage (Blender 5.2):  blender -b -P render_weekly.py -- --spec spec.json --frames 0,10 --w 540 --h 960 --spp 32 --out DIR
"""
import sys, math, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "rivon_film"))
import bpy, mathutils
from mathutils import Matrix, Vector, Quaternion
import film_lib as FL

FPS = 30
LIFT, JOIN = 0.25, 0.8
MBLUR = True
ROOF_Z = 2.598
ROOF_X, ROOF_Y = 1.86, 3.16
PAD_TOP, FLOOR_Z = -0.10, -0.25
POSTS = {1: (-1.70, -2.95), 2: (1.70, -2.95), 3: (1.70, 2.95), 4: (-1.70, 2.95)}
LAM0, LAM_STEP, LAM_DUR = 752, 3.6, 16          # slatted roof: clock frame of the first slat, stagger, fall time

LOOKS = {
    # bright daytime only (owner: never dim / evening).  sky ramp: horizon, mid, zenith; clouds: coverage ramp; sun: el, rel-az, W/m2, colour
    "blekit":   dict(sky=((0.80, 0.86, 0.95), (0.55, 0.68, 0.88), (0.10, 0.27, 0.66)), cov=(0.50, 0.64), cloud_off=(0.05, 0.08), sun=(30, 40, 7.0, (1.0, 0.95, 0.86)), exp=0.25),
    "cumulus":  dict(sky=((0.84, 0.88, 0.95), (0.60, 0.71, 0.88), (0.14, 0.31, 0.66)), cov=(0.43, 0.58), cloud_off=(0.31, -0.12), sun=(38, -35, 7.4, (1.0, 0.96, 0.90)), exp=0.22),
    "zlota":    dict(sky=((0.96, 0.84, 0.68), (0.66, 0.70, 0.84), (0.16, 0.30, 0.62)), cov=(0.53, 0.68), cloud_off=(-0.21, 0.17), sun=(17, 55, 6.4, (1.0, 0.80, 0.58)), exp=0.30),
    "poranek":  dict(sky=((0.88, 0.90, 0.94), (0.62, 0.74, 0.90), (0.20, 0.38, 0.72)), cov=(0.56, 0.70), cloud_off=(0.47, 0.33), sun=(24, -60, 6.8, (1.0, 0.91, 0.80)), exp=0.28),
}
V2 = False                     # set by build() from spec["v"] == 2
V2L = dict(sky_cam=0.16, sky_fill=0.13, cloud=1.25, sun=7.0, sun_col=(1.0, 0.87, 0.72), exp=0.30, look="AgX - Punchy", wb=6900.0)
import os as _os
if _os.environ.get("RIVON_V2L"): V2L.update(json.loads(_os.environ["RIVON_V2L"]))      # tuning only


def v2_el(el):
    """v2: no low raking sun (it put the faces we look at into shade) - 34..50 deg, still with clear shadows"""
    return max(34.0, min(50.0, el + 12.0))


PADS = ("kostka", "granit", "deska", "beton")
WOODS = ("modrzew", "sosna", "termo")


def clamp01(x): return max(0.0, min(1.0, x))
def e_io(u): u = clamp01(u); return u * u * (3 - 2 * u)
def e_seat(u): u = clamp01(u); return 1 - (1 - u) ** 2.4
def e_out(u): u = clamp01(u); return 1 - (1 - u) ** 3


# ------------------------------------------------------------------------------------------------ shots
# spec["shots"]: [name, f0, f1, clock0, clock1, [[u, loc, target, lens, fstop|null], ...], orbit_deg]
def shot_of(S, f):
    for sh in S["shots"]:
        if sh[1] <= f < sh[2]:
            return sh, (f - sh[1]) / (sh[2] - sh[1])
    sh = S["shots"][-1]
    return sh, 1.0


def clock(S, f):
    sh, u = shot_of(S, f)
    return sh[3] + (sh[4] - sh[3]) * u


def place_camera(cam, sh, u):
    """One calm, continuous operator move per shot: gentle ease, slow orbit around the subject, level horizon, no shake."""
    keys, orbit = sh[5], sh[6]
    k = 0.5 * u + 0.5 * e_io(u)
    (_, l0, t0, z0, s0), (_, l1, t1, z1, s1) = keys[0], keys[-1]
    loc = Vector(l0).lerp(Vector(l1), k); tgt = Vector(t0).lerp(Vector(t1), k)
    if orbit:
        a = math.radians(orbit) * (k - 0.5); r = loc - tgt
        r = Matrix.Rotation(a, 3, "Z") @ r; loc = tgt + r
    q = (tgt - loc).to_track_quat("-Z", "Y")
    cam.location = loc; cam.rotation_euler = q.to_euler(); cam.rotation_quaternion = q
    cam.data.lens = z0 + (z1 - z0) * k
    cam.data.dof.use_dof = s0 is not None
    if s0:
        cam.data.dof.aperture_fstop = s0; cam.data.dof.focus_distance = (tgt - loc).length


# ------------------------------------------------------------------------------------------------ v2 camera (spec "v": 2)
# Cinema rigs, never a hand-held operator: dolly, slider, jib/crane, drone, tele, top-down, macro.  shot[7] = rig options:
#   curve  speed profile of the move ("io" default, "lin", "out" = fast in and settling, "in", "sio" = full ease)
#   up     up-hint vector (top-down shots), spin = degrees the frame turns during the shot (top-down / drone)
#   roll   dutch angle in degrees (drone bank), float = metres of a very slow drone float (no shake, < 0.1 Hz)
#   focus  [p0, p1, u0, u1] rack focus from point p0 to p1 between shot fractions u0..u1 (else focus on the target)
#   sun    sun azimuth relative to the view direction (deg, 180 = straight behind the camera; default 145 = 3/4 front light)
# Paths are Catmull-Rom splines through all keys (keys evenly spaced in u), lens interpolated along the same spline.
CURVES = {
    "lin": lambda u: clamp01(u),
    "io": lambda u: 0.5 * clamp01(u) + 0.5 * e_io(u),
    "sio": e_io,
    "out": lambda u: 1 - (1 - clamp01(u)) ** 2,
    "in": lambda u: 0.4 * clamp01(u) + 0.6 * clamp01(u) ** 2,
}


def _cr(p0, p1, p2, p3, t):
    t2, t3 = t * t, t * t * t
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)


def spline_keys(keys, k):
    """keys [[u, loc, tgt, lens, fstop], ...] -> loc, tgt, lens, fstop at k (Catmull-Rom with reflected end points)"""
    n = len(keys); k = clamp01(k)
    i = 0
    while i < n - 2 and k > keys[i + 1][0]:
        i += 1
    a, b = keys[i], keys[i + 1]
    t = clamp01((k - a[0]) / max(1e-6, b[0] - a[0]))
    pa = keys[i - 1] if i > 0 else None; pb = keys[i + 2] if i + 2 < n else None
    out = []
    for j in (1, 2):
        p1, p2 = Vector(a[j]), Vector(b[j])
        p0 = Vector(pa[j]) if pa else 2 * p1 - p2
        p3 = Vector(pb[j]) if pb else 2 * p2 - p1
        out.append(_cr(p0, p1, p2, p3, t))
    lens = a[3] + (b[3] - a[3]) * t
    return out[0], out[1], lens, a[4]


def look_quat(loc, tgt, up):
    f = (tgt - loc).normalized(); r = f.cross(up)
    if r.length < 1e-5: r = f.cross(Vector((0, 1, 0)))
    r.normalize(); u = r.cross(f)
    return Matrix((r, u, -f)).transposed().to_quaternion(), f


def place_camera_v2(cam, sh, u, f):
    keys, orbit = sh[5], sh[6]; x = sh[7] if len(sh) > 7 and sh[7] else {}
    k = CURVES[x.get("curve", "io")](u)
    loc, tgt, lens, fs = spline_keys(keys, k)
    if orbit:
        a = math.radians(orbit) * (k - 0.5); loc = tgt + Matrix.Rotation(a, 3, "Z") @ (loc - tgt)
    fl = x.get("float", 0.0)
    if fl:
        t = f / FPS; tau = 2 * math.pi
        off = Vector((math.sin(tau * 0.09 * t + 1.3), 0.8 * math.sin(tau * 0.06 * t + 0.4), 0.6 * math.sin(tau * 0.11 * t + 2.1))) * fl
        loc = loc + off; tgt = tgt + off * 0.35
    up = Vector(x.get("up", (0, 0, 1)))
    if x.get("spin"):
        up = Matrix.Rotation(math.radians(x["spin"]) * (k - 0.5), 3, "Z") @ up
    q, fw = look_quat(loc, tgt, up)
    if x.get("roll"):
        q = Quaternion(fw, math.radians(x["roll"]) * (1 - 2 * abs(k - 0.5))) @ q
    cam.location = loc; cam.rotation_quaternion = q; cam.rotation_euler = q.to_euler()
    cam.data.lens = lens
    cam.data.dof.use_dof = fs is not None
    if fs:
        fp = tgt
        if x.get("focus"):
            p0, p1, u0, u1 = x["focus"]; fp = Vector(p0).lerp(Vector(p1), e_io((u - u0) / max(1e-6, u1 - u0)))
        cam.data.dof.aperture_fstop = fs; cam.data.dof.focus_distance = max(0.05, (fp - loc).dot(fw))
    return loc, tgt


# ------------------------------------------------------------------------------------------------ materials
def node(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        n.inputs[k].default_value = v
    return n


def setup_world(look):
    sc = bpy.context.scene; Lk = LOOKS[look]
    w = bpy.data.worlds.new("sky"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; N = nt.nodes; N.clear(); L = nt.links.new
    out = N.new("ShaderNodeOutputWorld"); bg = N.new("ShaderNodeBackground")
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sep.inputs[0])
    (h0, h1, h2) = Lk["sky"]
    ramp = N.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = h0 + (1,); e[1].position = 0.5; e[1].color = h2 + (1,)
    m = ramp.color_ramp.elements.new(0.10); m.color = h1 + (1,)
    L(sep.outputs["Z"], ramp.inputs[0])
    dv = N.new("ShaderNodeVectorMath"); dv.operation = "DIVIDE"
    zc = N.new("ShaderNodeMath"); zc.operation = "MAXIMUM"; zc.inputs[1].default_value = 0.06
    L(sep.outputs["Z"], zc.inputs[0])
    cz = N.new("ShaderNodeCombineXYZ"); L(zc.outputs[0], cz.inputs[0]); L(zc.outputs[0], cz.inputs[1]); L(zc.outputs[0], cz.inputs[2])
    L(tc.outputs["Generated"], dv.inputs[0]); L(cz.outputs[0], dv.inputs[1])
    sh0 = N.new("ShaderNodeVectorMath"); sh0.operation = "ADD"; sh0.inputs[1].default_value = Lk["cloud_off"] + (0.0,)
    L(dv.outputs[0], sh0.inputs[0])
    n1 = node(nt, "ShaderNodeTexNoise", Scale=0.55, Detail=12.0, Roughness=0.58); L(sh0.outputs[0], n1.inputs["Vector"])
    off = N.new("ShaderNodeVectorMath"); off.operation = "ADD"; off.inputs[1].default_value = (0.05, 0.08, 0.0)
    L(sh0.outputs[0], off.inputs[0])
    n2 = node(nt, "ShaderNodeTexNoise", Scale=0.55, Detail=12.0, Roughness=0.58); L(off.outputs[0], n2.inputs["Vector"])
    cov = N.new("ShaderNodeValToRGB"); cov.color_ramp.elements[0].position = Lk["cov"][0]; cov.color_ramp.elements[1].position = Lk["cov"][1]
    L(n1.outputs["Fac"], cov.inputs[0])
    sh = N.new("ShaderNodeValToRGB"); sh.color_ramp.elements[0].position = 0.48; sh.color_ramp.elements[1].position = 0.70
    sh.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1); sh.color_ramp.elements[1].color = (0.52, 0.57, 0.66, 1)
    L(n2.outputs["Fac"], sh.inputs[0])
    hz = node(nt, "ShaderNodeMapRange"); hz.inputs["From Min"].default_value = 0.0; hz.inputs["From Max"].default_value = 0.05
    L(sep.outputs["Z"], hz.inputs["Value"])
    mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L(cov.outputs["Color"], mm.inputs[0]); L(hz.outputs["Result"], mm.inputs[1])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    L(mm.outputs[0], mix.inputs[0]); L(ramp.outputs["Color"], mix.inputs[6]); L(sh.outputs["Color"], mix.inputs[7])
    L(mix.outputs[2], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.8
    L(bg.outputs[0], out.inputs[0])
    el, _, en, col = Lk["sun"]
    if V2:
        # v2 light (owner 04.12: brighter, warmer, richer): one physical sky (multiple scattering, no sun disc, its sun follows
        # the lamp) lights the scene AND is what the camera sees, with the series' procedural cumulus on top (warm white tops,
        # soft blue-grey undersides).  No HDRI.  Diffuse fill and the visible/glossy sky have separate strengths.
        sky = N.new("ShaderNodeTexSky"); sky.name = "SKY_LIGHT"; sky.sky_type = "MULTIPLE_SCATTERING"; sky.sun_disc = False
        sky.sun_elevation = math.radians(v2_el(el)); sky.altitude = 120.0; sky.air_density = 1.0; sky.aerosol_density = 0.6
        sc_ = N.new("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.inputs["Scale"].default_value = V2L["sky_cam"]
        L(sky.outputs[0], sc_.inputs[0])
        for lk in list(nt.links):
            if lk.to_socket == mix.inputs[6]: nt.links.remove(lk)
        L(sc_.outputs[0], mix.inputs[6])
        ck = V2L["cloud"]
        sh.color_ramp.elements[0].color = (1.0 * ck, 0.975 * ck, 0.94 * ck, 1); sh.color_ramp.elements[1].color = (0.60 * ck, 0.65 * ck, 0.74 * ck, 1)
        cov.color_ramp.elements[0].position = Lk["cov"][0] + 0.03; cov.color_ramp.elements[1].position = Lk["cov"][1] + 0.01
        bg.inputs["Strength"].default_value = 1.0
        bl = N.new("ShaderNodeBackground"); bl.inputs["Strength"].default_value = V2L["sky_fill"]; L(sky.outputs[0], bl.inputs[0])
        lp = N.new("ShaderNodeLightPath"); ms = N.new("ShaderNodeMixShader")
        L(lp.outputs["Is Diffuse Ray"], ms.inputs[0]); L(bg.outputs[0], ms.inputs[1]); L(bl.outputs[0], ms.inputs[2])
        L(ms.outputs[0], out.inputs[0])
        col = V2L["sun_col"]
        en = V2L["sun"]; el = v2_el(el)
    sd = bpy.data.lights.new("sun", "SUN"); sd.energy = en; sd.angle = math.radians(2.0 if not V2 else 1.2); sd.color = col
    so = bpy.data.objects.new("sun", sd); so.rotation_euler = (math.radians(90 - el), 0, math.radians(-30))
    sc.collection.objects.link(so)
    return h0


def mat_floor(horizon):
    m = FL.simple("studio_white", (0.80, 0.80, 0.81, 1), rough=0.7, spec=0.25)
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N["Principled BSDF"]; out = N["Material Output"]
    tc = N.new("ShaderNodeTexCoord")
    nz = node(nt, "ShaderNodeTexNoise", Scale=0.35, Detail=10.0, Roughness=0.6); L(tc.outputs["Object"], nz.inputs["Vector"])
    rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color = (0.76, 0.75, 0.74, 1); rp.color_ramp.elements[1].color = (0.86, 0.86, 0.86, 1)
    L(nz.outputs["Fac"], rp.inputs[0]); L(rp.outputs["Color"], b.inputs["Base Color"])
    cd = N.new("ShaderNodeCameraData"); mr = node(nt, "ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 20.0; mr.inputs["From Max"].default_value = 110.0
    L(cd.outputs["View Distance"], mr.inputs["Value"])
    em = node(nt, "ShaderNodeEmission", Strength=1.0); em.inputs["Color"].default_value = horizon + (1,)
    lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY"
    L(mr.outputs["Result"], mx.inputs[0]); L(lp.outputs["Is Camera Ray"], mx.inputs[1])
    ms = N.new("ShaderNodeMixShader"); L(mx.outputs[0], ms.inputs[0]); L(b.outputs[0], ms.inputs[1]); L(em.outputs[0], ms.inputs[2])
    L(ms.outputs[0], out.inputs["Surface"])
    return m


PAD_SPEC = {
    # brick-texture paving: colour1, colour2, mortar, brick width, row height, roughness, bump
    "kostka": ((0.13, 0.105, 0.09), (0.24, 0.20, 0.17), (0.10, 0.085, 0.07), 0.40, 0.40, 0.82, 0.8),     # warm taupe concrete pavers
    "granit": ((0.16, 0.16, 0.16), (0.30, 0.30, 0.29), (0.09, 0.09, 0.09), 0.30, 0.30, 0.78, 0.9),        # grey granite setts
    "deska":  ((0.20, 0.09, 0.035), (0.32, 0.16, 0.07), (0.03, 0.02, 0.015), 1.85, 0.145, 0.62, 0.6),     # oiled hardwood decking
    "beton":  ((0.42, 0.41, 0.39), (0.52, 0.51, 0.49), (0.26, 0.25, 0.24), 0.80, 0.80, 0.86, 0.5),        # large light concrete slabs
}


def mat_pad(kind):
    c1, c2, mo, bw, rh, rough, bstr = PAD_SPEC[kind]
    m = bpy.data.materials.new(f"pad_{kind}"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    if kind == "deska":                      # boards run along X (across the pergola)
        mp.inputs["Rotation"].default_value = (0, 0, 0)
    L(tc.outputs["Object"], mp.inputs[0])
    br = node(nt, "ShaderNodeTexBrick", Scale=1.0, **{"Mortar Size": 0.006 if kind != "deska" else 0.004, "Mortar Smooth": 0.5, "Bias": 0.0,
                                                      "Brick Width": bw, "Row Height": rh})
    br.inputs["Color1"].default_value = c1 + (1,); br.inputs["Color2"].default_value = c2 + (1,)
    br.inputs["Mortar"].default_value = mo + (1,); br.offset = 0.5 if kind != "deska" else 0.37
    L(mp.outputs[0], br.inputs["Vector"])
    if kind == "deska":                      # wood grain streaks along the boards
        st = N.new("ShaderNodeMapping"); st.inputs["Scale"].default_value = (6.0, 160.0, 6.0); L(tc.outputs["Object"], st.inputs[0])
        nz = node(nt, "ShaderNodeTexNoise", Scale=1.0, Detail=8.0); L(st.outputs[0], nz.inputs["Vector"])
    else:
        nz = node(nt, "ShaderNodeTexNoise", Scale=40.0, Detail=10.0); L(tc.outputs["Object"], nz.inputs["Vector"])
    big = node(nt, "ShaderNodeTexNoise", Scale=1.3, Detail=4.0); L(tc.outputs["Object"], big.inputs["Vector"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "OVERLAY"; mx.inputs[0].default_value = 0.45
    L(br.outputs["Color"], mx.inputs[6]); L(nz.outputs["Color"], mx.inputs[7])
    mx2 = N.new("ShaderNodeMix"); mx2.data_type = "RGBA"; mx2.blend_type = "MULTIPLY"; mx2.inputs[0].default_value = 0.30
    L(mx.outputs[2], mx2.inputs[6]); L(big.outputs["Color"], mx2.inputs[7])
    L(mx2.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; L(br.outputs["Fac"], inv.inputs[1])
    sc = N.new("ShaderNodeMath"); sc.operation = "MULTIPLY"; sc.inputs[1].default_value = 0.1; L(nz.outputs["Fac"], sc.inputs[0])
    add = N.new("ShaderNodeMath"); add.operation = "ADD"; L(inv.outputs[0], add.inputs[0]); L(sc.outputs[0], add.inputs[1])
    bump = node(nt, "ShaderNodeBump", Strength=bstr, Distance=0.004); L(add.outputs[0], bump.inputs["Height"]); L(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_footing():
    """Exposed-aggregate concrete (granite chips), like the reference footing."""
    m = bpy.data.materials.new("beton_plukany"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    vo = node(nt, "ShaderNodeTexVoronoi", Scale=260.0); L(tc.outputs["Object"], vo.inputs["Vector"])
    rp = N.new("ShaderNodeValToRGB"); E = rp.color_ramp.elements
    E[0].position = 0.0; E[0].color = (0.06, 0.045, 0.035, 1); E[1].position = 1.0; E[1].color = (0.42, 0.34, 0.27, 1)
    for p, c in ((0.3, (0.24, 0.16, 0.11, 1)), (0.55, (0.30, 0.26, 0.22, 1)), (0.8, (0.16, 0.13, 0.11, 1))):
        x = rp.color_ramp.elements.new(p); x.color = c
    rp.color_ramp.interpolation = "CONSTANT"
    L(vo.outputs["Color"], rp.inputs[0]); L(rp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.75
    bump = node(nt, "ShaderNodeBump", Strength=0.9, Distance=0.003); L(vo.outputs["Distance"], bump.inputs["Height"]); L(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_steel():
    """RAL 9005 powder coat, satin with a clear-ish sheen that picks up the sky like the reference."""
    m = bpy.data.materials["RIVON_black_powder_coat"]; nt = m.node_tree; N = nt.nodes; L = nt.links.new
    b = N["Principled BSDF"]; bump = [n for n in N if n.type == "BUMP"][0]
    b.inputs["Base Color"].default_value = (0.018, 0.018, 0.02, 1)
    b.inputs["Metallic"].default_value = 0.55
    for n in N:
        if n.type == "MAP_RANGE":
            n.inputs["To Min"].default_value = 0.20; n.inputs["To Max"].default_value = 0.30
    b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.06
    bv = N.new("ShaderNodeBevel"); bv.inputs["Radius"].default_value = 0.0015; bv.samples = 8
    L(bv.outputs["Normal"], bump.inputs["Normal"])


WOOD_TONES = {   # (ring light, ring dark), (fibre light, fibre dark), knot, per-object tint
    "modrzew": (((0.46, 0.17, 0.055), (0.22, 0.07, 0.02)), (0.50, 0.20, 0.07), (0.28, 0.09, 0.025)),      # oiled larch (approved look)
    "sosna":   (((0.62, 0.40, 0.20), (0.44, 0.25, 0.11)), (0.62, 0.38, 0.17), (0.40, 0.21, 0.08)),        # planed natural pine
    "termo":   (((0.30, 0.15, 0.07), (0.15, 0.065, 0.028)), (0.33, 0.16, 0.07), (0.18, 0.075, 0.03)),     # thermo-treated, brown
}


def mat_wood(tone):
    """Timber shader of film_lib re-toned: clear grain, slight oil sheen."""
    (r0, r1), hi, lo = WOOD_TONES[tone]
    pine = bpy.data.materials["pine_planed"]; nt = pine.node_tree; N = nt.nodes; L = nt.links.new; b = N["Principled BSDF"]
    for n in N:
        if n.type == "VALTORGB" and len(n.color_ramp.elements) == 2 and abs(n.color_ramp.elements[0].position - 0.25) < 1e-3:
            n.color_ramp.elements[0].color = r0 + (1,); n.color_ramp.elements[1].color = r1 + (1,)
        if n.type == "MIX" and n.data_type == "RGBA":
            c = tuple(n.inputs[7].default_value)
            if c[0] > 0.3:   n.inputs[7].default_value = hi + (1,)
            elif c[0] > 0.1: n.inputs[7].default_value = lo + (1,)
    bump = [n for n in N if n.type == "BUMP"][0]; bump.inputs["Strength"].default_value = 0.4
    bv = N.new("ShaderNodeBevel"); bv.inputs["Radius"].default_value = 0.002; bv.samples = 8; L(bv.outputs["Normal"], bump.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.42 if tone != "sosna" else 0.55
    b.inputs["Coat Weight"].default_value = 0.18 if tone != "sosna" else 0.06; b.inputs["Coat Roughness"].default_value = 0.3
    b.inputs["Subsurface Weight"].default_value = 0.05; b.inputs["Subsurface Radius"].default_value = (0.02, 0.008, 0.004)


# ------------------------------------------------------------------------------------------------ studio, footings, anchors
def setup_studio(horizon, pad_kind):
    coll = FL.collection("STUDIO")
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=400, fill_type="NGON", location=(0, 0, FLOOR_Z))
    fl = bpy.context.active_object; fl.name = "floor"; fl.data.materials.append(mat_floor(horizon)); FL.link(fl, coll)
    pad = FL.box("PAD", (3.84, 6.34, PAD_TOP - FLOOR_Z), (0, 0, (PAD_TOP + FLOOR_Z) / 2), mat_pad(pad_kind), coll, bevel=0.008)
    fm = mat_footing(); zinc = FL.simple("anchor_zinc", (0.55, 0.56, 0.58, 1), rough=0.3, metal=1.0)
    for k, (x, y) in POSTS.items():
        FL.box(f"FOOTING_{k}", (0.46, 0.46, -FLOOR_Z), (x, y, FLOOR_Z / 2), fm, coll, bevel=0.012)
    return pad, zinc


def hex_prism(name, r_flat, h, mat, hole=0.0):
    r = r_flat / math.cos(math.pi / 6); v, f = [], []
    for z in (0.0, h):
        v += [(r * math.cos(math.pi / 3 * i + math.pi / 6), r * math.sin(math.pi / 3 * i + math.pi / 6), z) for i in range(6)]
    for i in range(6):
        j = (i + 1) % 6; f.append((i, j, 6 + j, 6 + i))
    f.append(tuple(range(5, -1, -1))); f.append(tuple(range(6, 12)))
    me = FL.mesh_from_arrays(name, np.array(v), f); me.materials.append(mat)
    return me


def build_anchors(items, L, zinc):
    """Threaded studs embedded in each footing through the real O10 anchor holes of the Stopa plate; washer + nut each."""
    coll = FL.collection("ANCHORS")
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.004, radius2=0.004, depth=0.040)
    sme = bpy.data.meshes.new("STUD"); bm.to_mesh(sme); bm.free(); sme.materials.append(zinc)
    for p in sme.polygons: p.use_smooth = True
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.0115, radius2=0.0115, depth=0.002)
    wme = bpy.data.meshes.new("WASHER"); bm.to_mesh(wme); bm.free(); wme.materials.append(zinc)
    nme = hex_prism("NUT", 0.0065, 0.0065, zinc)
    for i, fz in enumerate(L["fasteners"]):
        if fz["kind"] != "anchor":
            continue
        sc = bpy.data.objects[f"SCREW_{i:03d}"]; sc.hide_render = sc.hide_viewport = True
        items.pop(f"SCREW_{i:03d}", None)
        x, y, _ = np.array(fz["pos_mm"]) * 0.001
        st = bpy.data.objects.new(f"STUD_{i:03d}", sme); st.location = (x, y, 0.0)  # top at +20 mm (washer + nut + a few threads)
        coll.objects.link(st)
        for kind, me, z in (("WASH", wme, 0.003), ("NUT", nme, 0.004)):
            ob = bpy.data.objects.new(f"{kind}_{i:03d}", me); ob.location = (x, y, z); coll.objects.link(ob)
            it = Item(ob, [ob], Matrix.Translation((x, y, z))); it.part = fz["part"]; it.spin = kind == "NUT"; it.anchor = kind
            items[f"{kind}_{i:03d}"] = it


# ------------------------------------------------------------------------------------------------ pergola items
class Item:
    def __init__(self, ob, meshes, M0):
        self.ob, self.meshes, self.M0 = ob, meshes, M0
        self.kit = None; self.kit_land = -1
        self.leave = self.arrive = self.seat = -1
        self.dir = Vector((0, 0, 0)); self.L = 0.0; self.groups = (); self.spin = False; self.tumble = 0.0; self.arc = 1.5


def build_pergola():
    FL.build_pergola("PERGOLA")
    for o in list(bpy.data.objects):                 # film_lib also lays the lab film's sheet roof - not used in this series
        if o.name.startswith("SHEET_"):
            bpy.data.objects.remove(o, do_unlink=True)
    L = FL.load_json("layout.json"); items = {}
    for p in L["parts"]:
        e = bpy.data.objects[f"INST_{p['id']}"]; items[p["id"]] = Item(e, list(e.children), e.matrix_world.copy())
    for t in L["timber"]:
        o = bpy.data.objects[t["id"]]; items[t["id"]] = Item(o, [o], o.matrix_world.copy())
    for i, f in enumerate(L["fasteners"]):
        o = bpy.data.objects[f"SCREW_{i:03d}"]; it = Item(o, [o], o.matrix_world.copy()); it.f = f; it.spin = True
        items[f"SCREW_{i:03d}"] = it
    bpy.context.view_layer.update()
    return items, L


def kit_layout(items):
    """Flat-pack laid out on the white floor right of the pad (x 2.9..5.8), dropped in one by one at the start."""
    def timber_kit(it, x, y):
        v = np.array([vv.co[:] for vv in it.meshes[0].data.vertices]); d = v.max(0) - v.min(0)
        if d[0] >= d[1]:
            Rk = np.column_stack([(1, 0, 0), (0, 0, -1), (0, 1, 0)]); hz = d[1] / 2
        else:
            Rk = np.column_stack([(0, 0, 1), (1, 0, 0), (0, 1, 0)]); hz = d[0] / 2
        M = np.eye(4); M[:3, :3] = Rk; M[:3, 3] = (x, y, FLOOR_Z + hz); it.kit = Matrix(M.tolist())

    def part_kit(it, x, y, R):
        verts = []
        for m in it.meshes:
            verts += [vv.co[:] for vv in m.data.vertices]
        v = np.array(verts) @ np.array(R).T; c = (v.max(0) + v.min(0)) / 2
        M = np.eye(4); M[:3, :3] = R; M[:3, 3] = (x - c[0], y - c[1], FLOOR_Z - v.min(0)[2] + 0.001); it.kit = Matrix(M.tolist())

    order = []
    x = 3.75
    for k in range(4):
        timber_kit(items[f"POST_C{k+1}"], x, -1.9); x += 0.115; order.append(f"POST_C{k+1}")
    for pid in ("BEAM_LONG_L", "BEAM_LONG_R"):
        timber_kit(items[pid], x, 0.0); x += 0.115; order.append(pid)
    for pid in ("BEAM_END_A", "BEAM_END_B"):
        timber_kit(items[pid], x, -1.3); x += 0.115; order.append(pid)
    for i in range(11):
        timber_kit(items[f"RAFTER_{i}"], x + 0.02, -1.25); x += 0.11; order.append(f"RAFTER_{i}")
    I = np.eye(3); flip = np.array([[1, 0, 0], [0, -1, 0], [0, 0, -1]])
    for k in range(4):
        part_kit(items[f"STOPA_C{k+1}"], 3.12, -3.25 + 0.30 * k, I); order.insert(k, f"STOPA_C{k+1}")
    for k in range(4):
        part_kit(items[f"TROJAK_C{k+1}"], 3.12, -1.85 + 0.42 * k, flip); order.insert(4 + k, f"TROJAK_C{k+1}")
    rm = np.array(items["MOCOW_L_0"].M0.to_3x3())
    mo = [f"MOCOW_{s}_{i}" for i in range(11) for s in ("L", "R")]
    for j, pid in enumerate(mo):
        r, c = divmod(j, 2); part_kit(items[pid], 3.0 + 0.27 * c, 0.15 + 0.27 * r, rm); order.append(pid)
    for j, pid in enumerate(order):                       # land times: 0.2 s .. 2.0 s
        items[pid].kit_land = 6 + int(54 * j / len(order))


def schedule(items):
    def go(pid, leave, arrive, seat, d, Ln, groups=(), tumble=0.0, arc=1.5):
        it = items[pid]; it.leave, it.arrive, it.seat = leave, arrive, seat
        it.dir = Vector(d); it.L = Ln; it.groups = groups; it.tumble = tumble; it.arc = arc
    # Stopa C1 seen falling onto the studs (s05); others seated off camera
    go("STOPA_C1", 124, 135, 140, (0, 0, -1), 0.14, arc=0.5)
    for k, t in ((2, 175), (3, 185), (4, 195)):
        go(f"STOPA_C{k}", t - 30, t - 8, t, (0, 0, -1), 0.4)
    # post C1 tumbles in from the sky (s06), others during s07
    go("POST_C1", 158, 200, 212, (0, 0, -1), 0.75, tumble=1.0, arc=4.0)
    for k, t in ((2, 228), (3, 236), (4, 244)):
        go(f"POST_C{k}", t - 40, t - 10, t, (0, 0, -1), 0.7, tumble=0.8, arc=3.5)
    F = ("lift",); RG = ("lift", "join")
    go("BEAM_LONG_L", 232, 256, 256, (0, 0, 0), 0.0, F, arc=3.0)
    go("TROJAK_C1", 250, 272, 286, (0, 1, 0), 0.5, F, arc=3.0)        # s09: seen from below sliding onto the beam end
    go("TROJAK_C4", 262, 284, 298, (0, -1, 0), 0.5, F, arc=3.0)
    go("BEAM_LONG_R", 270, 296, 296, (0, 0, 0), 0.0, RG, arc=3.0)
    go("TROJAK_C2", 284, 304, 316, (0, 1, 0), 0.5, RG, arc=3.0)
    go("TROJAK_C3", 290, 310, 322, (0, -1, 0), 0.5, RG, arc=3.0)
    go("BEAM_END_A", 300, 324, 340, (1, 0, 0), 0.7, RG, arc=3.0)
    go("BEAM_END_B", 306, 330, 346, (1, 0, 0), 0.7, RG, arc=3.0)
    mo = [f"MOCOW_{s}_{i}" for i in range(11) for s in ("L", "R")]
    for j, pid in enumerate(mo):                          # s15: hangers pop onto the beams one after another
        s = 452 + int(4.4 * j); go(pid, s - 26, s - 8, s, (0, 0, -1), 0.35, arc=2.5)
    go("RAFTER_0", 640, 660, 672, (0, 0, -1), 0.8, arc=3.5)
    for i in range(1, 11):
        s = 690 + int(4.8 * (i - 1)); go(f"RAFTER_{i}", s - 30, s - 10, s, (0, 0, -1), 0.8, arc=3.5)
    # fasteners: each along its own axis into its real hole
    win = {"stopaC1": (218, 242), "stopa": (236, 252), "trojak": (412, 432), "mocow_side": (500, 575), "mocow_up": (700, 748)}
    groups = {k: [] for k in win}
    for k, it in items.items():
        if not k.startswith("SCREW"):
            continue
        p = it.f["part"]
        if p.startswith("STOPA"):
            groups["stopaC1" if p == "STOPA_C1" else "stopa"].append(k)
        elif p.startswith("TROJAK"):
            groups["trojak"].append(k)
        elif it.f["axis_to_timber"][2] > 0.5:
            groups["mocow_up"].append(k)
        else:
            groups["mocow_side"].append(k)
    for g, ks in groups.items():
        a, b = win[g]; ks.sort()
        for j, k in enumerate(ks):
            it = items[k]; dur = 12 if g == "stopaC1" else 8
            s = a + dur + (b - a - dur) * (j / max(1, len(ks) - 1))
            it.seat = s; it.arrive = it.leave = s - dur; it.dir = Vector(it.f["axis_to_timber"]).normalized(); it.L = 0.16
    # anchor nuts + washers: C1 in s05 (washers then nuts), others off camera
    for k, it in items.items():
        if getattr(it, "anchor", None):
            c1 = it.part == "STOPA_C1"; idx = int(k.split("_")[1]) % 4
            rng = np.random.default_rng(int(k.split("_")[1]) * 7 + (1 if it.anchor == "NUT" else 0))
            if c1:      # reference 5.0-5.7 s: washers drop, then nuts arc in from above and spin down
                s = (146 + idx * 2) if it.anchor == "WASH" else (156 + idx * 4)
            else:
                base = {"STOPA_C2": 186, "STOPA_C3": 196, "STOPA_C4": 206}[it.part]
                s = base + idx * 2 + (5 if it.anchor == "NUT" else 0)
            fly = 9 if it.anchor == "WASH" else 11; screw = 0 if it.anchor == "WASH" else 7
            it.seat = s + screw; it.arrive = s; it.leave = s - fly
            it.dir = Vector((0, 0, -1)); it.L = 0.012 if it.anchor == "NUT" else 0.0
            it.fly_from = Vector((rng.uniform(-0.5, 0.2), rng.uniform(-0.6, -0.2), rng.uniform(0.55, 0.85)))


GROUP_T = {"join": (352, 386), "lift": (398, 420)}


def group_offset(groups, f):
    o = Vector((0, 0, 0))
    if "join" in groups:
        a, b = GROUP_T["join"]; o += Vector((JOIN, 0, 0)) * (1 - e_io((f - a) / (b - a)))
    if "lift" in groups:
        a, b = GROUP_T["lift"]; o += Vector((0, 0, LIFT)) * (1 - e_io((f - a) / (b - a)))
    return o


def set_item(it, M, vis):
    it.ob.matrix_world = M
    for m in it.meshes:
        m.hide_render = not vis; m.hide_viewport = not vis


def item_pose(it, f):
    """-> (Matrix, visible)"""
    if it.kit is not None and (it.leave < 0 or f < it.leave):
        if f < it.kit_land - 12:
            return it.kit, False
        u = e_seat((f - (it.kit_land - 12)) / 12.0)
        return Matrix.Translation((0, 0, 1.4 * (1 - u))) @ it.kit, True
    if it.seat < 0:
        return it.M0, False
    if f < it.leave:
        return it.M0, False
    appr = Matrix.Translation(-it.dir * it.L + group_offset(it.groups, f)) @ it.M0
    if it.kit is not None and f < it.arrive:            # flight from the kit on a high arc, settling into orientation
        u = (f - it.leave) / max(1, it.arrive - it.leave); k = e_io(u)
        p0, p1 = it.kit.translation, appr.translation
        h = it.arc + 0.25 * (p1 - p0).length
        pos = p0.lerp(p1, k) + Vector((0, 0, h * 4 * k * (1 - k)))
        q0, q1 = it.kit.to_quaternion(), appr.to_quaternion()
        q = q0.slerp(q1, e_io(min(1.0, u * 1.25)))
        if it.tumble:
            ax = Vector((1, 0.4, 0.2)).normalized()
            q = q @ Quaternion(ax, it.tumble * (1 - e_out(u)) * math.pi)
        M = q.to_matrix().to_4x4(); M.translation = pos
        return M, True
    ff = getattr(it, "fly_from", None)
    if ff is not None and f < it.arrive:                # nut / washer: arc in from above, tumbling slightly
        u = (f - it.leave) / max(1, it.arrive - it.leave); k = e_out(u)
        p1 = appr.translation; p0 = p1 + ff; pc = p1 + Vector((ff.x * 0.2, ff.y * 0.2, ff.z * 0.9))
        pos = (1 - k) ** 2 * p0 + 2 * (1 - k) * k * pc + k * k * p1
        M = (Matrix.Rotation(3.0 * (1 - k), 4, Vector((1, 0.3, 0)).normalized()) @ Matrix.Rotation(9 * (1 - k), 4, "Z")).to_3x3().to_4x4()
        M.translation = pos
        return M, True
    if f < it.arrive:                                   # fasteners: fly in along the axis
        return appr, True
    u = (f - it.arrive) / max(1, it.seat - it.arrive)
    off = -it.dir * it.L * (1 - e_seat(u)) + group_offset(it.groups, f)
    M = Matrix.Translation(off) @ it.M0
    if it.spin and u < 1:
        c = it.M0.translation
        M = Matrix.Translation(off) @ Matrix.Translation(c) @ Matrix.Rotation(-16 * (1 - e_seat(u)), 4, it.dir) @ Matrix.Translation(-c) @ it.M0
    return M, True


def pose_items(items, f):
    for it in items.values():
        M, vis = item_pose(it, f); set_item(it, M, vis)


# ------------------------------------------------------------------------------------------------ slatted roof (lamele)
SLAT_BASE = 2.6015          # slats rest on the steel tops (Trojak / Mocowanie top = 2.600, timber top = 2.597)


def build_lamele():
    """Wooden slats lying across the rafters (rafters run along X, slats along Y), dropped in one by one from both sides.
    Open slats: no drainage slope needed (the owner's slope rule is for closed sheet coverings); nothing laid on top to fake a slope."""
    coll = FL.collection("ROOF_LAMELE"); pine = bpy.data.materials["pine_planed"]; out = []
    xs = list(np.arange(-ROOF_X + 0.07, ROOF_X - 0.06, 0.165))
    for i, x in enumerate(xs):
        o = FL.box(f"ROOF_LAMELA_{i:02d}", (0.12, 2 * ROOF_Y, 0.028), (x, 0, SLAT_BASE + 0.014), pine, coll, bevel=0.002)
        o.rotation_mode = "QUATERNION"; out.append(o)
    n = len(out); order = []
    a, b = 0, n - 1
    while a <= b:
        order.append(a)
        if b != a: order.append(b)
        a += 1; b -= 1
    for rank, i in enumerate(order):
        out[i]["t0"] = LAM0 + LAM_STEP * rank
    return out


def lamele_state(lam, fa):
    for i, o in enumerate(lam):
        u = (fa - o["t0"]) / LAM_DUR
        vis = u >= 0
        o.hide_render = o.hide_viewport = not vis
        k = e_seat(u)
        o.location = (o.location.x, 0.0, SLAT_BASE + 0.014 + 0.9 * (1 - k))
        o.rotation_quaternion = Quaternion((0, 1, 0), 0.10 * (1 - k) * (1 if i % 2 else -1))


def lamele_end(lam):
    return max(o["t0"] for o in lam) + LAM_DUR


# ------------------------------------------------------------------------------------------------ exploded-view finale
def explode_setup(S, ex):
    """ex = {"f0","f1": film frames, "move": {key-prefix: [dx,dy,dz]}, "parts": [connector ids], "amp": screw pull scale}.
    Collision-free by construction: parts only travel along directions that are physically free (frame lifted off the posts,
    post pulled up out of the Stopa, rafter lifted out of the open-top hanger); fasteners of the hero connectors back out of
    their holes along their own axis (and travel with their part); anchor nuts/washers rise off their studs.
    Everything holds, then snaps back into place."""
    amp = ex.get("amp", 1.0); mv = {k: Vector(v) for k, v in ex.get("move", {}).items()}
    parts = set(ex.get("parts", ())); sel = {}
    def move_of(key):
        best = None
        for p in mv:
            if key.startswith(p) and (best is None or len(p) > len(best)): best = p
        return mv[best] if best else None
    for k, it in S["items"].items():
        if k.startswith("STUD"): continue
        own = (getattr(it, "f", None) or {}).get("part") or getattr(it, "part", None)
        Z = Vector((0, 0, 0))
        if k.startswith("SCREW"):               # stage 1: back out of the hole;  stage 2: travel with its part
            d1 = -Vector(it.f["axis_to_timber"]).normalized() * 0.11 * amp if own in parts else Z
            m = move_of(own) if own else None; d2 = m if m is not None else Z
            if d1.length > 0 or d2.length > 0: sel[k] = (d1, d2)
        elif k.startswith(("NUT", "WASH")):
            if own in parts: sel[k] = (Vector((0, 0, (0.10 if k.startswith("NUT") else 0.06) * amp)), Z)
        else:
            m = move_of(k)
            if m is not None: sel[k] = (Z, m)
    S["explode"] = dict(f0=ex["f0"], f1=ex["f1"], sel=sel)


def explode_k(S, f):
    """-> (k1 fasteners out, k2 parts apart): out in two steps (fasteners first), hold, back in reverse order."""
    ex = S.get("explode")
    if not ex or not (ex["f0"] <= f < ex["f1"]):
        return 0.0, 0.0
    u = (f - ex["f0"]) / (ex["f1"] - ex["f0"])
    if u < 0.40: return e_io(u / 0.18), e_io((u - 0.16) / 0.24)
    if u < 0.64: return 1.0, 1.0
    return 1.0 - e_io((u - 0.82) / 0.16), 1.0 - e_io((u - 0.64) / 0.20)


# ------------------------------------------------------------------------------------------------ frame
def _pose_all(S, f):
    sh, u = shot_of(S, f); fa = clock(S, f)
    pose_items(S["items"], fa)
    for key in S.get("hidden", ()):
        set_item(S["items"][key], S["items"][key].ob.matrix_world, False)
    k1, k2 = explode_k(S, f)
    if k1 > 0 or k2 > 0:
        for key, (d1, d2) in S["explode"]["sel"].items():
            it = S["items"][key]; it.ob.matrix_world = Matrix.Translation(d1 * k1 + d2 * k2) @ it.ob.matrix_world
    lamele_state(S["lamele"], fa if S["roof"] == "lamele" else -1e9)
    if S.get("props"):
        import props as PRP
        PRP.pose(S["props"], f)
        c = S["props"]["car"]
        if c: PRP.pose_car(c, f, S["car_t"][0], S["car_t"][1], 12.0, 0.15)
    el, az_rel = S["sun"]
    if V2:
        place_camera_v2(S["cam"], sh, u, f)
        x = sh[7] if len(sh) > 7 and sh[7] else {}
        az_rel = x.get("sun", 145.0) * S.get("sun_side", 1)
        l0, t0, _, _ = spline_keys(sh[5], 0.5)          # sun fixed per shot, set from the middle of the move
    else:
        place_camera(S["cam"], sh, u)
        l0, t0 = Vector(sh[5][0][1]), Vector(sh[5][0][2])
    fw = (t0 - l0); fw.z = 0; fw = fw.normalized() if fw.length > 1e-6 else Vector((0, 1, 0))
    src = Quaternion((0, 0, 1), math.radians(az_rel)) @ fw
    d = -src; az = math.atan2(-d.x, d.y)
    bpy.data.objects["sun"].rotation_euler = (math.radians(90 - el), 0, az)
    if V2:
        sky = bpy.context.scene.world.node_tree.nodes.get("SKY_LIGHT")
        if sky is not None: sky.sun_rotation = math.atan2(src.x, src.y) % (2 * math.pi)
    return sh[0]


def _movers(S):
    m = [it.ob for it in S["items"].values()] + [S["cam"]] + S["lamele"]
    if S.get("props"):
        m += [p.root for p in S["props"]["props"]]
        if S["props"]["car"]: m.append(S["props"]["car"]["root"])
    return m


def apply_frame(S, f):
    name = shot_of(S, f)[0][0]
    obs = _movers(S)
    for o in obs:
        o.animation_data_clear(); o.rotation_mode = "QUATERNION"
    sc = bpy.context.scene
    if MBLUR:
        prev = {}
        for t in (f - 1, f, f + 1):
            if shot_of(S, t)[0][0] != name:        # never blur across a cut
                continue
            _pose_all(S, t); bpy.context.view_layer.update()
            for o in obs:
                q = o.matrix_world.to_quaternion()
                if o.name in prev and prev[o.name].dot(q) < 0:
                    q.negate()
                prev[o.name] = q
                o.location = o.matrix_world.translation; o.rotation_quaternion = q; o.scale = o.matrix_world.to_scale()
                if o.parent is not None and o.parent.name != "PERGOLA_ROOT":
                    continue
                for path in ("location", "rotation_quaternion", "scale"):
                    o.keyframe_insert(path, frame=t)
    _pose_all(S, f)
    sc.frame_set(f)
    return name


def build(spec, w, h, spp):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; look = spec.get("look", "blekit")
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = spp; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8; sc.cycles.transmission_bounces = 8
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.fps = FPS
    global V2
    V2 = spec.get("v", 1) == 2
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = LOOKS[look]["exp"]
    if V2:
        sc.view_settings.look = V2L["look"]; sc.view_settings.exposure = V2L["exp"] + spec.get("exp_adj", 0.0)
        if V2L.get("wb"):                                   # warm grade: treat the scene as if lit by a bluer white -> warmer image
            sc.view_settings.use_white_balance = True; sc.view_settings.white_balance_temperature = V2L["wb"]
    sc.render.image_settings.file_format = "PNG"
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    sc.render.use_motion_blur = MBLUR; sc.render.motion_blur_shutter = 0.5
    horizon = setup_world(look)
    pad, zinc = setup_studio(horizon, spec.get("pad", "kostka"))
    env = spec.get("env")
    if env:                                             # outdoor plot instead of the white studio floor
        bpy.data.objects.remove(bpy.data.objects["floor"], do_unlink=True)
    items, L = build_pergola()
    mat_steel(); mat_wood(spec.get("wood", "modrzew"))
    for k, (x, y) in POSTS.items():                      # logo towards the hero camera
        it = items[f"STOPA_C{k}"]
        it.M0 = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((-x, -y, 0)) @ it.M0
        it.ob.matrix_world = it.M0
    build_anchors(items, L, zinc)
    kit_layout(items); schedule(items)
    lam = build_lamele()
    if env:
        import garden
        cams = []
        for sh in spec["shots"]:
            for kk in sh[5]:
                loc, tgt = Vector(kk[1]), Vector(kk[2]); cams.append(loc)
                if sh[6]:
                    for sg in (-0.5, 0.5):
                        r = Matrix.Rotation(math.radians(sh[6]) * sg, 3, "Z") @ (loc - tgt); cams.append(tgt + r)
        garden.build(env["kind"], env["seed"], V2L.get("haze", horizon) if V2 else horizon, cams, v2=V2)
    bpy.context.view_layer.update()
    cd = bpy.data.cameras.new("cam"); cd.sensor_width = 36; cd.clip_start = 0.01; cd.clip_end = 600
    cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    Lk = LOOKS[look]
    S = dict(items=items, pad=pad, cam=cam, lamele=lam, shots=spec["shots"], roof=spec.get("roof", "lamele"),
             sun=(v2_el(Lk["sun"][0]) if V2 else Lk["sun"][0], spec.get("sun_az", Lk["sun"][1])), sun_side=spec.get("sun_side", 1))
    hp = tuple(spec.get("hide", ()))                  # a cleaner construction state (e.g. bare frame without hangers/rafters)
    if hp:
        S["hidden"] = [k for k, it in items.items()
                       if k.startswith(hp) or str((getattr(it, "f", None) or {}).get("part", "")).startswith(hp)]
    if spec.get("props"):
        import props as PRP
        t0 = spec.get("props_t0", 110)
        S["props"] = PRP.build(spec["props"], t0); S["car_t"] = tuple(spec.get("car_t", (t0 + 6, t0 + 90)))
    if spec.get("explode"):
        pose_items(items, 2000); bpy.context.view_layer.update()        # rest pose for directions
        explode_setup(S, spec["explode"])
    return S
