"""RIVON Akademia — RVN-0005 «Dlaczego drewno zabezpieczyć przed montażem» (script shots S1-S7 = P1-P7 here).

blender -b -P protect_scenes.py -- --shot P1 --start 1 --end 1 --w 540 --h 960 --spp 32 --out DIR --still

This file does NOT modify wood_scenes.py: it executes only the library part of it (everything above its SHOTS table:
materials, workshop(), garden helpers, polish_house(), neighbourhood(), lawn_grass(), leaf_hedge(), powder_coat() ...)
and adds new shots. Same CLI as wood_scenes.py (its argparse is reused).

Shots (30 fps; boards = one key frame each, the animatic adds the moves listed in IN_PRODUCTION/RVN-0005/storyboard.md):
  P1  S1 hook   85 mm macro along the end beam of the ASSEMBLED pergola (corner C1): wet stain stroke on raw pine, bristles
                stop against the black steel mouth of the Trojak 3D arm.
  P2  S2        3/4, 50 mm: corner C1 standing on its post; the end beam is slid OUT of its arm along the axis (rests on a
                timber prop) - outside: coated, inside the arm: raw. Raw length = real insertion depth from layout.json.
  P3  S3        macro: bristles at the rim of the Stopa socket (1 mm model gap per side, bristles cannot get in).
  P4  S4        terrace before assembly (no pergola yet): beam on two trestles, top + front coated, the rest raw, brush
                working on the top face (handle leaves the frame: no floating brush, no CG hand).
  P5  S5        macro: end grain + face in one frame: the same stroke soaks darker into the end grain than into the face.
  P6  S6        macro: dry, matte coated beam end in front of the open Trojak arm, on its axis (pose before seating).
  P7  S7        closing wide (board = f90, end pose): the coated pergola in a premium Polish garden, warm day; all four
                Trojak 3D fully in frame; calm lower third (lawn) for the logo.
Board frame = 1 for P1-P6, 90 for P7. Only camera moves are animated so far (see storyboard.md for the animatic to-do).
Debug: P_DEBUG_NOBRUSH=1 hides the brushes; P1CAM/P2CAM/P2TGT/P3CAM/P3TGT/P4CAM/P4TGT/P6CAM/P7CAM/P7TGT override cameras.
Geometry of RIVON parts: only the STEP/STL meshes from videos/rivon_film/cad placed by layout.json (FL.build_pergola) -
never edited; only material, light and camera here. Coating = only a change of the timber's colour/roughness (no
geometry on top of the steel)."""
import sys
from pathlib import Path

_WS = Path(__file__).resolve().parent / "wood_scenes.py"
_SELF = __file__
_src = _WS.read_text()
__file__ = str(_WS)                      # wood_scenes resolves REPO / HERE from its own path
exec(compile(_src[:_src.index("\nSHOTS = {")], str(_WS), "exec"))
__file__ = _SELF

import json
import numpy as np

LAYOUT = json.loads((REPO / "videos/rivon_film/layout.json").read_text())
PARTS = {p["id"]: p for p in LAYOUT["parts"]}
TIMB = {t["id"]: t for t in LAYOUT["timber"]}


def _ext(t):
    c = np.array(t["centre_mm"]) * 0.001; s = np.array(t["size_mm"]) * 0.001
    return c - s / 2, c + s / 2


# ---- real hidden lengths, derived from layout.json + the STL (printed at every run, used for the coat boundaries)
_tro = np.array(PARTS["TROJAK_C1"]["t_mm"]) * 0.001          # C1: R = diag(1,-1,-1): post socket z 2.40-2.50, arms z 2.50-2.60
ARM_MOUTH_X = _tro[0] + 0.300                                # end-beam arm: x -1.75 .. -1.45 (300 mm from the outer corner face)
_ea = _ext(TIMB["BEAM_END_A"]); _ll = _ext(TIMB["BEAM_LONG_L"]); _pc = _ext(TIMB["POST_C1"])
END_DEPTH = ARM_MOUTH_X - _ea[0][0]                          # 0.203 m of the end beam inside the arm
LONG_DEPTH = -2.700 - _ll[0][1]                              # 0.297 m of the long beam inside the arm
_sto = np.array(PARTS["STOPA_C1"]["t_mm"]) * 0.001
STOPA_TOP = _sto[2] + 0.150                                  # Stopa_s0.stl: socket z 0..150 mm above its 2 mm plate
STOPA_DEPTH = STOPA_TOP - _pc[0][2]                          # 0.150 m of the post inside the Stopa
POST_TOP_DEPTH = _pc[1][2] - (_tro[2] - 0.100)               # 0.0995 m of the post inside the Trojak socket
print(f"RVN-0005 depths (layout.json + STL): end beam in arm {END_DEPTH*1000:.1f} mm, long beam {LONG_DEPTH*1000:.1f} mm, "
      f"post in Stopa {STOPA_DEPTH*1000:.1f} mm, post in Trojak {POST_TOP_DEPTH*1000:.1f} mm")
BEAM_Y = (_ea[0][1] + _ea[1][1]) / 2                         # -2.950
BEAM_Z = (_ea[0][2] + _ea[1][2]) / 2                         # 2.550
BEAM_TOP = _ea[1][2]                                         # 2.597

# round 2 (review M2): one calibrated look for all shots - raw pine cream (S <= 0.40 lit), coated warm brown, not orange.
# The library palette is updated IN PLACE (wood()'s default argument is this same dict); wood_scenes.py is not edited.
PINE.update(early=srgb(244, 222, 190), late=srgb(226, 198, 162), knot=srgb(182, 148, 112),
            end_early=srgb(236, 214, 184), end_late=srgb(212, 184, 150), heart=srgb(246, 240, 230))
COAT_SAT = 0.74                          # extra desaturation of the coated colour

# transparent stain "orzech/tik" - restrained: a multiply on the pine colour, no orange, wood structure kept
LAZ_MUL = srgb(160, 138, 124)
LAZ_WET = srgb(188, 178, 170)            # extra darkening while wet
LAZ_END = srgb(234, 218, 202)            # end grain soaks more (P5) - extra multiply on coated end faces


# ------------------------------------------------------------------ mask helpers (shader)
def _sep(T, space="obj"):
    if space == "obj":
        tc = T.n("ShaderNodeTexCoord"); P = tc.outputs["Object"]; Nn = tc.outputs["Normal"]
    else:
        g = T.n("ShaderNodeNewGeometry"); P = g.outputs["Position"]; Nn = g.outputs["Normal"]
    sp = T.n("ShaderNodeSeparateXYZ"); T.l(P, sp.inputs[0])
    sn = T.n("ShaderNodeSeparateXYZ"); T.l(Nn, sn.inputs[0])
    return P, sp.outputs, sn.outputs


def band(T, v, lo, hi, P, soft=0.0008, rag=0.0, rag_scale=60.0, seed=0.0):
    """1 where lo < v < hi; edges smoothed over +-soft, ragged by noise (+-rag, metres)."""
    if rag:
        nz = T.noise(P, rag_scale, 3.0, 0.6)
        if seed:
            T.l(T.vmath("ADD", P, (seed, seed * 1.7, seed * 0.3)).outputs[0], nz.inputs["Vector"])
        v = T.math("MULTIPLY_ADD", T.math("SUBTRACT", nz.outputs["Fac"], 0.5), 2 * rag, v)
    a = T.maprange(v, lo - soft, lo + soft, 0.0, 1.0, "SMOOTHSTEP") if lo is not None else 1.0
    b = T.maprange(v, hi + soft, hi - soft, 0.0, 1.0, "SMOOTHSTEP") if hi is not None else 1.0
    if isinstance(a, float):
        return b
    if isinstance(b, float):
        return a
    return T.math("MULTIPLY", a, b)


def face(T, ncomp, sign, thr=0.75):
    """1 on faces whose normal component (ncomp socket) * sign > thr."""
    return T.maprange(T.math("MULTIPLY", ncomp, sign), thr - 0.1, thr + 0.05)


def m_and(T, *ms):
    out = ms[0]
    for m_ in ms[1:]:
        out = T.math("MULTIPLY", out, m_)
    return out


def m_or(T, *ms):
    out = ms[0]
    for m_ in ms[1:]:
        out = T.math("MAXIMUM", out, m_)
    return out


