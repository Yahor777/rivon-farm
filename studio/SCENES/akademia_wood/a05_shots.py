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
A5_MUL = srgb(166, 136, 106)                                 # 25.12: protect's LAZ_MUL (160,138,124) read pink on the posts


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


def ghost(mat_objs, g, name="ghost_steel"):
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
                wh = N.new("ShaderNodeBsdfPrincipled"); wh.inputs["Base Color"].default_value = (0.012, 0.013, 0.014, 1)     # smoked glass: the steel's shape stays readable
                wh.inputs["Roughness"].default_value = 0.18; wh.inputs["Specular IOR Level"].default_value = 0.7
                lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
                fac = N.new("ShaderNodeMath"); fac.operation = "MULTIPLY_ADD"
                Lk(lw.outputs["Facing"], fac.inputs[0]); fac.inputs[1].default_value = float(os.environ.get("A5_GF1", "0.40")); fac.inputs[2].default_value = float(os.environ.get("A5_GF0", "0.22"))
                gm = N.new("ShaderNodeMixShader"); Lk(fac.outputs[0], gm.inputs[0]); Lk(tr.outputs[0], gm.inputs[1]); Lk(wh.outputs[0], gm.inputs[2])
                lp = N.new("ShaderNodeLightPath"); gs = N.new("ShaderNodeMixShader")      # shadow rays: the ghost lets light in
                Lk(lp.outputs["Is Shadow Ray"], gs.inputs[0]); Lk(gm.outputs[0], gs.inputs[1]); Lk(tr.outputs[0], gs.inputs[2])
                mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = g
                Lk(src, mx.inputs[1]); Lk(gs.outputs[0], mx.inputs[2]); Lk(mx.outputs[0], out.inputs["Surface"])
                try:
                    m.surface_render_method = "BLENDED"
                except Exception:
                    pass
                done[m0.name] = m
            ms.material = done[m0.name]


def hair_quality():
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
    mouth_x = mx + 0.150 - 0.104 * s - 0.006 * press
    front = max(mouth_x - 0.040, mx - 0.01)
    def tm(nm):
        m = wood(f"pine_{nm}", seed=0.61)
        if nm == "BEAM_END_A":
            def bld(T):
                P, (x, y, z), (nx, ny, nz) = _sep(T, "world")
                st = stroke_mask(T, x, y, front, mx + 0.20, BEAM_Y - 0.034, BEAM_Y + 0.034, P, streak=700.0, feather=0.035, seed=2.0)
                return 0.0, m_and(T, face(T, nz, 1.0), st)
            coat(m, bld, wet_coat=0.25, wet_rough=0.30, wet_mul=srgb(132, 120, 100), coat_rough=0.2)
        return m
    pergola(tm)
    beam_box = ((-1.653, -2.997, 2.503), (1.653, -2.903, BEAM_TOP))
    arm_box = ((-1.75, -3.0, 2.5), (mx, -2.9, 2.6))
    z_lift = 0.006 * (1 - ramp(F, 1, 8))                      # bristles settle onto the wood in the first frames
    brush("brush_p1", (mouth_x, BEAM_Y + 0.003, BEAM_TOP + 0.030 + z_lift), (-0.72, 0.0, -0.69), (0, 1, 0),
          boxes=[beam_box, arm_box], drag=(0.7 * (1 - press) - 0.7 * press, 0.0, 0.35), seed=3, width=0.068, thick=0.015,
          blen=0.048, soak=0.7, n_w=30, n_t=6, per_tuft=20, splay=0.07)
    g = 0.96 * ramp(F, *S1_GHOST)
    ghost([o for o in bpy.data.objects if o.name.startswith("TROJAK_C1")], g)
    tgt0 = (mx + 0.085, BEAM_Y - 0.020, BEAM_TOP + 0.004); tgt1 = (mx + 0.010, BEAM_Y - 0.020, BEAM_TOP - 0.010)
    c0 = (mx + 0.62, BEAM_Y - 0.20, BEAM_TOP + 0.25)
    c1 = (mx + 0.52, BEAM_Y - 0.215, BEAM_TOP + 0.205)
    c2 = (mx + 0.58, BEAM_Y - 0.33, BEAM_TOP + 0.20)         # x-ray: drifts back and left, the whole arm in frame
    camera([(1, c0, tgt0, 85), (110, c1, tgt1, 85), (A05_1_END, c2, (mx - 0.07, BEAM_Y - 0.01, BEAM_TOP - 0.02), 70)], fstop=4.5)
    S.frame_start, S.frame_end = 1, A05_1_END
    hair_quality()


