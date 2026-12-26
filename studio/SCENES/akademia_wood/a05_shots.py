# RVN-0005 Akademia «Drewno maluj przed montażem» — animated shots (storyboard v3, 25.12.2026).
# Executed inside wood_scenes.py only when --shot starts with "A05" (shares every helper there + the RVN-0005
# helpers of protect_scenes.py: coat(), stroke_mask(), brush(), trestle(), garden_set(), pergola() ...).
#   blender -b -P wood_scenes.py -- --shot A05_1 --start F --end F --w 1080 --h 1920 --spp 48 --out DIR
# The render farm (render-studio.yml) renders EVERY frame in its own process (--start F --end F), so everything that
# changes with time (brush pose + bristle contact, the growing wet stroke, drying, the x-ray of the steel, the sliding
# beam) is built for frame F directly in Python; only the camera is keyed. Deterministic: same F -> same scene.
# RIVON geometry: only FL.build_pergola (exact STEP/STL meshes + layout.json). The x-ray never cuts or edits the steel:
# its MATERIAL turns into a frosted ghost for a moment (geometry, logo and topology untouched).
_PS = HERE / "protect_scenes.py"
_ps = _PS.read_text()
exec(compile(_ps[_ps.index("import json\nimport numpy as np"):_ps.index("# ------------------------------------------------------------------ shots")], str(_PS), "exec"))
exec(compile(_ps[_ps.index("WS_BEAM = dict("):_ps.index("def shot_P4():")], str(_PS), "exec"))          # _site_set()
exec(compile(_ps[_ps.index("def furniture(cx, cy):"):_ps.index("def shot_P7():")], str(_PS), "exec"))

F = A.start
_coat0 = coat
A5_MUL = srgb(150, 116, 84)    # review r1 P0-1: coated vs raw must differ clearly (was 166,136,106)                                 # 25.12: protect's LAZ_MUL (160,138,124) read pink on the posts


def coat(m, build, **kw):
    kw.setdefault("mul", A5_MUL)
    return _coat0(m, build, **kw)


def _day_sky_v3(energy=4.4, elev=34.0, az=300.0):
    """protect_scenes' day sky had the 'two suns' problem (brick_factory_01 carries its own sun) and a sky type that
    no longer exists in Blender 5.2 -> the xmas fix: clamped HDRI fill + one sun lamp."""
    return day_sun(energy * 1.3, elev, az, col=(255, 236, 216), hdri=1.0, clamp=2.0)


day_sky = _day_sky_v3
_garden_set0 = garden_set


def garden_set(sun_kw=None, grass=None):
    """protect_scenes garden + xmas lessons: lawn/hedge bounce desaturated for indirect rays (no green-grey timber)."""
    r = _garden_set0(sun_kw, grass)
    for m in bpy.data.materials:
        if any(k in m.name.lower() for k in ("lawn", "grass", "hedge", "leaf", "hydr")) and m.node_tree:
            try:
                tame_bounce(m, 0.30)
            except Exception as e:
                print("WARN tame_bounce", m.name, e)
    return r


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def ramp(f, f0, f1, fn=ease):
    return fn((f - f0) / float(f1 - f0)) if f1 != f0 else float(f >= f1)