def coat(m, build, end_soak=True, mul=LAZ_MUL, wet_gloss=True, wet_coat=0.15, wet_rough=0.42, wet_mul=None, blotch=0.06, end_mul=None, coat_rough=None):
    """Add a stain layer to a wood() material. build(T) -> (dry_mask, wet_mask) sockets/floats (0..1).
    Coated = pine colour x mul (stain), slightly more on end grain (end_soak); wet = darker, glossy film (clear coat);
    dry = satin-matte (roughness ~0.5). Masks decide where; nothing changes in the geometry."""
    T = NT(m); b = T.b
    hsv = T.N["WOOD_COL"]; base = hsv.outputs[0]
    dry, wet = build(T)
    tc = T.n("ShaderNodeTexCoord"); sn = T.n("ShaderNodeSeparateXYZ"); T.l(tc.outputs["Normal"], sn.inputs[0])
    endm = T.maprange(T.math("ABSOLUTE", sn.outputs[2]), 0.6, 0.85)
    cm = dry if isinstance(wet, float) and wet == 0.0 else (wet if isinstance(dry, float) and dry == 0.0 else T.math("MAXIMUM", dry, wet))
    # uneven uptake of a transparent stain on pine (earlywood takes more, blotchy +-6 %)
    tc2 = T.n("ShaderNodeTexCoord"); bl = T.noise(tc2.outputs["Object"], 22.0, 3.0, 0.6)
    mulv = T.mix(T.maprange(bl.outputs["Fac"], 0.3, 0.7, 0.0, 1.0), tuple(c * (1 + blotch * 0.8) for c in mul), tuple(c * (1 - blotch) for c in mul))
    st = T.mix(1.0, base, mulv, "MULTIPLY")
    hs_ = T.n("ShaderNodeHueSaturation"); hs_.inputs["Saturation"].default_value = COAT_SAT; hs_.inputs["Hue"].default_value = 0.5
    T.l(st, hs_.inputs["Color"]); st = hs_.outputs[0]
    if end_soak:
        st = T.mix(endm, st, T.mix(1.0, st, end_mul or LAZ_END, "MULTIPLY"))
    col = T.mix(cm, base, st)
    if not (isinstance(wet, float) and wet == 0.0):
        col = T.mix(wet, col, T.mix(1.0, col, wet_mul or LAZ_WET, "MULTIPLY"))
    T.l(col, b.inputs["Base Color"])
    r_link = b.inputs["Roughness"].links[0].from_socket
    r = T.mixf(cm, r_link, 0.50)
    if not (isinstance(wet, float) and wet == 0.0):
        r = T.mixf(wet, r, wet_rough)
        if wet_gloss:
            T.l(T.math("MULTIPLY", wet, wet_coat), b.inputs["Coat Weight"])   # wet film (clear coat) only on the wet mask
            b.inputs["Coat IOR"].default_value = 1.38                         # thin oily film, not glass: less grazing glare
            # the film follows the grain: long low ripples along the fibres break the reflection into streaks
            tcc = T.n("ShaderNodeTexCoord"); mpc = T.n("ShaderNodeMapping")
            mpc.inputs["Scale"].default_value = (900.0, 900.0, 25.0); T.l(tcc.outputs["Object"], mpc.inputs[0])
            nzc = T.noise(mpc.outputs[0], 1.0, 3.0, 0.6)
            bpc = T.n("ShaderNodeBump"); bpc.inputs["Strength"].default_value = 0.35; bpc.inputs["Distance"].default_value = 0.0003
            T.l(nzc.outputs["Fac"], bpc.inputs["Height"]); T.l(bpc.outputs[0], b.inputs["Coat Normal"])
            b.inputs["Coat Roughness"].default_value = coat_rough if coat_rough is not None else (0.08 if wet_coat > 0.2 else 0.18)
    T.l(r, b.inputs["Roughness"])
    return m


# ------------------------------------------------------------------ brush (wooden handle, steel ferrule, bristle tufts)
BEECH = dict(early=srgb(214, 172, 128), late=srgb(194, 148, 104), knot=srgb(194, 148, 104),
             end_early=srgb(200, 160, 118), end_late=srgb(180, 138, 96), heart=srgb(255, 255, 255))


def _sdf_boxes(p, boxes, ground=None):
    d = np.full(len(p), 1e9)
    for lo, hi in boxes:
        lo = np.array(lo); hi = np.array(hi)
        q = np.maximum(lo - p, p - hi)
        out = np.linalg.norm(np.maximum(q, 0.0), axis=1) + np.minimum(q.max(1), 0.0)
        d = np.minimum(d, out)
    if ground is not None:
        d = np.minimum(d, p[:, 2] - ground)
    return d


def _grad(p, boxes, ground):
    e = 1e-4; g = np.zeros_like(p)
    for i in range(3):
        dp = np.zeros(3); dp[i] = e
        g[:, i] = (_sdf_boxes(p + dp, boxes, ground) - _sdf_boxes(p - dp, boxes, ground)) / (2 * e)
    n = np.linalg.norm(g, axis=1, keepdims=True)
    return g / np.maximum(n, 1e-9)