# ------------------------------------------------------------------ S3 (Stopa: the brush cannot get in + x-ray)
A05_3_END = 105
S3_STROKE = (1, 40)
S3_GHOST = (70, 90)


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
    brush("brush_p3", (px - 0.019, fy - 0.022, mz), (0.0, 0.36, -0.93), (1, 0, 0),
          boxes=[post_box, sock_box], ground=0.0, drag=(0.0, 0.2, 0.5 - 1.0 * ramp(F, 34, 44)), seed=5, width=0.050, thick=0.014,
          blen=0.046, soak=0.7, n_w=30, n_t=6, per_tuft=20, splay=0.07)
    g = 0.96 * ramp(F, *S3_GHOST)
    ghost([o for o in bpy.data.objects if o.name.startswith("STOPA_C1")], g)
    tgt = (px - 0.040, BEAM_Y - 0.05, STOPA_TOP - 0.060)
    c0 = (px + 0.30, BEAM_Y - 0.55, STOPA_TOP + 0.10)
    c1 = (px + 0.27, BEAM_Y - 0.50, STOPA_TOP + 0.05)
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
A05_4_END = 126


def shot_A05_4():
    """Terrace before assembly: the beam on two trestles; its front, bottom and far end are already coated (dry),
    the brush pulls the stain along the top face toward the camera, wet behind it. The camera drifts up and back
    («ze wszystkich stron»): the coated front face and the other coated beams appear."""
    B = _site_set(dict(energy=4.4, elev=40.0, az=25.0))
    L = B["x1"] - B["x0"]; xc = (B["x0"] + B["x1"]) / 2; top = B["top"] + BEAM
    s = ramp(F, 1, 100, fn=lambda t: t * (2 - t))
    bx = B["x1"] - 1.05 + 0.62 * s                              # brush mouth x
    front = bx - 0.03
    m = wood("pine_ws", seed=0.42, checks=False)
    mono_rings(m, 0.070, -0.110, 0.0042, ecc_amt=0.2, ecc_dir=2.2, seed=0.6)
    def bld(T):
        Pw, (xw, yw, zw), (nxw, nyw, nzw) = _sep(T, "world")
        topf = face(T, nzw, 1.0)
        st = stroke_mask(T, xw, yw, B["x0"] + 0.04, front, B["y"] - 0.045, B["y"] + 0.045, Pw, streak=500.0, feather=0.0, seed=6.0)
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
    bbox = ((B["x0"], B["y"] - BEAM / 2, B["top"]), (B["x1"], B["y"] + BEAM / 2, top))
    Mb = (bx, B["y"] + 0.002, top + 0.034)
    brush("brush_p4", Mb, (-0.60, -0.10, -0.79), (0, 1, 0), boxes=[bbox], drag=(-0.7, 0.0, 0.0), seed=7,
          width=0.068, thick=0.015, blen=0.048, soak=0.7, n_w=30, n_t=6, per_tuft=20, splay=0.06)
    # the camera travels WITH the brush (low 3/4): the handle always leaves the top edge (no floating brush, no CG hand)
    keys = []
    for f in (1, 30, 60, 90, A05_4_END):
        sf_ = ramp(f, 1, 100, fn=lambda t: t * (2 - t)); bxf = B["x1"] - 1.05 + 0.62 * sf_
        u_ = ramp(f, 1, A05_4_END)
        off = (0.35 + 0.05 * u_, -0.05, 0.17 + 0.03 * u_)           # grid-searched (proj): low, ahead of the
        keys.append((f, (bxf + off[0], B["y"] + off[1], top + 0.034 + off[2]),     # brush: mouth x~620 y~1020, handle out of
                     (bxf - 0.10, B["y"], top + 0.034 - 0.03), 55))                # the top edge, wet trail recedes behind it
    camera(keys, fstop=9.0)
    S.frame_start, S.frame_end = 1, A05_4_END
    hair_quality()


# ------------------------------------------------------------------ S5 (end grain soaks faster than the face)
A05_5_END = 117