def ghost(mat_objs, g, name="ghost_steel", gf0=None, gf1=None, edge_w=0.75):
    """x-ray look for the given steel objects: copy of their material, mixed toward a frosted, mostly transparent
    ghost by g (0 = normal RAL 9005, 1 = ghost). Only the material changes."""
    if g <= 0.0:
        return
    done = {}
    for o in mat_objs:
        for ms in o.material_slots:
            m0 = ms.material
            if m0 is None:
                continue
            if m0.name not in done:
                m = m0.copy(); m.name = name + "_" + m0.name
                nt = m.node_tree; N = nt.nodes; Lk = nt.links.new
                out = [n for n in N if n.type == "OUTPUT_MATERIAL"][0]
                src = out.inputs["Surface"].links[0].from_socket
                tr = N.new("ShaderNodeBsdfTransparent")
                wh = N.new("ShaderNodeBsdfPrincipled"); wh.inputs["Base Color"].default_value = (0.040, 0.040, 0.045, 1)     # neutral smoked glass, sky glint on faces
                wh.inputs["Roughness"].default_value = 0.08; wh.inputs["Specular IOR Level"].default_value = 0.7
                lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.15
                fac = N.new("ShaderNodeMath"); fac.operation = "MULTIPLY_ADD"
                Lk(lw.outputs["Facing"], fac.inputs[0]); fac.inputs[1].default_value = gf1 if gf1 is not None else float(os.environ.get("A5_GF1", "0.60"))
                fac.inputs[2].default_value = gf0 if gf0 is not None else float(os.environ.get("A5_GF0", "0.08"))
                gm = N.new("ShaderNodeMixShader"); Lk(fac.outputs[0], gm.inputs[0]); Lk(tr.outputs[0], gm.inputs[1]); Lk(wh.outputs[0], gm.inputs[2])
                lp = N.new("ShaderNodeLightPath"); gs = N.new("ShaderNodeMixShader")      # shadow rays: the ghost lets light in
                Lk(lp.outputs["Is Shadow Ray"], gs.inputs[0]); Lk(gm.outputs[0], gs.inputs[1]); Lk(tr.outputs[0], gs.inputs[2])
                # contour of the steel (review r1 P0-1): edges found by a bevel-normal vs true-normal test, drawn as a thin
                # light line - the outline of the part stays readable while its faces are almost clear
                bv = N.new("ShaderNodeBevel"); bv.samples = 8; bv.inputs["Radius"].default_value = float(os.environ.get("A5_EDGE_R", "0.0012"))
                geo = N.new("ShaderNodeNewGeometry")
                dt = N.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; Lk(bv.outputs[0], dt.inputs[0]); Lk(geo.outputs["Normal"], dt.inputs[1])
                ed = N.new("ShaderNodeMapRange"); Lk(dt.outputs["Value"], ed.inputs[0])
                ed.inputs[1].default_value = 0.97; ed.inputs[2].default_value = 0.80; ed.inputs[3].default_value = 0.0; ed.inputs[4].default_value = edge_w
                em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.92, 0.93, 0.95, 1); em.inputs["Strength"].default_value = 1.2
                ge = N.new("ShaderNodeMixShader"); Lk(ed.outputs[0], ge.inputs[0]); Lk(gs.outputs[0], ge.inputs[1]); Lk(em.outputs[0], ge.inputs[2])
                gs = ge
                mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = g
                Lk(src, mx.inputs[1]); Lk(gs.outputs[0], mx.inputs[2]); Lk(mx.outputs[0], out.inputs["Surface"])
                try:
                    m.surface_render_method = "BLENDED"
                except Exception:
                    pass
                done[m0.name] = m
            ms.material = done[m0.name]


def tone_ferrules():
    """the brushed-steel ferrule read as white plastic in the sun (full-res S3): darker steel, a little rougher."""
    for m in bpy.data.materials:
        if m.name.endswith("_ferrule") and m.node_tree:
            for nd in m.node_tree.nodes:
                if nd.type == "MIX" and getattr(nd, "data_type", "") == "RGBA":
                    a = nd.inputs[6].default_value
                    if abs(a[0] - srgb(196, 198, 200)[0]) < 1e-3:
                        nd.inputs[6].default_value = srgb(118, 120, 123) + (1,)


def stroke_mask2(T, u, v, u0, u1, v0, v1, P, streak=900.0, feather=0.02, seed=1.0, edge=0.0025):
    """stroke_mask with an organic dry-brush end: the streak lengths vary with two noise frequencies (+-50 %) and a
    slow wander, softer comb edges - no regular triangle teeth (review r1 P1-2)."""
    s1 = T.noise(T.comb(T.math("MULTIPLY", v, streak), seed, 0.0), 1.0, 2.0, 0.5).outputs["Fac"]
    s2 = T.noise(T.comb(T.math("MULTIPLY", v, streak * 0.37), seed + 3.3, 0.0), 1.0, 3.0, 0.6).outputs["Fac"]
    s3 = T.noise(T.comb(T.math("MULTIPLY", v, streak * 0.06), seed + 7.1, 0.0), 1.0, 2.0, 0.5).outputs["Fac"]
    s4 = T.noise(T.comb(T.math("MULTIPLY", v, streak * 1.9), seed + 1.7, 0.0), 1.0, 1.0, 0.5).outputs["Fac"]
    vv = T.math("MULTIPLY_ADD", T.math("SUBTRACT", s1, 0.5), 2 * edge, v)
    across = T.math("MULTIPLY", T.maprange(vv, v0 - 0.0008, v0 + 0.0008), T.maprange(vv, v1 + 0.0008, v1 - 0.0008))
    var = T.math("ADD", T.math("MULTIPLY", T.math("SUBTRACT", s2, 0.5), 1.4), T.math("MULTIPLY", T.math("SUBTRACT", s4, 0.5), 0.8))
    var = T.math("ADD", var, T.math("MULTIPLY", T.math("SUBTRACT", s3, 0.5), 1.2))
    uend = T.math("MULTIPLY_ADD", var, feather, u1)
    along = T.math("MULTIPLY", T.maprange(u, u0 - 0.001, u0 + 0.001), T.maprange(T.math("SUBTRACT", u, uend), 0.010, -0.006))
    return T.math("MULTIPLY", across, along)