def brush(name, mouth, axis, wdir, boxes=(), ground=None, drag=(0, 0, 0), width=0.060, thick=0.013, blen=0.056,
          soak=0.6, wet=True, seed=1, handle_len=0.17, n_w=26, n_t=5, per_tuft=22, K=26, splay=0.05):
    """Flat 60 mm paint brush. mouth = centre of the ferrule mouth, axis = unit vector ferrule -> bristle tips,
    wdir = brush width direction. Bristles are hair curves grown step by step from the roots; near a surface (union
    of axis-aligned boxes + optional ground plane) they bend, slide along it (never through it) and are pushed toward
    drag: the tips splay against wood/steel like a brush pressed in work. Returns the handle object."""
    rnd = np.random.default_rng(seed)
    a = np.array(axis, float); a /= np.linalg.norm(a)
    w = np.array(wdir, float); w -= a * np.dot(w, a); w /= np.linalg.norm(w)
    nvec = np.cross(a, w)
    M = np.array(mouth, float)
    # ---- frame (local Z = toward the handle = -a)
    Mw = Matrix((tuple(w) + (0,), tuple(nvec) + (0,), tuple(-a) + (0,), (0, 0, 0, 1))).transposed()
    Mw.translation = Vector(M)
    root = bpy.data.objects.new(name, None); FL.link(root, COL); root.matrix_world = Mw
    # ferrule: brushed steel, 66 x 19 mm, 58 mm long, rounded; a trace of stain at the mouth
    fm, T = new_mat(name + "_ferrule"); b = T.b
    b.inputs["Metallic"].default_value = 1.0
    P, (x, y, z), _ = _sep(T)
    mp_ = T.n("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (2.0, 900.0, 900.0); T.l(P, mp_.inputs[0])
    nz = T.noise(mp_.outputs[0], 1.0, 6.0, 0.7)
    crimp = T.math("MAXIMUM", band(T, z, 0.034, 0.037, P, soft=0.0004), band(T, z, 0.040, 0.043, P, soft=0.0004))
    smear = band(T, z, None, 0.007, P, soft=0.001, rag=0.004, rag_scale=90.0)
    col = T.mix(smear, srgb(196, 198, 200), srgb(92, 60, 36))
    T.l(col, b.inputs["Base Color"])
    T.l(T.mixf(smear, T.maprange(nz.outputs["Fac"], 0.3, 0.7, 0.32, 0.46), 0.25), b.inputs["Roughness"])
    T.l(T.mixf(smear, 1.0, 0.0), b.inputs["Metallic"])
    bp = T.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; bp.inputs["Distance"].default_value = 0.0006
    T.l(T.math("ADD", T.math("MULTIPLY", nz.outputs["Fac"], 0.05), T.math("MULTIPLY", crimp, -1.0)), bp.inputs["Height"])
    T.l(bp.outputs[0], b.inputs["Normal"])
    me = beam_mesh(name + "_ferrule", 0.058, w=0.066, h=0.019, r=0.006, corner_seg=6, n_len=12)
    me.transform(Matrix.Translation((0, 0, 0.029))); me.materials.append(fm)
    fo = bpy.data.objects.new(name + "_ferrule", me); FL.link(fo, COL); fo.parent = root
    # handle: lacquered beech, neck -> paddle -> rounded end
    hm = wood(name + "_beech", BEECH, rough_side=0.32, tile=0.6, seed=0.2 + seed * 0.1, heart_r=0.0, checks=False, end_dust=False)
    hm.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.35
    L = handle_len
    me = beam_mesh(name + "_handle", L, w=0.026, h=0.013, r=0.0055, corner_seg=6, n_len=48)
    V = np.array([v.co[:] for v in me.vertices])
    t = (V[:, 2] + L / 2) / L                                    # 0 at the ferrule, 1 at the end
    sx = np.interp(t, [0, 0.12, 0.25, 0.55, 0.85, 0.96, 1.0], [0.92, 0.82, 0.86, 1.12, 1.05, 0.9, 0.62])
    sy = np.interp(t, [0, 0.12, 0.25, 0.55, 0.85, 0.96, 1.0], [1.20, 1.0, 1.0, 1.08, 1.0, 0.92, 0.7])
    V[:, 0] *= sx; V[:, 1] *= sy; V[:, 2] += L / 2 + 0.050
    me.vertices.foreach_set("co", V.ravel()); me.update(); me.materials.append(hm)
    ho = bpy.data.objects.new(name + "_handle", me); FL.link(ho, COL); ho.parent = root
    # ---- bristles (hair curves), roots inside the ferrule mouth, tufts
    roots, dirs, lens, tuft_id = [], [], [], []
    for i in range(n_w):
        for j in range(n_t):
            cu = (i + 0.5) / n_w - 0.5; cv = (j + 0.5) / n_t - 0.5
            cu = cu * (width - 0.002) + rnd.normal(0, 0.0004); cv = cv * (thick - 0.002) + rnd.normal(0, 0.0003)
            td = rnd.normal(0, splay, 2)
            for _ in range(per_tuft):
                du, dv = rnd.normal(0, 0.0008, 2)
                u_, v_ = cu + du, cv + dv
                roots.append(M + w * u_ + nvec * v_ - a * 0.004)
                d = a + w * (td[0] + rnd.normal(0, 0.012) + 0.06 * u_ / width) + nvec * (td[1] + rnd.normal(0, 0.012))
                dirs.append(d / np.linalg.norm(d))
                lens.append(blen * (1.0 - 0.10 * (2 * abs(v_) / thick) ** 2) * rnd.uniform(0.95, 1.03) + 0.004)
                tuft_id.append(i * n_t + j)
    pos = np.array(roots); dirv = np.array(dirs); lens = np.array(lens); N = len(pos)
    rad = 0.00011
    pts = np.zeros((N, K, 3)); pts[:, 0] = pos
    dragv = np.array(drag, float)
    boxes = [(np.array(lo), np.array(hi)) for lo, hi in boxes]
    for k in range(1, K):
        ds = (lens / (K - 1))[:, None]
        if boxes or ground is not None:
            d = _sdf_boxes(pos, boxes, ground); n = _grad(pos, boxes, ground)
            wgt = np.clip(1.0 - (d - rad) / 0.010, 0.0, 1.0) ** 2
            into = np.sum(dirv * n, axis=1)
            dirv = dirv - n * (np.minimum(into, 0.0) * wgt)[:, None]
            dirv = dirv + dragv[None, :] * (0.5 * wgt)[:, None]
            dirv /= np.linalg.norm(dirv, axis=1, keepdims=True)
        new = pos + dirv * ds
        if boxes or ground is not None:
            d2 = _sdf_boxes(new, boxes, ground)
            bad = d2 < rad * 1.5
            if bad.any():
                n2 = _grad(new[bad], boxes, ground)
                new[bad] += n2 * (rad * 1.5 - d2[bad])[:, None]
                dv = new - pos; dirv = dv / np.maximum(np.linalg.norm(dv, axis=1, keepdims=True), 1e-9)
        pos = new; pts[:, k] = pos
    # light smoothing (keeps roots), re-project out of the surfaces
    for _ in range(3):
        pts[:, 1:-1] = 0.5 * pts[:, 1:-1] + 0.25 * (pts[:, :-2] + pts[:, 2:])
        if boxes or ground is not None:
            flat = pts.reshape(-1, 3); d3 = _sdf_boxes(flat, boxes, ground); bad = d3 < rad * 1.2
            if bad.any():
                flat[bad] += _grad(flat[bad], boxes, ground) * (rad * 1.2 - d3[bad])[:, None]
            pts = flat.reshape(N, K, 3)
    cv = bpy.data.hair_curves.new(name + "_bristles"); cv.add_curves([K] * N)
    cv.position_data.foreach_set("vector", pts.reshape(-1).astype(np.float32))
    r = cv.attributes.get("radius") or cv.attributes.new("radius", "FLOAT", "POINT")
    tt = np.linspace(0, 1, K)
    rr = (rad * (1.0 - 0.6 * tt ** 2))[None, :].repeat(N, 0)
    r.data.foreach_set("value", rr.reshape(-1).astype(np.float32))
    bm_, T = new_mat(name + "_bristle_m"); b = T.b
    hi_ = T.n("ShaderNodeHairInfo")
    soaked = T.maprange(hi_.outputs["Intercept"], 1.0 - soak - 0.10, 1.0 - soak + 0.08) if wet else 0.0
    rnd_ = T.maprange(hi_.outputs["Random"], 0.0, 1.0, 0.0, 0.25)
    natural = T.mix(rnd_, srgb(222, 204, 168), srgb(196, 172, 132))
    col = T.mix(soaked, natural, srgb(92, 60, 36)) if wet else natural
    T.l(col, b.inputs["Base Color"])
    T.l(T.mixf(soaked, 0.42, 0.22) if wet else T.n("ShaderNodeValue").outputs[0], b.inputs["Roughness"])
    if not wet:
        b.inputs["Roughness"].default_value = 0.45
    b.inputs["Specular IOR Level"].default_value = 0.6
    cv.materials.append(bm_)
    co = bpy.data.objects.new(name + "_bristles", cv); FL.link(co, COL)
    return root


# ------------------------------------------------------------------ props
def stain_tin(name, loc, r=0.058, h=0.105, lid_loc=None):
    """Open 0.75 l tin of stain: tin-plate can (open top, rolled rim), plain kraft paper label (no text, no brand),
    dark glossy stain inside, two runs down the side."""
    tinm = plain(name + "_tinplate", srgb(176, 178, 180), rough=0.28, metal=1.0, noise_bump=0.05)
    bm_ = bmesh.new(); bmesh.ops.create_cone(bm_, cap_ends=True, segments=64, radius1=r, radius2=r, depth=h)
    top = [f for f in bm_.faces if f.normal.z > 0.9]; bmesh.ops.delete(bm_, geom=top, context="FACES")
    me = bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(tinm)
    o = bpy.data.objects.new(name, me); o.location = (loc[0], loc[1], loc[2] + h / 2); FL.link(o, COL)
    so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.0005
    bpy.ops.mesh.primitive_torus_add(major_radius=r - 0.0002, minor_radius=0.0016, location=(loc[0], loc[1], loc[2] + h), major_segments=64, minor_segments=8)
    ri = bpy.context.active_object; ri.data.materials.append(tinm); FL.link(ri, COL)
    for c in list(ri.users_collection):
        if c != COL:
            c.objects.unlink(ri)
    lab, T = new_mat(name + "_label"); b = T.b
    P, (x, y, z), _ = _sep(T)
    run = m_and(T, band(T, T.math("ARCTAN2", y, x), 0.5, 0.58, P, soft=0.01, rag=0.01, rag_scale=40.0),
                band(T, z, -0.03, 0.05, P, soft=0.004))
    T.l(T.mix(run, srgb(198, 170, 128), srgb(110, 72, 42)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    FL.cyl(name + "_label", r + 0.0006, h * 0.62, (loc[0], loc[1], loc[2] + h * 0.47), lab, COL, seg=64)
    liq = plain(name + "_liquid", srgb(70, 44, 26), rough=0.05, spec=0.6)
    FL.cyl(name + "_liquid", r - 0.0008, 0.004, (loc[0], loc[1], loc[2] + h - 0.022), liq, COL, seg=64)
    if lid_loc:
        FL.cyl(name + "_lid", r + 0.002, 0.006, lid_loc, tinm, COL, seg=64)
    return o


def prop_post(name, x, y, z_top, mat, w=0.07):
    """Temporary timber prop (stempel) standing on the slab, a 45 x 95 head board under the supported beam."""
    beam(name + "_head", 0.30, (x, y, z_top - 0.0225), mat, rot=(math.radians(90), 0, 0), w=0.095, h=0.045, r=0.0015)
    hgt = z_top - 0.045
    beam(name, hgt, (x, y, hgt / 2), mat, rot=(0, 0, math.radians(3)), w=w, r=0.002)


def trestle(name, x, y, top_z, mat, length=0.80, rail=0.09, leg_w=0.07, leg_t=0.045, splay=12.0, rot_z=90.0):
    """Carpenter's trestle (kozioł): 90 x 90 rail, four 45 x 70 legs fixed to the rail sides, splayed sideways;
    leg tops are cut flush with the rail top, feet cut flat on the floor (boolean cuts on simple prisms).
    Built along local x, then turned by rot_z (90 = rail along world y, across a beam lying along x)."""
    root = bpy.data.objects.new(name, None); FL.link(root, COL)
    parts = [beam(name + "_rail", length, (0, 0, top_z - rail / 2), mat, rot=(0, math.radians(90), 0), w=rail, r=0.002)]
    cut = FL.box(name + "_cut", (3, 3, 2), (0, 0, top_z + 1.0), mat, COL, bevel=0); cut.hide_render = True; cut.hide_viewport = True
    cut2 = FL.box(name + "_cut2", (3, 3, 2), (0, 0, -1.0), mat, COL, bevel=0); cut2.hide_render = True; cut2.hide_viewport = True
    parts += [cut, cut2]
    sp = math.radians(splay)
    hl = (top_z + 0.04) / math.cos(sp)
    for sxk, xo in enumerate((-length / 2 + 0.11, length / 2 - 0.11)):
        for sy in (-1, 1):
            zc = (top_z + 0.02) / 2
            yc = sy * (rail / 2 + leg_t / 2 + 0.0012 + math.tan(sp) * (top_z - zc))
            lg = beam(f"{name}_leg{sxk}{sy}", hl, (xo, yc, zc), mat, rot=(sy * sp, 0, 0), w=leg_w, h=leg_t, r=0.0015)
            for c in (cut, cut2):
                bo = lg.modifiers.new("cut", "BOOLEAN"); bo.operation = "DIFFERENCE"; bo.object = c; bo.solver = "EXACT"
            parts.append(lg)
    for o in parts:
        o.parent = root
    root.location = (x, y, 0); root.rotation_euler = (0, 0, math.radians(rot_z))
    return top_z


# ------------------------------------------------------------------ garden + pergola set (warm day)
def day_sky(energy=4.4, elev=34.0, az=300.0):
    world("brick_factory_01", 0.5, rot_deg=110, sky=dict(sky_type="NISHITA", sun_elevation=math.radians(elev), sun_rotation=math.radians(az - 90),
                                                         altitude=150.0, air_density=1.0, dust_density=1.4, _strength=0.14, sun_disc=False))
    return sun(energy, elev, az, color=srgb(255, 236, 216), angle=1.4)          # warm day, ~5200 K (round 2: less orange)


def garden_set(sun_kw=None, grass=None):
    """Same premium Polish garden as RVN-0001 shot G (house, hedges, hydrangeas, fences, trees, neighbours), but a
    warm DAY sun; terrace slab top exactly at z = 0 so the Stopa plates (z 0..2 mm) stand ON the slabs."""
    day_sky(**(sun_kw or {}))
    if grass is None:
        grass = os.environ.get("P_GRASS", "1") == "1"
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), mown_lawn(), bevel=0)
    polish_house("g_house", 0.3, 5.45 + 4.5, 0.0, W=12.5, D=9.0,
                 openings=[(-4.4, 0.9, 1.4, 1.5), (4.6, 0.9, 1.6, 1.5), (-3.8, 3.35, 1.5, 1.45), (0.0, 3.35, 2.4, 1.45), (3.8, 3.35, 1.5, 1.45)],
                 door=(-0.3, 0.02, 4.0, 2.3), furnish=True)
    neighbourhood(fences=[((-12.0, -16.0), (-12.0, 18.0)), ((13.0, 18.0), (13.0, -16.0)), ((-12.0, -16.0), (13.0, -16.0))],
                  trees=[(-14.5, -6.0, 1.2), (-15.0, 3.0, 1.3), (-14.0, 12.0, 1.1), (-17.5, -13.0, 1.2), (15.5, -8.0, 1.2), (16.0, 2.0, 1.1),
                         (15.0, 11.0, 1.3), (-4.0, 22.0, 1.2), (6.0, 23.0, 1.1), (-9.5, 16.0, 1.5), (10.5, 15.0, 1.5),
                         (-6.0, -19.0, 1.2), (3.0, -20.0, 1.3), (9.0, -18.5, 1.1)],
                  houses=[(-24.0, 4.0, -90.0), (24.0, -2.0, 90.0)])
    if grass:
        lawn_grass(0.0, -6.3, 4.6, 2.5, 0, 94, avoid=[(0.0, 0.9, 2.45, 4.75)], density=1800.0)
        lawn_grass(-4.3, -1.0, 1.9, 5.0, 0, 93, avoid=[(0.0, 0.9, 2.45, 4.75)], density=900.0)
    rbox("g_terrace", (4.6, 9.2, 0.08), (0.0, 0.9, -0.04), slabs_mat("slabs_g"), bevel=0.004)
    rbox("g_edge", (4.76, 9.36, 0.06), (0.0, 0.9, -0.05), plain("g_edge_m", srgb(150, 148, 144), 0.8, noise_bump=0.4), bevel=0.003)
    leaf_hedge("g_hedge_l", (-6.5, -11.0), (-6.5, 9.0), height=1.8, depth=0.9, density=650, seed=51)
    leaf_hedge("g_hedge_r", (7.5, 9.0), (7.5, -11.0), height=1.8, depth=0.9, density=650, seed=52)
    flw = [plain("g_fl_a", srgb(236, 230, 216), rough=0.7), plain("g_fl_b", srgb(220, 190, 204), rough=0.7)]
    for k in range(6):
        leaf_ball(f"g_hydr_{k}", (-5.75, -6.0 + 2.2 * k, 0.1), 0.45, n=1800, flowers=[flw[k % 2]], seed=60 + k)
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -100))
        for k, (x, y, sc) in enumerate(((-9.5, 3.0, 1.2), (10.0, -2.0, 1.1), (-6.0, 16.0, 1.2), (8.5, 16.0, 1.1), (-8.5, -9.0, 1.0))):
            instance(tr, (x, y, 0), rot=(0, 0, k * 1.9), scale=sc)
    except Exception as e:
        print("WARN trees", e)