def shot_A05_5():
    """Macro at the raw (-x) end: the brush has just made one pass over the end grain and one along the face beside
    it and lifts away (f1-30). The end-grain stroke drinks the stain: its wet sheen goes and it darkens within the
    shot, the face stroke stays a lighter, wet film on top."""
    B = _site_set(dict(energy=4.6, elev=36.0, az=-150.0))
    L = B["x1"] - B["x0"]; xc = (B["x0"] + B["x1"]) / 2
    soak = ramp(F, 18, 95)
    m = wood("pine_ws", seed=0.42, checks=False)
    mono_rings(m, 0.070, -0.110, 0.0042, ecc_amt=0.2, ecc_dir=2.2, seed=0.6)
    def bld(T):
        Pw, (xw, yw, zw), (nxw, nyw, nzw) = _sep(T, "world")
        endf = face(T, nxw, -1.0); front = face(T, nyw, -1.0)
        zb = (B["top"] + 0.022, B["top"] + 0.078)
        endp = m_and(T, endf, stroke_mask(T, T.math("MULTIPLY", zw, -1.0), yw, -(B["top"] + BEAM - 0.003), -(B["top"] + 0.012),
                                          B["y"] - 0.040, B["y"] + 0.020, Pw, streak=1300.0, feather=0.005, seed=8.0))
        frp = m_and(T, front, stroke_mask(T, xw, zw, B["x0"] - 0.01, B["x0"] + 0.150, zb[0], zb[1], Pw, streak=650.0,
                                          feather=0.03, seed=9.0))
        dry = T.math("MULTIPLY", endp, 0.55 + 0.45 * soak)
        wet = m_or(T, T.math("MULTIPLY", endp, 1.0 - soak), T.math("MULTIPLY", frp, 0.92))
        return dry, wet
    coat(m, bld, wet_coat=0.12, wet_rough=0.38, wet_mul=srgb(236, 232, 228), end_mul=srgb(150, 138, 128))
    beam("beam_ws", L, (xc, B["y"], B["top"] + BEAM / 2), m, r=0.0018)
    lift = ramp(F, 1, 34, fn=lambda t: t * t)
    mouth = (B["x0"] - 0.075 - 0.10 * lift, B["y"] - 0.012 - 0.05 * lift, B["top"] + 0.11 + 0.33 * lift)
    end_box = ((B["x0"], B["y"] - BEAM / 2, B["top"]), (B["x1"], B["y"] + BEAM / 2, B["top"] + BEAM))
    if F < 40:
        brush("brush_p5", mouth, (0.80, 0.10, -0.59), (0, 1, 0), boxes=[], seed=9,
              width=0.068, thick=0.015, blen=0.048, soak=0.7, n_w=30, n_t=6, per_tuft=20, splay=0.06)
    tgt = (B["x0"] + 0.020, B["y"] - 0.030, B["top"] + 0.048)
    camera([(1, (B["x0"] - 0.21, B["y"] - 0.41, B["top"] + 0.17), tgt, 100), (A05_5_END, (B["x0"] - 0.185, B["y"] - 0.375, B["top"] + 0.15), tgt, 100)], fstop=6.3)
    S.frame_start, S.frame_end = 1, A05_5_END
    hair_quality()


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
        coat(mk, lambda T: (1.0, w), wet_coat=0.35, wet_rough=0.24, wet_mul=srgb(206, 198, 192))
        beam(f"beam_dry{k}", L - 0.05 * (k % 2), (xc + 0.03 * (k % 3), B["y"] + dy + 0.03, B["top"] + BEAM / 2), mk, r=0.0018)
    stain_tin("tin", (B["x1"] + 0.10, B["y"] - 0.55, 0.0), lid_loc=None)
    cam = (B["x1"] + 0.85, B["y"] - 0.95, B["top"] + 0.55); tgt = (xc - 0.15, B["y"] + 0.05, B["top"] + 0.02)
    camera([(1, cam, tgt, 40), (A05_6A_END, (cam[0] - 0.06, cam[1] + 0.04, cam[2] - 0.02), tgt, 40)], fstop=5.6)
    S.frame_start, S.frame_end = 1, A05_6A_END


# ------------------------------------------------------------------ S6 (dry coated end slides into the arm)
A05_6_END = 87


def shot_A05_6():
    """Camera on the beam axis: the dry, matte coated end beam slides along its axis into the open arm of Trojak C1
    and seats (soft 3 mm settle) on «skręcaj»."""
    garden_set(dict(energy=4.6, elev=30.0, az=-5.0))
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


XSHOTS.update({"A05_1": shot_A05_1, "A05_3": shot_A05_3, "A05_4": shot_A05_4, "A05_5": shot_A05_5,
               "A05_6A": shot_A05_6A, "A05_6": shot_A05_6, "A05_7": shot_A05_7})
XEXPO.update({"A05_1": 0.35, "A05_3": 0.2, "A05_4": 0.0, "A05_5": 0.1, "A05_6A": 0.1, "A05_6": 0.15, "A05_7": 0.15})
XCYC = globals().get("XCYC", {})
for _k in XSHOTS:
    if _k.startswith("A05"):
        XCYC[_k] = dict(transparent_max_bounces=24)      # ghosted steel: many stacked 2 mm walls; bristle hair