def hair_quality():
    tone_ferrules()
    try:
        S.cycles_curves.shape = "THICK"; S.cycles_curves.subdivisions = 3
    except Exception:
        pass
    S.cycles.transparent_max_bounces = 12


# ------------------------------------------------------------------ S1 (hook + x-ray of the Trojak arm)
A05_1_END = 201
S1_STROKE = (1, 48)          # brush travels 0.20 m toward the arm mouth, contact at f48 (voice «…nie pomalujesz» ~f54)
S1_GHOST = (148, 170)        # «Końce belek chowają się w łącznikach» 4.70-6.60 s


def shot_A05_1():
    """Assembled raw pergola, corner C1, 85 mm macro along end beam A: the stain brush is pushed along the top face
    toward the black arm mouth of Trojak C1; the wet stroke grows behind it and ends exactly at the steel; bristles
    fan against the mouth and stay there. At f148-170 the Trojak turns into a frosted ghost: the 203 mm of beam end
    inside the arm are raw pine (true CAD depth, not named)."""
    garden_set(dict(energy=4.8, elev=46.0, az=float(os.environ.get("A5_S1AZ", "-40"))))
    mx = ARM_MOUTH_X
    s = ramp(F, *S1_STROKE, fn=ease_out)
    press = ramp(F, 46, 58)
    # two dying pokes of the bristles into the steel lip (f56-100): «dalej nie da się» (review r1 P1-1)
    poke = 0.0035 * max(0.0, math.sin((F - 56) * 2 * math.pi / 22.0)) * math.exp(-max(0, F - 56) / 26.0) if 56 <= F <= 100 else 0.0
    mouth_x = mx + 0.150 - 0.104 * s - 0.006 * press - poke
    front = max(mouth_x - 0.040, mx - 0.01)
    def tm(nm):
        m = wood(f"pine_{nm}", seed=0.61)
        if nm == "BEAM_END_A":
            # everything visible is already coated, the top face is the last pass; inside the arm (x < mouth) raw
            def bld(T):
                P, (x, y, z), (nx, ny, nz) = _sep(T, "world")
                st = stroke_mask2(T, x, y, front, mx + 0.45, BEAM_Y - 0.0465, BEAM_Y + 0.0465, P, streak=700.0, feather=0.02, seed=2.0)
                outside = band(T, x, mx + 0.0004, None, P, soft=0.0003)
                dry = m_and(T, outside, T.math("SUBTRACT", 1.0, face(T, nz, 1.0)))
                return dry, m_and(T, face(T, nz, 1.0), st)
            coat(m, bld, wet_coat=0.25, wet_rough=0.30, wet_mul=srgb(132, 120, 100), coat_rough=0.2)
        elif nm == "POST_C1":
            coat(m, lambda T: (band(T, _sep(T, "world")[1][2], None, _tro[2] - 0.1005, _sep(T, "world")[0], soft=0.0003), 0.0))
        elif nm == "BEAM_LONG_L":
            coat(m, lambda T: (band(T, _sep(T, "world")[1][1], -2.700 + 0.0004, None, _sep(T, "world")[0], soft=0.0003), 0.0))
        elif nm.startswith("POST_") or nm.startswith("BEAM_") or nm.startswith("RAFTER_"):
            coat(m, lambda T: (1.0, 0.0))
        return m
    pergola(tm)
    beam_box = ((-1.653, -2.997, 2.503), (1.653, -2.903, BEAM_TOP))
    arm_box = ((-1.75, -3.0, 2.5), (mx, -2.9, 2.6))
    z_lift = 0.006 * (1 - ramp(F, 1, 8))                      # bristles settle onto the wood in the first frames
    brush("brush_p1", (mouth_x, BEAM_Y + 0.003, BEAM_TOP + 0.030 + z_lift), (-0.72, 0.0, -0.69), (0, 1, 0),
          boxes=[beam_box, arm_box], drag=(0.7 * (1 - press) - 0.7 * press, 0.0, 0.35), seed=3, width=0.068, thick=0.015,
          blen=0.048, soak=0.7, n_w=30, n_t=6, per_tuft=20, splay=0.07)
    tro = [o for o in bpy.data.objects if o.name.startswith("TROJAK_C1")]
    g = 0.96 * ramp(F, *S1_GHOST)
    ghost(tro, g, gf0=0.03, gf1=0.30)      # grazing top face: less sky mirror, the inside stays visible
    tgt0 = (mx + 0.085, BEAM_Y - 0.020, BEAM_TOP + 0.004); tgtm = (mx + 0.015, BEAM_Y - 0.020, BEAM_TOP - 0.004)
    tgt1 = (mx + 0.010, BEAM_Y - 0.020, BEAM_TOP - 0.010)
    c0 = (mx + 0.62, BEAM_Y - 0.20, BEAM_TOP + 0.25)
    cm_ = (mx + 0.57, BEAM_Y - 0.205, BEAM_TOP + 0.228)
    c1 = (mx + 0.52, BEAM_Y - 0.215, BEAM_TOP + 0.205)
    c2 = (mx + 0.58, BEAM_Y - 0.33, BEAM_TOP + 0.20)         # x-ray: drifts back and left, the whole arm in frame
    cam = camera([(1, c0, tgt0, 85), (40, cm_, tgtm, 85), (110, c1, tgt1, 85), (A05_1_END, c2, (mx - 0.07, BEAM_Y - 0.01, BEAM_TOP - 0.02), 70)], fstop=4.5)
    # a sky glint on the lip of the arm mouth (light-linked to the Trojak only): the mouth reads from f1 (review r1 P1-1)
    lip = (mx, BEAM_Y - 0.03, 2.60)
    glint_card("p1_lip", mirror_point(lip, c1, 1.2), lip, float(os.environ.get("A5_LIP", "14")), 0.5, 0.05, receivers=tro)
    S.frame_start, S.frame_end = 1, A05_1_END
    hair_quality()