def pergola(timber_mat):
    """The validated film pergola (FL.build_pergola: exact STEP meshes + layout.json, wood screws in the holes),
    roof sheets removed (owner rule). timber_mat(name) -> material for each timber piece."""
    FL.build_pergola("PERGOLA")
    for o in [o for o in bpy.data.objects if o.name.startswith("SHEET_")]:
        bpy.data.objects.remove(o, do_unlink=True)
    pc = powder_coat(neutral=2)
    for nd in pc.node_tree.nodes:                     # macro shots: the up-face dust trace of powder_coat() reads as white
        if nd.type == "MAP_RANGE" and abs(nd.inputs[4].default_value - 0.35) < 1e-6:   # blotches at 85 mm -> fainter
            nd.inputs[4].default_value = 0.10
    zinc = plain("screw_zinc_matte", srgb(118, 120, 122), rough=0.46, metal=0.85, noise_bump=0.1)   # review Zh3: not chrome
    for o in bpy.data.collections["PERGOLA"].all_objects:
        if o.type != "MESH":
            continue
        if o.name.startswith("SCREW_"):
            for ms in o.material_slots:
                ms.material = zinc
            continue
        for ms in o.material_slots:
            if ms.material and ms.material.name.startswith("RIVON_black_powder_coat"):
                ms.material = pc
            elif ms.material and ms.material.name.startswith("pine_planed"):
                ms.material = timber_mat(o.name)
    return pc


def remove_screws_near(points, tol=0.004):
    for o in [o for o in bpy.data.objects if o.name.startswith("SCREW_")]:
        p = o.matrix_world.translation
        for q in points:
            if (p - Vector(q)).length < tol:
                bpy.data.objects.remove(o, do_unlink=True); break


def obj_coat_all(name, seed, wet_fn=None):
    """Pine for a pergola timber piece; coated (dry) on everything, optional wet mask builder."""
    m = wood(f"pine_{name}", seed=seed)
    return coat(m, lambda T: (1.0, wet_fn(T) if wet_fn else 0.0))


# ------------------------------------------------------------------ round-2 helpers
def glint_card(name, loc, target, energy, size, size_y, receivers=None):
    """Area light that only shows in reflections (no diffuse light, invisible to the camera): a soft 'sky window'
    for the wet film / the satin RAL 9005 edges. receivers: light linking - only these objects see it (e.g. the wet
    timber, so the black steel next to it is not washed out)."""
    o = area(name, loc, target, energy, size, srgb(250, 250, 252), size_y=size_y)
    o.visible_diffuse = False; o.visible_glossy = True; o.visible_camera = False
    if receivers:
        rc = bpy.data.collections.new(name + "_receivers")
        for r in receivers:
            rc.objects.link(r)
        o.light_linking.receiver_collection = rc
    return o


def mirror_point(p, cam, dist=1.2):
    """Point in the mirror direction of the camera seen from p on a horizontal surface."""
    v = Vector(cam) - Vector(p); r = Vector((-v.x, -v.y, v.z)).normalized()
    return tuple(Vector(p) + r * dist)


XRAY_HIDE = []          # visible timber pieces that contain an x-ray volume: removed (not held out) in the x-ray pass


def xray_box(name, lo, hi, seed=0.5, container=None):
    """Hidden timber shown ONLY in the x-ray pass (P_XRAY_PASS=1): raw pine, exact CAD extents. Never rendered in the
    main pass; the steel is never cut or changed - the layer is composited over the normal frame."""
    lo = np.array(lo); hi = np.array(hi); c = (lo + hi) / 2; sz = hi - lo
    ax = int(np.argmax(sz))
    rot = {0: (0, math.radians(90), 0), 1: (math.radians(90), 0, 0), 2: (0, 0, 0)}[ax]
    other = [sz[i] for i in range(3) if i != ax]
    m = wood("xray_raw_" + name, seed=seed, checks=False, end_dust=False)
    o = beam("XRAY_" + name, float(sz[ax]), tuple(c), m, rot=rot, w=float(other[0]), h=float(other[1]), r=0.0008)
    o.hide_render = not XRAY
    if container:
        XRAY_HIDE.append(container)
    return o