# ------------------------------------------------------------------ S3 (Stopa: the brush cannot get in + x-ray)
A05_3_END = 105
S3_STROKE = (1, 40)
S3_GHOST = (56, 74)


def shot_A05_3():
    """Stopa C1, the post above is coated; the brush paints down the -y face, the wet stroke stops exactly at the steel
    rim, the bristles fan on the rim and try to get in (they cannot: the CAD gap). Then the Stopa turns into a ghost:
    the hidden bottom of the post inside the socket is raw."""
    garden_set(dict(energy=3.4, elev=40.0, az=-50.0))
    s = ramp(F, *S3_STROKE, fn=ease_out)
    jig = 0.004 * math.sin(max(0, F - 44) * 0.45) * (1 - ramp(F, 60, 72)) * ramp(F, 40, 48)
    mz = STOPA_TOP + 0.040 + 0.12 * (1 - s) - jig
    front = max(mz - 0.034, STOPA_TOP + 0.0005)
    def tm(nm):
        m = wood(f"pine_{nm}", seed=0.61)
        if nm == "POST_C1":
            def bld(T):
                P, (x, y, z), (nx, ny, nz) = _sep(T, "world")
                dry = band(T, z, STOPA_TOP + 0.0005, None, P, soft=0.0003)
                st = stroke_mask(T, T.math("MULTIPLY", z, -1.0), x, -(STOPA_TOP + 0.30), -front,
                                 _pc[0][0] - 0.004, _pc[1][0] + 0.004, P, streak=700.0, feather=0.0, seed=4.0)
                return dry, m_and(T, face(T, ny, -1.0), st)
            coat(m, bld, wet_coat=0.38, wet_rough=0.22, wet_mul=srgb(150, 140, 134))
        elif nm.startswith("POST_") or nm.startswith("BEAM_") or nm.startswith("RAFTER_"):
            coat(m, lambda T: (1.0, 0.0))
        return m
    pergola(tm)
    px = _pc[1][0]
    post_box = ((_pc[0][0], _pc[0][1], STOPA_TOP - 0.01), (_pc[1][0], _pc[1][1], 0.6))
    sock_box = ((-1.75, -3.0, 0.0), (-1.65, -2.9, STOPA_TOP))
    fy = _pc[0][1]
    brush("brush_p3", (px - 0.019, fy - 0.008, mz), (0.0, 0.36, -0.93), (1, 0, 0),
          boxes=[post_box, sock_box], ground=0.0, drag=(0.0, 0.2, 0.5 - 1.0 * ramp(F, 34, 44)), seed=5, width=0.050, thick=0.014,
          blen=0.046, soak=0.7, n_w=30, n_t=6, per_tuft=20, splay=0.07)
    g = 0.96 * ramp(F, *S3_GHOST)
    ghost([o for o in bpy.data.objects if o.name.startswith("STOPA_C1")], g, gf0=0.20, gf1=0.60, edge_w=1.0)   # faces seen head-on: more glass
    tgt = (px - 0.040, BEAM_Y - 0.05, STOPA_TOP - 0.060)
    c0 = (px + 0.30, BEAM_Y - 0.55, STOPA_TOP + float(os.environ.get("A5_S3Z0", "0.03")))     # nearly level with the rim:
    c1 = (px + 0.27, BEAM_Y - 0.50, STOPA_TOP + float(os.environ.get("A5_S3Z1", "0.015")))   # the contact in profile (r1 P1-5)
    camera([(1, c0, (px - 0.040, BEAM_Y - 0.05, STOPA_TOP - 0.02), 70), (A05_3_END, c1, tgt, 70)], fstop=6.3)
    glint_card("p3_glint", (px + 0.6, BEAM_Y - 0.3, STOPA_TOP + 0.9), (px - 0.05, BEAM_Y, STOPA_TOP), 300, 0.8, 0.5)
    f_ = area("p3_fill", (px + 0.5, BEAM_Y - 0.6, 0.35), (px - 0.05, BEAM_Y, 0.08), 70, 0.9, srgb(255, 246, 236))
    f_.visible_glossy = False
    rc = bpy.data.collections.new("p3_fill_receivers")
    for o in bpy.data.objects:
        if o.name.startswith("STOPA_C1") or o.name.startswith("SCREW_"):
            rc.objects.link(o)
    f_.light_linking.receiver_collection = rc
    S.frame_start, S.frame_end = 1, A05_3_END
    hair_quality()


# ------------------------------------------------------------------ S4 (before assembly: coat on trestles)
A05_4_END = 60               # S4a: the last pass on the top face (brush, low camera ahead of it)
A05_4B_END = 66              # S4b (hard cut, «ze wszystkich stron»): the finished beam end-on: end, front, bottom edge


def _s4_scene(phase_b):
    B = _site_set(dict(energy=4.4, elev=40.0, az=25.0))
    L = B["x1"] - B["x0"]; xc = (B["x0"] + B["x1"]) / 2; top = B["top"] + BEAM
    s = ramp(F, 1, 100, fn=lambda t: t * (2 - t)) if not phase_b else 1.0
    bx = B["x1"] - 1.05 + 0.62 * s                              # brush mouth x
    front = bx - 0.03 if not phase_b else B["x1"] + 0.05
    m = wood("pine_ws", seed=0.42, checks=False)
    mono_rings(m, 0.070, -0.110, 0.0042, ecc_amt=0.2, ecc_dir=2.2, seed=0.6)
    def bld(T):
        Pw, (xw, yw, zw), (nxw, nyw, nzw) = _sep(T, "world")
        topf = face(T, nzw, 1.0)
        st = stroke_mask2(T, xw, yw, B["x0"] + 0.04, front, B["y"] - 0.045, B["y"] + 0.045, Pw, streak=500.0, feather=0.004, seed=6.0)
        wet = m_and(T, topf, st, band(T, xw, front - 0.70, None, Pw, soft=0.15))
        dry = m_or(T, m_and(T, topf, st), T.math("SUBTRACT", 1.0, topf))       # every other face already coated
        return dry, wet
    coat(m, bld, wet_coat=0.12, wet_rough=0.32, wet_mul=srgb(176, 164, 150), coat_rough=0.3)
    beam("beam_ws", L, (xc, B["y"], B["top"] + BEAM / 2), m, r=0.0018)
    for k, dy in enumerate((0.30, 0.46)):                      # two finished beams beside it (all faces, dry)
        mk = wood(f"pine_done{k}", seed=0.5 + 0.13 * k)
        coat(mk, lambda T: (1.0, 0.0))
        beam(f"beam_done{k}", L - 0.04 * k, (xc - 0.02 * k, B["y"] + dy, B["top"] + BEAM / 2), mk, r=0.0018)
    stain_tin("tin", (B["x1"] - 0.20, B["y"] - 0.42, 0.0), lid_loc=(B["x1"] + 0.05, B["y"] - 0.52, 0.003))
    return B, L, xc, top, bx