XRAY = os.environ.get("P_XRAY_PASS") == "1"


def timber_box(name, lo, hi, mat):
    """Planed timber piece with exact extents (lo/hi world corners), long axis = the largest extent."""
    lo = np.array(lo); hi = np.array(hi); c = (lo + hi) / 2; sz = hi - lo
    ax = int(np.argmax(sz))
    rot = {0: (0, math.radians(90), 0), 1: (math.radians(90), 0, 0), 2: (0, 0, 0)}[ax]
    other = [sz[i] for i in range(3) if i != ax]
    return beam(name, float(sz[ax]), tuple(c), mat, rot=rot, w=float(other[0]), h=float(other[1]), r=0.0008)


def split_visible(orig, lo, hi):
    """Replace a layout timber piece by its VISIBLE part only (same material, same world extents along the cut), so
    the x-ray pass can hold the visible part out while the hidden part (xray_box) shows through the lifted steel."""
    o = bpy.data.objects[orig]; m = o.material_slots[0].material
    bpy.data.objects.remove(o, do_unlink=True)
    return timber_box(orig + "_vis", lo, hi, m)


def stroke_mask(T, u, v, u0, u1, v0, v1, P, streak=900.0, feather=0.03, seed=1.0, edge=0.0025):
    """A brush stroke: along u (stroke direction) from u0 to u1, across v from v0 to v1. Edges along the stroke are
    straight with bristle streaks (comb-like, constant along u), the stroke end runs out in dry-brush streaks
    (each bristle line ends at its own length). No wavy 'water stain' outline."""
    s1 = T.noise(T.comb(T.math("MULTIPLY", v, streak), seed, 0.0), 1.0, 2.0, 0.5).outputs["Fac"]
    s2 = T.noise(T.comb(T.math("MULTIPLY", v, streak * 0.37), seed + 3.3, 0.0), 1.0, 2.0, 0.5).outputs["Fac"]
    vv = T.math("MULTIPLY_ADD", T.math("SUBTRACT", s1, 0.5), 2 * edge, v)
    across = T.math("MULTIPLY", T.maprange(vv, v0 - 0.0006, v0 + 0.0006), T.maprange(vv, v1 + 0.0006, v1 - 0.0006))
    uend = T.math("MULTIPLY_ADD", T.math("SUBTRACT", s2, 0.5), 2 * feather, u1)
    along = T.math("MULTIPLY", T.maprange(u, u0 - 0.001, u0 + 0.001), T.maprange(T.math("SUBTRACT", u, uend), 0.004, -0.004))
    return T.math("MULTIPLY", across, along)


def construction_prop(name, x, y, z_top):
    """Temporary prop that cannot be mistaken for a pergola post (review Zh2): unplaned grey construction timber
    45 x 95 on edge, a short head plank under the beam."""
    gm = wood(name + "_grey", dict(early=srgb(170, 162, 150), late=srgb(140, 132, 120), knot=srgb(110, 100, 90),
                                   end_early=srgb(176, 164, 146), end_late=srgb(150, 138, 120), heart=srgb(255, 255, 255)),
              rough_side=0.88, seed=0.9, checks=False, end_dust=False)
    beam(name + "_head", 0.28, (x, y, z_top - 0.0225), gm, rot=(math.radians(90), 0, 0), w=0.095, h=0.045, r=0.0005)
    hgt = z_top - 0.045
    beam(name, hgt, (x, y, hgt / 2), gm, rot=(0, 0, math.radians(90)), w=0.045, h=0.095, r=0.0005)


# ------------------------------------------------------------------ shots
def shot_P1():
    """S1 hook: assembled RAW pergola; the brush has pushed stain along the top of end beam A into the corner: 13 cm
    of wet, glossy stroke behind it ends exactly at the steel; bristles fan against the arm mouth of Trojak C1.
    S1b = the same frame + x-ray layer of the hidden 203 mm of raw timber inside the arm (composited)."""
    az_ = float(os.environ.get("P1AZ", "60")); garden_set(dict(energy=4.8, elev=float(os.environ.get("P1EL", "50")), az=az_))
    mx = ARM_MOUTH_X
    def tm(nm):
        m = wood(f"pine_{nm}", seed=0.61)
        if nm == "BEAM_END_A":
            def bld(T):
                P, (x, y, z), (nx, ny, nz) = _sep(T, "world")
                st = stroke_mask(T, x, y, mx - 0.01, mx + 0.135, BEAM_Y - 0.034, BEAM_Y + 0.034, P, streak=700.0, feather=0.035, seed=2.0)
                return 0.0, m_and(T, face(T, nz, 1.0), st)
            coat(m, bld, wet_coat=float(os.environ.get("P1COAT", "0.25")), wet_rough=0.30, wet_mul=srgb(132, 120, 100), coat_rough=float(os.environ.get("P1CR", "0.2")))
        return m
    pergola(tm)
    vis = split_visible("BEAM_END_A", (mx, _ea[0][1], _ea[0][2]), _ea[1])
    xray_box("endA", (_ea[0][0], _ea[0][1], _ea[0][2]), (mx, _ea[1][1], _ea[1][2]), seed=0.61)
    S.frame_start, S.frame_end = 1, 90
    beam_box = ((-1.653, -2.997, 2.503), (1.653, -2.903, BEAM_TOP))
    arm_box = ((-1.75, -3.0, 2.5), (mx, -2.9, 2.6))
    brush("brush_p1", (mx + 0.046, BEAM_Y + 0.003, BEAM_TOP + 0.030), (-0.72, 0.0, -0.69), (0, 1, 0),
          boxes=[beam_box, arm_box], drag=(-0.7, 0.0, 0.35), seed=3, width=0.068, thick=0.015, blen=0.048, soak=0.7,
          n_w=30, n_t=6, per_tuft=20, splay=0.07)
    tgt = (mx + 0.020, BEAM_Y - 0.020, BEAM_TOP + 0.006)
    cx, cy, cz = (float(v) for v in os.environ.get("P1CAM", "0.62,-0.20,0.25").split(","))
    cam = (mx + cx, BEAM_Y + cy, BEAM_TOP + cz)
    camera([(1, cam, tgt, 85), (90, (mx + cx * 0.9, BEAM_Y + cy * 0.9, BEAM_TOP + cz * 0.9), tgt, 85)], fstop=4.0)
    c = (mx + 0.11, BEAM_Y, BEAM_TOP)
    if float(os.environ.get("P1GLINT", "0")) > 0:            # off by default: even a faint card turns the film grey
        glint_card("p1_glint", mirror_point(c, cam, 1.3), c, float(os.environ.get("P1GLINT", "0")), float(os.environ.get("P1GW", "0.6")), 0.07, receivers=[vis])


def shot_P2():
    """S2: corner C1 on its post; end beam A slid OUT of its arm along x by 300 mm (screws out first) and resting on a
    temporary prop. Outside after assembly = coated (dry satin); the 203 mm that sat in the arm = raw. Light reaches
    into the open arm mouth. The far end (and corner C2) never appear in S2."""
    garden_set(dict(energy=4.4, elev=36.0, az=25.0))
    PULL = 0.300
    pergola(lambda nm: obj_coat_all(nm, 0.61))
    bpy.data.objects.remove(bpy.data.objects["BEAM_END_A"], do_unlink=True)
    remove_screws_near([(-1.500, -2.950, 2.501), (-1.550, -2.901, 2.55025)], tol=0.01)
    x0 = _ea[0][0] + PULL; x1 = 1.40
    L = x1 - x0
    palk = dict(PINE); palk["knot"] = PINE["late"]
    m = wood("pine_endA_pulled", palk, seed=0.61, checks=False)
    mono_rings(m, 0.072, -0.118, 0.0044, ecc_amt=0.2, ecc_dir=2.0, seed=0.4)
    coat(m, lambda T: (band(T, _sep(T)[1][2], -L / 2 + END_DEPTH, None, _sep(T)[0], soft=0.0006, rag=0.0012, rag_scale=80.0), 0.0))
    beam("BEAM_END_A_pulled", L, ((x0 + x1) / 2, BEAM_Y, BEAM_Z), m, r=0.0008)
    construction_prop("prop_a", x0 + 0.42, BEAM_Y, 2.503)
    construction_prop("prop_b", x1 - 0.35, BEAM_Y, 2.503)
    S.frame_start, S.frame_end = 1, 180
    tx, ty, tz = (float(v) for v in os.environ.get("P2TGT", "0.06,0.0,0.0").split(","))
    tgt = (x0 + tx, BEAM_Y + ty, BEAM_Z + tz)
    cx, cy, cz = (float(v) for v in os.environ.get("P2CAM", "0.604,-0.314,0.168").split(","))
    cam = (x0 + cx, BEAM_Y + cy, BEAM_Z + cz)
    lens = float(os.environ.get("P2LENS", "50"))
    camera([(1, cam, tgt, lens), (180, (x0 + cx * 0.95, BEAM_Y + cy * 0.95, BEAM_Z + cz * 0.95), tgt, lens)], fstop=5.6)
    # light INTO the open arm (light-linked to the Trojak only, so the timber is not washed out): the inner walls and
    # the 2 mm wall ends read as an opening, not a closed black box
    tro = [o for o in bpy.data.objects if o.name.startswith("TROJAK_C1_s")]
    a_ = area("p2_into_arm", (ARM_MOUTH_X + 0.30, BEAM_Y - 0.02, BEAM_Z + 0.16), (ARM_MOUTH_X - 0.20, BEAM_Y, BEAM_Z - 0.03), 70, 0.12, srgb(255, 246, 236))
    rc = bpy.data.collections.new("p2_arm_receivers")
    for o in tro:
        rc.objects.link(o)
    a_.light_linking.receiver_collection = rc
    g_ = glint_card("p2_glint", (ARM_MOUTH_X + 0.2, BEAM_Y - 0.9, BEAM_Z + 0.9), (ARM_MOUTH_X - 0.1, BEAM_Y, BEAM_Z), 40, 1.0, 0.5, receivers=tro)


def shot_P3():
    """S3 / S3a: Stopa C1. The post above the socket is coated (painted after assembly) - in S3 the brush has just
    painted down the +x face: a wet stroke stops exactly at the steel rim, bristles fan on the rim. S3a (no brush, no wet
    stroke, P3_NOWET=1) + x-ray pass: the hidden 150 mm of raw post inside the socket. Logo cut-outs show the raw wood."""
    garden_set(dict(energy=float(os.environ.get("P3E", "3.2")), elev=40.0, az=float(os.environ.get("P3AZ", "-50"))))
    nowet = os.environ.get("P3_NOWET") == "1"
    def tm(nm):
        m = wood(f"pine_{nm}", seed=0.61)
        if nm == "POST_C1":
            def bld(T):
                P, (x, y, z), (nx, ny, nz) = _sep(T, "world")
                dry = band(T, z, STOPA_TOP + 0.0005, None, P, soft=0.0003)           # painted only down to the rim; inside = raw
                if nowet:
                    return dry, 0.0
                st = stroke_mask(T, z, x, STOPA_TOP + 0.0005, STOPA_TOP + 0.24,                 # sharp at the rim, dry-brush end up
                                 _pc[0][0] - 0.004, _pc[1][0] + 0.004, P, streak=700.0, feather=0.03, seed=4.0)   # whole face: several strokes
                return dry, m_and(T, face(T, ny, -1.0), st)
            coat(m, bld, wet_coat=0.38, wet_rough=0.22, wet_mul=srgb(150, 140, 134))
        elif nm.startswith("POST_") or nm.startswith("BEAM_") or nm.startswith("RAFTER_"):
            coat(m, lambda T: (1.0, 0.0))
        return m
    pergola(tm)
    split_visible("POST_C1", (_pc[0][0], _pc[0][1], STOPA_TOP), _pc[1])
    xray_box("post_in_stopa", (_pc[0][0], _pc[0][1], _pc[0][2]), (_pc[1][0], _pc[1][1], STOPA_TOP), seed=0.61)
    S.frame_start, S.frame_end = 1, 60
    px = _pc[1][0]
    post_box = ((_pc[0][0], _pc[0][1], STOPA_TOP - 0.01), (_pc[1][0], _pc[1][1], 0.6))
    sock_box = ((-1.75, -3.0, 0.0), (-1.65, -2.9, STOPA_TOP))
    if not nowet:
        fy = _pc[0][1]                                     # the -y face of the post (the logo side of the Stopa)
        brush("brush_p3", (px - 0.019, fy - 0.022, STOPA_TOP + 0.040), (0.0, 0.36, -0.93), (1, 0, 0),
              boxes=[post_box, sock_box], ground=0.0, drag=(0.0, 0.2, -0.5), seed=5, width=0.050, thick=0.014, blen=0.046,
              soak=0.7, n_w=30, n_t=6, per_tuft=20, splay=0.07)
    tx, ty, tz = (float(v) for v in os.environ.get("P3TGT", "-0.040,-0.05,-0.060").split(","))
    tgt = (px + tx, BEAM_Y + ty, STOPA_TOP + tz)
    cx, cy, cz = (float(v) for v in os.environ.get("P3CAM", "0.30,-0.55,0.06").split(","))
    cam = (px + cx, BEAM_Y + cy, STOPA_TOP + cz)
    camera([(1, cam, tgt, 70), (60, (px + cx * 0.94, BEAM_Y + cy * 0.94, STOPA_TOP + cz * 0.94), tgt, 70)], fstop=6.3)
    glint_card("p3_glint", (px + 0.6, BEAM_Y - 0.3, STOPA_TOP + 0.9), (px - 0.05, BEAM_Y, STOPA_TOP), 300, 0.8, 0.5)
    f_ = area("p3_fill", (px + 0.5, BEAM_Y - 0.6, 0.35), (px - 0.05, BEAM_Y, 0.08), 70, 0.9, srgb(255, 246, 236))
    f_.visible_glossy = False
    rc = bpy.data.collections.new("p3_fill_receivers")                 # the fill lifts only the steel, not the timber
    for o in bpy.data.objects:
        if o.name.startswith("STOPA_C1") or o.name.startswith("SCREW_"):
            rc.objects.link(o)
    f_.light_linking.receiver_collection = rc


WS_BEAM = dict(x0=-1.30, x1=0.80, y=-1.60, top=0.70)        # P4/P5/P6A: beams on trestles on the terrace (before assembly)


def _site_set(sun_kw=None):
    garden_set(sun_kw or dict(energy=4.6, elev=40.0, az=-25.0))
    B = WS_BEAM
    tm_ = wood("trestle_pine", seed=0.17, checks=False, end_dust=False)
    trestle("tr_a", B["x0"] + 0.35, B["y"], B["top"], tm_)
    trestle("tr_b", B["x1"] - 0.55, B["y"], B["top"], tm_)
    return B


def shot_P4():
    """S4 pass 1 of 4 (top face): low 3/4 along the beam, brush large in the foreground, stroke toward the camera;
    the rest of the beam still raw (the side, bottom and end passes follow as short cuts in the animatic)."""
    B = _site_set(dict(energy=4.4, elev=40.0, az=float(os.environ.get("P4AZ", "25"))))
    L = B["x1"] - B["x0"]; xc = (B["x0"] + B["x1"]) / 2; top = B["top"] + BEAM
    BR = 0.42                                                  # brush mouth this far from the near (+x) end
    m = wood("pine_ws", seed=0.42, checks=False)
    mono_rings(m, 0.070, -0.110, 0.0042, ecc_amt=0.2, ecc_dir=2.2, seed=0.6)
    def bld(T):
        Pw, (xw, yw, zw), (nxw, nyw, nzw) = _sep(T, "world")
        topf = face(T, nzw, 1.0)
        st = stroke_mask(T, T.math("MULTIPLY", xw, -1.0), yw, -(B["x1"] - BR + 0.02), -(B["x0"] + 0.06),
                         B["y"] - 0.045, B["y"] + 0.045, Pw, streak=500.0, feather=0.05, seed=6.0)
        wet = m_and(T, topf, st, band(T, xw, B["x1"] - BR - 0.75, None, Pw, soft=0.15))      # the newest 0.75 m still wet
        dry = m_and(T, topf, st)
        return dry, wet
    coat(m, bld, wet_coat=0.12, wet_rough=0.32, wet_mul=srgb(176, 164, 150), coat_rough=0.3)
    beam("beam_ws", L, (xc, B["y"], B["top"] + BEAM / 2), m, r=0.0018)
    stain_tin("tin", (B["x1"] - 0.20, B["y"] + 0.36, 0.0), lid_loc=(B["x1"] + 0.05, B["y"] + 0.45, 0.003))
    bbox = ((B["x0"], B["y"] - BEAM / 2, B["top"]), (B["x1"], B["y"] + BEAM / 2, top))
    # stroke pulled toward +x (toward the camera): the handle leans toward the camera and leaves the frame
    Mb = (B["x1"] - BR, B["y"] + 0.002, top + 0.034)
    brush("brush_p4", Mb, (-0.60, -0.10, -0.79), (0, 1, 0), boxes=[bbox], drag=(-0.7, 0.0, 0.0), seed=7,
          width=0.068, thick=0.015, blen=0.048, soak=0.7, n_w=30, n_t=6, per_tuft=20, splay=0.06)
    S.frame_start, S.frame_end = 1, 150
    cx, cy, cz = (float(v) for v in os.environ.get("P4CAM", "0.30,0.20,0.20").split(","))
    tx, ty, tz = (float(v) for v in os.environ.get("P4TGT", "-0.25,-0.07,-0.10").split(","))
    lens = float(os.environ.get("P4LENS", "40"))
    cam = (Mb[0] + cx, Mb[1] + cy, Mb[2] + cz); tgt = (Mb[0] + tx, Mb[1] + ty, Mb[2] + tz)
    camera([(1, cam, tgt, lens), (150, (cam[0] + 0.02, cam[1] + 0.01, cam[2]), tgt, lens)], fstop=5.0)