def shot_A05_4():
    """S4a: the beam on two trestles; its front, bottom and far end are already coated (dry); the brush pulls the
    stain along the top face toward the camera, wet behind it. The camera travels with the brush, the handle always
    leaves the top edge (no floating brush, no CG hand)."""
    B, L, xc, top, bx = _s4_scene(False)
    bbox = ((B["x0"], B["y"] - BEAM / 2, B["top"]), (B["x1"], B["y"] + BEAM / 2, top))
    Mb = (bx, B["y"] + 0.002, top + 0.034)
    brush("brush_p4", Mb, (-0.60, -0.10, -0.79), (0, 1, 0), boxes=[bbox], drag=(-0.7, 0.0, 0.0), seed=7,
          width=0.068, thick=0.015, blen=0.048, soak=0.85, n_w=30, n_t=6, per_tuft=20, splay=0.06)
    keys = []
    for f in (1, 30, A05_4_END):
        sf_ = ramp(f, 1, 100, fn=lambda t: t * (2 - t)); bxf = B["x1"] - 1.05 + 0.62 * sf_
        u_ = ramp(f, 1, A05_4_END)
        off = (0.35 + 0.03 * u_, -0.05, 0.17 + 0.02 * u_)           # grid-searched (proj): low, ahead of the
        keys.append((f, (bxf + off[0], B["y"] + off[1], top + 0.034 + off[2]),     # brush: mouth x~620 y~1020, handle out of
                     (bxf - 0.10, B["y"], top + 0.034 - 0.03), 55))                # the top edge, wet trail recedes behind it
    camera(keys, fstop=9.0)
    S.frame_start, S.frame_end = 1, A05_4_END
    hair_quality()


def shot_A05_4B():
    """S4b (review r1 P0-2): hard cut to the finished beam seen 3/4 from the near end: coated end grain with rings,
    coated front face, the bottom edge over the trestle, wet top; both finished beams behind it brown. No brush."""
    B, L, xc, top, bx = _s4_scene(True)
    x1 = B["x1"]
    c0 = (x1 + 0.70, B["y"] - 0.30, top + 0.26); t0 = (x1 - 0.20, B["y"] + 0.05, top - 0.12)    # grid-searched (proj):
    c1 = (x1 + 0.60, B["y"] - 0.44, top + 0.30); t1 = (x1 - 0.22, B["y"] + 0.05, top - 0.12)    # end face ~200 px wide
    camera([(1, c0, t0, 35), (A05_4B_END, c1, t1, 35)], fstop=7.1)                               # centre, done beams behind
    S.frame_start, S.frame_end = 1, A05_4B_END


# ------------------------------------------------------------------ S5 (end grain soaks faster than the face)
A05_5_END = 117