def shot_P5():
    """S5: macro at the raw (-x) end: ONE stroke across the end grain (vertical pass) and the SAME stroke along the
    face beside it. End grain soaks: darker and matte; the face stroke lighter with a little sheen."""
    B = _site_set(dict(energy=4.6, elev=36.0, az=-150.0))       # sun from -x/-y: end face and front face both lit
    L = B["x1"] - B["x0"]; xc = (B["x0"] + B["x1"]) / 2
    m = wood("pine_ws", seed=0.42, checks=False)
    mono_rings(m, 0.070, -0.110, 0.0042, ecc_amt=0.2, ecc_dir=2.2, seed=0.6)
    def bld(T):
        Pw, (xw, yw, zw), (nxw, nyw, nzw) = _sep(T, "world")
        endf = face(T, nxw, -1.0); front = face(T, nyw, -1.0)
        zb = (B["top"] + 0.022, B["top"] + 0.078)
        endp = m_and(T, endf, stroke_mask(T, T.math("MULTIPLY", zw, -1.0), yw, -(B["top"] + BEAM - 0.003), -(B["top"] + 0.012),
                                          B["y"] - 0.040, B["y"] + 0.020, Pw, streak=650.0, feather=0.012, seed=8.0))
        frp = m_and(T, front, stroke_mask(T, xw, zw, B["x0"] - 0.01, B["x0"] + 0.150, zb[0], zb[1], Pw, streak=650.0,
                                          feather=0.03, seed=9.0))
        return endp, frp
    coat(m, bld, wet_coat=0.12, wet_rough=0.38, wet_mul=srgb(236, 232, 228), end_mul=srgb(150, 138, 128))
    beam("beam_ws", L, (xc, B["y"], B["top"] + BEAM / 2), m, r=0.0018)
    S.frame_start, S.frame_end = 1, 150
    tgt = (B["x0"] + 0.020, B["y"] - 0.030, B["top"] + 0.048)
    camera([(1, (B["x0"] - 0.20, B["y"] - 0.40, B["top"] + 0.16), tgt, 100), (150, (B["x0"] - 0.19, B["y"] - 0.385, B["top"] + 0.155), tgt, 100)], fstop=6.3)


def shot_P6():
    """S6: camera on the beam axis, behind and above it: the dry, matte coated beam (same coat as S2) leads in
    perspective to the open arm mouth of Trojak C1; light reaches inside the arm. Pose before seating (75 mm)."""
    garden_set(dict(energy=4.6, elev=30.0, az=-5.0))
    pergola(lambda nm: obj_coat_all(nm, 0.61))
    bpy.data.objects.remove(bpy.data.objects["BEAM_END_A"], do_unlink=True)
    remove_screws_near([(-1.500, -2.950, 2.501), (-1.550, -2.901, 2.55025)], tol=0.01)
    GAP = 0.075
    x0 = ARM_MOUTH_X + GAP; x1 = 1.40; L = x1 - x0
    m = wood("pine_endA_dry", seed=0.61)
    coat(m, lambda T: (1.0, 0.0))
    beam("BEAM_END_A_in", L, ((x0 + x1) / 2, BEAM_Y, BEAM_Z + 0.0005), m, r=0.0008)
    construction_prop("prop_a", x0 + 0.70, BEAM_Y, 2.5035)
    construction_prop("prop_b", x1 - 0.35, BEAM_Y, 2.5035)
    S.frame_start, S.frame_end = 1, 120
    cx, cy, cz = (float(v) for v in os.environ.get("P6CAM", "0.62,-0.07,0.21").split(","))
    tgt = (ARM_MOUTH_X - 0.01, BEAM_Y - 0.004, BEAM_Z + 0.004)
    cam = (ARM_MOUTH_X + cx, BEAM_Y + cy, BEAM_Z + cz)
    lens = float(os.environ.get("P6LENS", "60"))
    camera([(1, cam, tgt, lens), (120, (ARM_MOUTH_X + cx * 0.94, BEAM_Y + cy * 0.94, BEAM_Z + cz * 0.94), tgt, lens)], fstop=7.1)
    tro = [o for o in bpy.data.objects if o.name.startswith("TROJAK_C1_s")]
    a_ = area("p6_into_arm", (ARM_MOUTH_X + 0.04, BEAM_Y - 0.16, BEAM_Z + 0.03), (ARM_MOUTH_X - 0.16, BEAM_Y + 0.01, BEAM_Z - 0.01), 60, 0.08, srgb(255, 246, 234))
    a_.visible_glossy = False
    rc = bpy.data.collections.new("p6_arm_receivers")       # light-linked: lifts the inside of the arm, not the timber
    for o in tro:
        rc.objects.link(o)
    a_.light_linking.receiver_collection = rc
    glint_card("p6_glint", (ARM_MOUTH_X + 0.3, BEAM_Y - 0.8, BEAM_Z + 0.9), (ARM_MOUTH_X - 0.05, BEAM_Y, BEAM_Z), 120, 1.2, 0.6, receivers=tro)


def shot_P6A():
    """S6a drying: four coated beams on trestles on the terrace; the wet sheen fades to matte over the shot (f1 wet,
    f60 dry) while the sun swings 12 deg (shadows move) - time passes without clocks or numbers."""
    B = _site_set(dict(energy=4.4, elev=34.0, az=-60.0))
    L = B["x1"] - B["x0"]; xc = (B["x0"] + B["x1"]) / 2
    sn = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"][0]
    r0 = sn.rotation_euler.copy(); sn.keyframe_insert("rotation_euler", frame=1)
    sn.rotation_euler = (Matrix.Rotation(math.radians(-12), 3, "Z") @ r0.to_matrix()).to_euler(); sn.keyframe_insert("rotation_euler", frame=60)
    for k, dy in enumerate((-0.27, -0.11, 0.05, 0.21)):
        mk = wood(f"pine_dry{k}", seed=0.3 + 0.17 * k)
        def bld(T):
            v = T.n("ShaderNodeValue"); v.outputs[0].default_value = 1.0
            v.outputs[0].keyframe_insert("default_value", frame=1)
            v.outputs[0].default_value = 0.0; v.outputs[0].keyframe_insert("default_value", frame=60)
            return 1.0, v.outputs[0]
        coat(mk, bld, wet_coat=0.35, wet_rough=0.24, wet_mul=srgb(206, 198, 192))
        beam(f"beam_dry{k}", L - 0.05 * (k % 2), (xc + 0.03 * (k % 3), B["y"] + dy + 0.03, B["top"] + BEAM / 2), mk, r=0.0018)
    S.frame_start, S.frame_end = 1, 60
    cam = (B["x1"] + 0.85, B["y"] - 0.95, B["top"] + 0.55); tgt = (xc - 0.15, B["y"] + 0.05, B["top"] + 0.02)
    camera([(1, cam, tgt, 40), (60, (cam[0] - 0.03, cam[1] - 0.02, cam[2]), tgt, 40)], fstop=5.6)