def shot_A05_5():
    """Macro at the (-x) end, both strokes just made: one over the whole end grain, one along the face beside it
    (full face height, ragged boundary along the beam). The end grain drinks the stain: its wet gloss goes and it
    keeps darkening through the shot; the face stroke keeps a wet film with a sun glint (review r1 P0-3, P1-3/4)."""
    B = _site_set(dict(energy=4.6, elev=36.0, az=float(os.environ.get("A5_S5AZ", "-150"))))
    L = B["x1"] - B["x0"]; xc = (B["x0"] + B["x1"]) / 2
    soak = ramp(F, 8, 112, fn=lambda t: 1 - (1 - t) ** 2)
    m = wood("pine_ws", seed=0.42, checks=False)
    mono_rings(m, 0.070, -0.110, 0.0042, ecc_amt=0.2, ecc_dir=2.2, seed=0.6)
    def bld(T):
        Pw, (xw, yw, zw), (nxw, nyw, nzw) = _sep(T, "world")
        endf = face(T, nxw, -1.0); front = face(T, nyw, -1.0)
        frp = m_and(T, front, stroke_mask2(T, xw, zw, B["x0"] - 0.01, B["x0"] + 0.045, B["top"] - 0.01, B["top"] + BEAM + 0.01, Pw,
                                           streak=420.0, feather=0.022, seed=9.0))
        # final QA r1 D-1: the end grain starts as a fresh, lighter coat and drinks it in (darkens >= 20 levels, monotonic);
        # coat() uses max(dry, wet) as the coat amount, so the end's wet film is kept <= its dry amount
        e_amt = 0.78 + 0.22 * soak
        endwet = T.math("MULTIPLY", endf, (1.0 - soak) * e_amt)
        dry = m_or(T, T.math("MULTIPLY", endf, e_amt), frp)
        wet = m_or(T, endwet, frp)
        return dry, wet
    k = 1.0 - 0.34 * soak
    endc = srgb(150, 138, 128); endc = tuple(c * k for c in endc)
    coat(m, bld, wet_coat=0.20, wet_rough=0.14, wet_mul=srgb(238, 232, 226), end_mul=endc, coat_rough=0.16)
    beam("beam_ws", L, (xc, B["y"], B["top"] + BEAM / 2), m, r=0.0018)
    tgt = (B["x0"] + 0.020, B["y"] - 0.030, B["top"] + 0.038)
    camera([(1, (B["x0"] - 0.235, B["y"] - 0.43, B["top"] + 0.18), tgt, 100), (A05_5_END, (B["x0"] - 0.175, B["y"] - 0.36, B["top"] + 0.14), tgt, 100)], fstop=6.3)
    # glossy-only sky cards in the mirror direction of each painted plane (light-linked to the beam): the wet film on
    # the face keeps a glint all shot; the end grain shows one only while it is still wet
    bm_ = bpy.data.objects["beam_ws"]
    camm = Vector((B["x0"] - 0.205, B["y"] - 0.395, B["top"] + 0.16))
    for nm_, p_, ax in (("p5_face", (B["x0"] + 0.035, B["y"] - BEAM / 2, B["top"] + 0.050), 1),):                     # (no end-grain card: on the drying end it read as a grey haze, full-res f48)
        d = Vector(p_) - camm; d[ax] = -d[ax]
        glint_card(nm_, tuple(Vector(p_) + d.normalized() * 1.0), p_, float(os.environ.get("A5_S5G", "1.1")), 0.12, 0.04, receivers=[bm_])   # QA r1 D-2: no milky blob
    S.frame_start, S.frame_end = 1, A05_5_END


# ------------------------------------------------------------------ S6a (drying)
A05_6A_END = 69


def shot_A05_6A():
    """Four coated beams on trestles: the wet sheen fades to satin-matte over the shot while the sun swings 12 deg
    (shadows move) - time passes without clocks or numbers."""
    B = _site_set(dict(energy=4.4, elev=34.0, az=-60.0 - 12.0 * ramp(F, 1, A05_6A_END, fn=lambda t: t)))
    L = B["x1"] - B["x0"]; xc = (B["x0"] + B["x1"]) / 2
    w = 1.0 - ramp(F, 6, 60)
    for k, dy in enumerate((-0.27, -0.11, 0.05, 0.21)):
        mk = wood(f"pine_dry{k}", seed=0.3 + 0.17 * k)
        coat(mk, lambda T: (1.0, w), wet_coat=0.45, wet_rough=0.10, wet_mul=srgb(206, 198, 192), coat_rough=0.06)
        beam(f"beam_dry{k}", L - 0.05 * (k % 2), (xc + 0.03 * (k % 3), B["y"] + dy + 0.03, B["top"] + BEAM / 2), mk, r=0.0018)
    stain_tin("tin", (B["x1"] + 0.10, B["y"] - 0.55, 0.0), lid_loc=None)
    cam = (B["x1"] + 0.85, B["y"] - 0.95, B["top"] + 0.55); tgt = (xc - 0.15, B["y"] + 0.05, B["top"] + 0.02)
    camera([(1, cam, tgt, 40), (A05_6A_END, (cam[0] - 0.06, cam[1] + 0.04, cam[2] - 0.02), tgt, 40)], fstop=5.6)
    S.frame_start, S.frame_end = 1, A05_6A_END


# ------------------------------------------------------------------ S6 (dry coated end slides into the arm)
A05_6_END = 66


def shot_A05_6():
    """Camera on the beam axis: the dry, matte coated end beam slides along its axis into the open arm of Trojak C1
    and seats (soft 3 mm settle) on «skręcaj»."""
    garden_set(dict(energy=4.6, elev=30.0, az=-5.0))
    # final QA r1 D-3: the HDRI sky reflected blue in the RAL 9005 top faces -> desaturate the HDRI (non-camera rays)
    wn = S.world.node_tree; env = [n for n in wn.nodes if n.type == "TEX_ENVIRONMENT"][0]
    hs = wn.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.35
    for lk in list(env.outputs[0].links):
        to = lk.to_socket; wn.links.remove(lk); wn.links.new(hs.outputs[0], to)
    wn.links.new(env.outputs[0], hs.inputs["Color"])
    pergola(lambda nm: obj_coat_all(nm, 0.61))
    bpy.data.objects.remove(bpy.data.objects["BEAM_END_A"], do_unlink=True)
    remove_screws_near([(-1.500, -2.950, 2.501), (-1.550, -2.901, 2.55025)], tol=0.01)
    t = ramp(F, 4, 48, fn=lambda u: ease(u) ** 0.6)     # slides in, the last few mm slow (soft seat)
    L = 1.40 - _ea[0][0]
    x0 = ARM_MOUTH_X + 0.075 - (0.075 + END_DEPTH) * t; x1 = x0 + L
    m = wood("pine_endA_dry", seed=0.61)
    coat(m, lambda T: (1.0, 0.0))
    beam("BEAM_END_A_in", L, ((x0 + x1) / 2, BEAM_Y, BEAM_Z + 0.0005), m, r=0.0008)
    construction_prop("prop_a", ARM_MOUTH_X + 0.85, BEAM_Y, 2.5035)
    construction_prop("prop_b", 1.40 - 0.35, BEAM_Y, 2.5035)
    cx, cy, cz = 0.62, -0.07, 0.21
    tgt = (ARM_MOUTH_X - 0.01, BEAM_Y - 0.004, BEAM_Z + 0.004)
    cam = (ARM_MOUTH_X + cx, BEAM_Y + cy, BEAM_Z + cz)
    camera([(1, cam, tgt, 60), (A05_6_END, (ARM_MOUTH_X + cx * 0.92, BEAM_Y + cy * 0.92, BEAM_Z + cz * 0.92), tgt, 60)], fstop=7.1)
    tro = [o for o in bpy.data.objects if o.name.startswith("TROJAK_C1_s")]
    a_ = area("p6_into_arm", (ARM_MOUTH_X + 0.04, BEAM_Y - 0.16, BEAM_Z + 0.03), (ARM_MOUTH_X - 0.16, BEAM_Y + 0.01, BEAM_Z - 0.01), 60, 0.08, srgb(255, 246, 234))
    a_.visible_glossy = False
    rc = bpy.data.collections.new("p6_arm_receivers")
    for o in tro:
        rc.objects.link(o)
    a_.light_linking.receiver_collection = rc
    glint_card("p6_glint", (ARM_MOUTH_X + 0.3, BEAM_Y - 0.8, BEAM_Z + 0.9), (ARM_MOUTH_X - 0.05, BEAM_Y, BEAM_Z), 120, 1.2, 0.6, receivers=tro)
    S.frame_start, S.frame_end = 1, A05_6_END


# ------------------------------------------------------------------ S7 (closing wide)
A05_7_END = 90


def shot_A05_7():
    """Closing: the coated pergola in the garden, late warm sun, lived-in terrace; logo A over the moving frame."""
    garden_set(dict(energy=4.8, elev=24.0, az=-35.0))
    sn = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"][0]
    sn.data.color = srgb(255, 214, 172)
    pergola(lambda nm: obj_coat_all(nm, 0.61))
    furniture(0.25, 1.75)
    # slow pull back (grid search with proj): at the end post C1 + its Trojak hug the left edge (x 120-135), back posts
    # F4 x 316 / F3 x 833 stand with their feet above the logo zone (y 1346-1460, x 280-800) -> only slabs under the logo
    camera([(1, (-1.70, -4.50, 1.50), (-0.65, 1.0, 1.50), 24), (A05_7_END, (-1.25, -5.25, 1.6), (-0.5, 1.0, 1.4), 24)], fstop=8.0)
    S.frame_start, S.frame_end = 1, A05_7_END


XSHOTS.update({"A05_1": shot_A05_1, "A05_3": shot_A05_3, "A05_4": shot_A05_4, "A05_4B": shot_A05_4B, "A05_5": shot_A05_5,
               "A05_6A": shot_A05_6A, "A05_6": shot_A05_6, "A05_7": shot_A05_7})
XEXPO.update({"A05_1": 0.1, "A05_3": 0.2, "A05_4": 0.0, "A05_4B": 0.0, "A05_5": 0.1, "A05_6A": 0.1, "A05_6": 0.15, "A05_7": 0.15})
XCYC = globals().get("XCYC", {})
for _k in XSHOTS:
    if _k.startswith("A05"):
        XCYC[_k] = dict(transparent_max_bounces=24)      # ghosted steel: many stacked 2 mm walls; bristle hair