def furniture(cx, cy):
    """Simple premium terrace set under the pergola: oiled oak table, four slatted oak chairs, light outdoor rug,
    anthracite planters with clipped boxwood balls. All rest on the slabs (z = 0); nothing floats."""
    teak = dict(early=srgb(168, 150, 130), late=srgb(140, 122, 104), knot=srgb(120, 104, 88), end_early=srgb(160, 142, 122),
                end_late=srgb(134, 116, 98), heart=srgb(255, 255, 255))            # weathered grey-brown teak: not orange
    oak = wood("furn_oak", teak, rough_side=0.55, tile=1.2, seed=0.4, heart_r=0.0, checks=False, end_dust=False)
    rug = plain("rug_m", srgb(206, 198, 184), rough=0.95, noise_bump=0.4, noise_scale=400, col_var=0.08)
    rbox("rug", (2.6, 1.8, 0.008), (cx, cy, 0.004), rug, bevel=0.002)
    tz = 0.75
    for k in range(6):                                     # table top: 6 oak slats 1.8 m
        beam(f"tab_sl{k}", 1.8, (cx, cy - 0.375 + 0.15 * k, tz - 0.016), oak, w=0.032, h=0.14, r=0.002)
    for sx in (-1, 1):
        for sy in (-1, 1):
            beam(f"tab_leg{sx}{sy}", tz - 0.032 - 0.008, (cx + sx * 0.78, cy + sy * 0.33, 0.008 + (tz - 0.04) / 2), oak, rot=(0, 0, 0), w=0.07, r=0.003)
        beam(f"tab_apron{sx}", 0.6, (cx + sx * 0.78, cy, tz - 0.032 - 0.04), oak, rot=(math.radians(90), 0, 0), w=0.03, h=0.08, r=0.002)
    for i, (dx, dy, rz) in enumerate(((-0.45, -0.68, 0), (0.45, -0.68, 0), (-0.45, 0.68, 180), (0.45, 0.68, 180))):
        ch = bpy.data.objects.new(f"chair{i}", None); FL.link(ch, COL)
        parts = []
        sh = 0.45
        for k in range(5):
            parts.append(beam(f"ch{i}_seat{k}", 0.46, (0, -0.19 + 0.095 * k, sh - 0.011), oak, w=0.022, h=0.08, r=0.0015))
        for sx in (-1, 1):
            parts.append(beam(f"ch{i}_fl{sx}", sh - 0.022, (sx * 0.2, -0.19, (sh - 0.022) / 2), oak, rot=(0, 0, 0), w=0.04, r=0.002))
            parts.append(beam(f"ch{i}_bl{sx}", 0.86, (sx * 0.2, 0.21, 0.43), oak, rot=(math.radians(-6), 0, 0), w=0.04, r=0.002))
        for k in range(3):
            parts.append(beam(f"ch{i}_back{k}", 0.44, (0, 0.215 + 0.045 * math.sin(math.radians(6)) * 0 + 0.006 * k, 0.58 + 0.1 * k), oak,
                              rot=(math.radians(-6), math.radians(90), 0), w=0.07, h=0.02, r=0.0015))
        for o in parts:
            o.parent = ch
        ch.location = (cx + dx, cy + dy, 0); ch.rotation_euler = (0, 0, math.radians(rz))
    pm = plain("planter_m", srgb(64, 64, 66), rough=0.75, noise_bump=0.3, noise_scale=80, col_var=0.06)
    soil = plain("soil_m", srgb(52, 40, 30), rough=0.95)
    for i, (x, y, s) in enumerate(((cx - 1.15, cy + 2.2, 1.0), (cx + 1.15, cy + 2.2, 0.85), (cx + 1.2, cy - 2.25, 0.9))):
        rbox(f"planter{i}", (0.45 * s, 0.45 * s, 0.5 * s), (x, y, 0.25 * s), pm, bevel=0.01)
        rbox(f"soil{i}", (0.42 * s, 0.42 * s, 0.01), (x, y, 0.5 * s - 0.02), soil, bevel=0)
        leaf_ball(f"box{i}", (x, y, 0.5 * s + 0.16 * s), 0.25 * s, n=700, seed=80 + i, squash=0.95)


def shot_P7():
    """S7 closing: low 3/4 from outside corner C1, post C1 with its Stopa and Trojak big in the foreground, the coated
    pergola recedes; lived-in terrace (table, chairs, rug, planters); late warm sun, rafter shadow stripes on the slabs.
    No post / Stopa / Trojak in the right 70 px (x > 470 at 540) on f1, f45, f90."""
    garden_set(dict(energy=4.8, elev=24.0, az=-35.0))
    sn = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"][0]
    sn.data.color = srgb(255, 214, 172)                       # late warm day
    pergola(lambda nm: obj_coat_all(nm, 0.61))
    furniture(0.25, 1.75)                                      # deeper under the pergola: the lower third stays calm terrace
    S.frame_start, S.frame_end = 1, 90
    cx, cy, cz = (float(v) for v in os.environ.get("P7CAM", "-2.25,-5.5,1.2").split(","))
    tx, ty, tz = (float(v) for v in os.environ.get("P7TGT", "0.0,1.0,1.6").split(","))
    lens = float(os.environ.get("P7LENS", "28"))
    # f1 closer to corner C1; checked by projection on f1 / f45 / f90: no post, Stopa or Trojak at x > 470 (of 540)
    camera([(1, (-2.3, -4.4, 1.3), (-0.9, -0.6, 1.8), 28), (90, (cx, cy, cz), (tx, ty, tz), lens)], fstop=8.0)


SHOTS_P = {"P1": shot_P1, "P2": shot_P2, "P3": shot_P3, "P4": shot_P4, "P5": shot_P5, "P6": shot_P6, "P6A": shot_P6A, "P7": shot_P7}
res = SHOTS_P[A.shot]()
if os.environ.get("P_DEBUG_NOBRUSH"):          # hide brushes (debug, and S3a = S3 frame without the brush)
    for o in bpy.data.objects:
        if o.name.startswith("brush_"):
            o.hide_render = True
if XRAY:   # x-ray pass: steel removed, everything else = holdout (so the layer shows ONLY what the steel hides)
    for o in bpy.data.objects:
        if o.type in ("LIGHT", "CAMERA", "EMPTY") or o.name.startswith("XRAY_"):
            continue
        if o.name.split("_")[0] in ("TROJAK", "STOPA", "MOCOW", "SCREW"):
            o.hide_render = True                              # the steel is lifted off (never modified)
            continue
        if o.name in XRAY_HIDE:                               # the visible timber piece that contains the hidden part
            o.hide_render = True; continue
        o.is_holdout = True
    S.render.film_transparent = True
ease_all()

# ------------------------------------------------------------------ render settings (as wood_scenes.py)
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = A.spp
S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = A.adaptive; S.cycles.adaptive_min_samples = A.min_spp
S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"
if A.hq_denoise:
    S.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"; S.cycles.denoising_prefilter = "ACCURATE"
S.cycles.max_bounces = 6; S.cycles.diffuse_bounces = 3; S.cycles.glossy_bounces = 3; S.cycles.transmission_bounces = 2
S.cycles.transparent_max_bounces = 4; S.cycles.volume_bounces = 0
S.cycles.caustics_reflective = False; S.cycles.caustics_refractive = False
S.cycles.sample_clamp_indirect = 6.0; S.cycles.blur_glossy = 0.8
try:
    S.cycles_curves.shape = "THICK"; S.cycles_curves.subdivisions = 3
except Exception:
    pass
S.render.use_persistent_data = True
S.render.fps = 30
S.render.resolution_x, S.render.resolution_y = A.w, A.h
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
S.view_settings.exposure = {"P1": 0.5, "P2": 0.1, "P3": 0.25, "P4": 0.0, "P5": 0.1, "P6": 0.2, "P6A": 0.15, "P7": 0.2}[A.shot] + EXPOSURE
S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 90
Path(A.out).mkdir(parents=True, exist_ok=True)
if A.still and XRAY:
    S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"
    S.frame_set(A.start); xp = f"{A.out}/{A.shot}_{A.start:04d}_xray.png"; S.render.filepath = xp
    bpy.ops.render.render(write_still=True)
    base, outp = os.environ.get("P_XRAY_BASE"), os.environ.get("P_XRAY_OUT")
    if base and outp:
        # composite (review M1/M3): x-ray layer 55 % over the normal frame + 2 px white contour at 85 %; steel untouched
        bi = bpy.data.images.load(base); xi = bpy.data.images.load(xp)
        W_, H_ = bi.size
        B_ = np.array(bi.pixels[:], dtype=np.float32).reshape(H_, W_, 4)
        X_ = np.array(xi.pixels[:], dtype=np.float32).reshape(H_, W_, 4)
        a_ = X_[..., 3:4]
        op = float(os.environ.get("P_XRAY_OPACITY", "0.55"))
        out = B_.copy(); out[..., :3] = B_[..., :3] * (1 - op * a_) + X_[..., :3] * op * a_
        msk = a_[..., 0] > 0.5
        dil = msk.copy(); ero = msk.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh = np.roll(np.roll(msk, dy, 0), dx, 1); dil |= sh; ero &= sh
        edge = (dil & ~ero)[..., None]
        out[..., :3] = np.where(edge, out[..., :3] * 0.15 + 0.85, out[..., :3])
        oi = bpy.data.images.new("xray_comp", W_, H_, alpha=False)
        oi.pixels.foreach_set(np.clip(out, 0, 1).ravel())
        oi.filepath_raw = outp; oi.file_format = "JPEG"
        oi.save(filepath=outp, quality=90)                       # plain save: no view transform on display-space pixels
        print("XRAY composite written", outp, "mask px", int(msk.sum()))
elif A.still:
    S.frame_set(A.start); S.render.filepath = f"{A.out}/{A.shot}_{A.start:04d}.jpg"; bpy.ops.render.render(write_still=True)
else:
    S.frame_start, S.frame_end = A.start, A.end; S.render.filepath = f"{A.out}/f_####"; bpy.ops.render.render(animation=True)
