# Xmas series shots (PLAN_XMAS.md, 22.12.2026 - 04.01.2027). Executed inside wood_scenes.py (shares all its helpers):
#   blender -b -P wood_scenes.py -- --shot X13 --start 1 --end 495 --w 1080 --h 1920 --spp 48 --out DIR
# Every shot registers itself in XSHOTS; per-frame label anchors (1080x1920 px, y from top) in XTAGS (--tags out.json).
# RIVON geometry: only FL.build_pergola (exact STEP meshes from videos/rivon_film/cad, layout.json - 0 collisions).

XSHOTS, XTAGS, XEXPO, XBAKED, XCUTS = {}, {}, {}, set(), {}


def day_sun(energy=4.4, elev=36.0, az=235.0, sky_strength=0.14, col=(255, 236, 214), hdri=0.55, clamp=None):
    """Bright late-morning sun (warm-neutral, ~5000 K), Nishita sky for camera rays, HDRI for soft fill."""
    world("brick_factory_01", hdri, rot_deg=60, clamp=clamp, sky=dict(sky_type="NISHITA", sun_elevation=math.radians(elev), sun_rotation=math.radians(az - 90),
                                                          altitude=200.0, air_density=1.0, dust_density=1.2, _strength=sky_strength, sun_disc=False))
    return sun(energy, elev, az, color=srgb(*col), angle=1.4)


def tame_bounce(mat, sat=0.35):
    """Lawn seen by the camera keeps its colour; for indirect rays its base colour is desaturated, so the huge sunlit
    lawn does not paint shaded walls/soffits green (the eye reads that as green paint, not as bounce light)."""
    nt = mat.node_tree; N = nt.nodes; Lk = nt.links.new
    b = N.get("Principled BSDF")
    if b is None or not b.inputs["Base Color"].links:
        return
    src = b.inputs["Base Color"].links[0].from_socket
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat
    Lk(src, hs.inputs["Color"])
    lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
    Lk(lp.outputs["Is Camera Ray"], mx.inputs["Factor"]); Lk(hs.outputs["Color"], mx.inputs[6]); Lk(src, mx.inputs[7])
    Lk(mx.outputs[2], b.inputs["Base Color"])


def varied_lawn(name, rect, dry=0.75):
    """Mown lawn + natural variation (lusher/darker and drier/yellower patches, clover/moss patches, ~12 % less
    saturated, a worn thinner band along the terrace kerb) - no flat 'carpet'. rect = terrace (x0, x1, y0, y1)."""
    m = mown_lawn(name); T = NT(m); b = T.b
    src = b.inputs["Base Color"].links[0].from_socket
    tc = T.n("ShaderNodeTexCoord"); P = tc.outputs["Object"]
    sp = T.n("ShaderNodeSeparateXYZ"); T.l(P, sp.inputs[0]); x, y = sp.outputs[0], sp.outputs[1]
    n1 = T.noise(P, 0.8, 2.0, 0.5); n2 = T.noise(P, 2.2, 3.0, 0.6); n3 = T.noise(P, 5.0, 3.0, 0.6); n4 = T.noise(P, 18.0, 3.0, 0.6)
    col = T.mix(T.maprange(n1.outputs["Fac"], 0.46, 0.66, 0.0, 0.7), src, srgb(62, 96, 38))
    col = T.mix(T.maprange(n2.outputs["Fac"], 0.52, 0.70, 0.0, dry), col, srgb(156, 150, 84))
    col = T.mix(T.maprange(n3.outputs["Fac"], 0.62, 0.75, 0.0, 0.35), col, srgb(80, 112, 76))
    x0, x1, y0, y1 = rect
    dx = T.math("MAXIMUM", T.math("MAXIMUM", T.math("SUBTRACT", x0, x), T.math("SUBTRACT", x, x1)), 0.0)
    dy = T.math("MAXIMUM", T.math("MAXIMUM", T.math("SUBTRACT", y0, y), T.math("SUBTRACT", y, y1)), 0.0)
    dist = T.vmath("LENGTH", T.comb(dx, dy), (0, 0, 0)).outputs["Value"]
    wb = T.math("MULTIPLY_ADD", n4.outputs["Fac"], 0.20, 0.03)
    worn = T.math("MULTIPLY", T.maprange(T.math("SUBTRACT", dist, wb), 0.06, -0.02), T.maprange(n3.outputs["Fac"], 0.3, 0.6, 0.45, 0.8))
    col = T.mix(worn, col, srgb(132, 118, 80))
    hs = T.n("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.86; T.l(col, hs.inputs["Color"])
    T.l(hs.outputs["Color"], b.inputs["Base Color"])
    return m


def lawn_blades_v(x0, x1, y0, y1, density, seed, rect, daisies=0.0, tall=1.0, edge=None):
    """Lawn blades with soft density/height patches, a thinner worn band and a few blades creeping 2-6 cm over the
    kerb; optional sparse daisies (white rays, yellow eye) standing just above the blades."""
    rnd = np.random.default_rng(seed)
    N_ = int((x1 - x0) * (y1 - y0) * density * 1.6)
    x = rnd.uniform(x0, x1, N_); y = rnd.uniform(y0, y1, N_)
    patch = 0.5 + 0.25 * np.sin(x * 1.7 + 0.3) * np.sin(y * 2.3 + 1.2) + 0.25 * np.sin(x * 4.1 + y * 3.3 + 2.0)
    gx0, gx1, gy0, gy1 = rect
    ddx = np.maximum(np.maximum(gx0 - x, x - gx1), 0); ddy = np.maximum(np.maximum(gy0 - y, y - gy1), 0)
    dist = np.hypot(ddx, ddy)
    inside = (x > gx0) & (x < gx1) & (y > gy0) & (y < gy1)
    creep = 0.02 + 0.04 * (0.5 + 0.5 * np.sin(y * 13.0 + 0.7) * np.sin(x * 5.1))
    edge_in = np.minimum(np.minimum(x - gx0, gx1 - x), np.minimum(y - gy0, gy1 - y))
    on_kerb = inside & (edge_in < creep)
    worn = (~inside) & (dist < 0.10 + 0.08 * (0.5 + 0.5 * np.sin(y * 6.0 + x * 2.0)))
    keep_p = (0.4 + 0.6 * patch) * np.where(worn, 0.35, 1.0) * np.where(on_kerb, 0.25, 1.0)
    keep = (rnd.uniform(0, 1, N_) < keep_p) & ((~inside) | on_kerb)
    if edge is not None:                                   # RVN-0012: unmown meadow only below a wavy line y < edge(x) (soft ragged border)
        keep &= y < edge(x) + rnd.normal(0, 0.12, N_)
    x, y, patch, worn, on_kerb = x[keep], y[keep], patch[keep], worn[keep], on_kerb[keep]; N_ = len(x)
    a = rnd.uniform(0, 2 * np.pi, N_)
    hh = rnd.uniform(0.022, 0.05, N_) * (0.7 + 0.9 * patch) * np.where(worn, 0.6, 1.0) * tall
    w = rnd.uniform(0.002, 0.0035, N_) * (tall ** 0.5)
    lean = rnd.normal(0, 0.28, N_); la = rnd.uniform(0, 2 * np.pi, N_)
    z0 = np.where(on_kerb, -0.022, -0.062)
    V = np.zeros((N_ * 3, 3))
    V[0::3] = np.c_[x - np.cos(a) * w, y - np.sin(a) * w, z0]
    V[1::3] = np.c_[x + np.cos(a) * w, y + np.sin(a) * w, z0]
    V[2::3] = np.c_[x + np.cos(la) * lean * hh, y + np.sin(la) * lean * hh, z0 + hh]
    F = np.arange(N_ * 3).reshape(-1, 3)
    me = bpy.data.meshes.new(f"lawn_blades_v{seed}"); me.from_pydata(V.tolist(), [], F.tolist()); me.update()
    cols = tuple(_desat(c, 0.12) for c in (srgb(96, 138, 54), srgb(118, 154, 62), srgb(78, 116, 44), srgb(156, 156, 92), srgb(70, 104, 46)))
    for k, c in enumerate(cols):
        mm = plain(f"bladev_{seed}_{k}", c, rough=0.6, spec=0.35); mm.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.0
        me.materials.append(mm)
    mi = rnd.choice(5, N_, p=np.array([0.34, 0.28, 0.22, 0.04, 0.12]))
    mi[worn & (rnd.uniform(0, 1, N_) < 0.35)] = 3
    me.polygons.foreach_set("material_index", mi.astype(np.int32))
    ob = bpy.data.objects.new(f"lawn_blades_v{seed}", me); FL.link(ob, COL)
    if daisies > 0:
        nd = int((x1 - x0) * (y1 - y0) * daisies)
        dx_ = rnd.uniform(x0, x1, nd); dy_ = rnd.uniform(y0, y1, nd)
        ok = ~((dx_ > gx0 - 0.15) & (dx_ < gx1 + 0.15) & (dy_ > gy0 - 0.15) & (dy_ < gy1 + 0.15))
        if edge is not None:
            ok &= dy_ < edge(dx_) - 0.25
        dx_, dy_ = dx_[ok], dy_[ok]
        Vd, Fd, Md = [], [], []
        for i in range(len(dx_)):
            r_ = rnd.uniform(0.007, 0.011) * (tall ** 0.3); z_ = -0.062 + rnd.uniform(0.035, 0.06) * tall; tilt = rnd.normal(0, 0.25, 2)
            c0 = len(Vd); Vd.append([dx_[i], dy_[i], z_ + 0.001])
            for j in range(10):
                t_ = 2 * np.pi * j / 10
                Vd.append([dx_[i] + r_ * np.cos(t_), dy_[i] + r_ * np.sin(t_), z_ + r_ * (tilt[0] * np.cos(t_) + tilt[1] * np.sin(t_))])
            for j in range(10):
                Fd.append([c0, c0 + 1 + j, c0 + 1 + (j + 1) % 10]); Md.append(0)
            c1 = len(Vd); Vd.append([dx_[i], dy_[i], z_ + 0.003])
            for j in range(6):
                t_ = 2 * np.pi * j / 6; Vd.append([dx_[i] + 0.3 * r_ * np.cos(t_), dy_[i] + 0.3 * r_ * np.sin(t_), z_ + 0.002])
            for j in range(6):
                Fd.append([c1, c1 + 1 + j, c1 + 1 + (j + 1) % 6]); Md.append(1)
        md = bpy.data.meshes.new(f"daisies_{seed}"); md.from_pydata(Vd, [], Fd); md.update()
        md.materials.append(plain(f"daisy_w_{seed}", srgb(238, 236, 228), rough=0.7)); md.materials.append(plain(f"daisy_y_{seed}", srgb(226, 180, 40), rough=0.6))
        md.polygons.foreach_set("material_index", np.array(Md, np.int32))
        FL.link(bpy.data.objects.new(f"daisies_{seed}", md), COL)
    return ob


def far_belt(r0=30.0, r1=36.0, n=40, seed=5, h=(3.0, 6.0)):
    """Far shrub/tree belt (out of focus): irregular dark-green blobs on a ring - closes every horizon line."""
    rr = np.random.default_rng(seed)
    fm = plain(f"farbelt_{seed}", srgb(46, 62, 34), rough=0.9, col_var=0.35, noise_scale=0.8, noise_bump=0.6)
    for k in range(n):
        a_ = 2 * math.pi * (k + rr.uniform(-0.3, 0.3)) / n; r_ = rr.uniform(r0, r1); hh = rr.uniform(*h)
        FL.sphere(f"farbelt_{seed}_{k}", hh * 0.55, (r_ * math.cos(a_), r_ * math.sin(a_), hh * 0.35), fm, COL, seg=12,
                  scale=(rr.uniform(1.6, 2.4), rr.uniform(1.6, 2.4), 1.0))


def hermite_path(wps, end):
    """wps: [(frame, loc, target, lens)] -> per-frame (loc, target, lens) for 1..end.
    Non-uniform Catmull-Rom (tangents from neighbours in time): continuous velocity through every waypoint,
    so the camera never stops and restarts; close waypoints = slow drift, far ones = faster glide.
    First tangent = chord speed (already moving on frame 1); last tangent = 15 % of chord (soft landing)."""
    T = [w[0] for w in wps]
    P = [np.array(list(w[1]) + list(w[2]) + [w[3]], float) for w in wps]
    n = len(wps); M = []
    for i in range(n):
        if i == 0:
            m = (P[1] - P[0]) / (T[1] - T[0])
        elif i == n - 1:
            m = 0.15 * (P[i] - P[i - 1]) / (T[i] - T[i - 1])
        else:
            m = (P[i + 1] - P[i - 1]) / (T[i + 1] - T[i - 1])
        M.append(m)
    out = []
    for f in range(1, end + 1):
        i = max(0, min(n - 2, int(np.searchsorted(T, f, side="right") - 1)))
        t0, t1 = T[i], T[i + 1]; h = t1 - t0; s = min(1.0, max(0.0, (f - t0) / h))
        h00 = 2 * s**3 - 3 * s**2 + 1; h10 = s**3 - 2 * s**2 + s; h01 = -2 * s**3 + 3 * s**2; h11 = s**3 - s**2
        v = h00 * P[i] + h10 * h * M[i] + h01 * P[i + 1] + h11 * h * M[i + 1]
        out.append((Vector(v[0:3]), Vector(v[3:6]), float(v[6])))
    return out


def baked_camera(path, fstop=5.6, sensor=36, cuts=()):
    """One key per frame (LINEAR) from hermite_path; rotation via track quat with euler continuity."""
    cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); FL.link(cam, COL); S.camera = cam
    cam.data.sensor_width = sensor; cam.data.clip_start = 0.01
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop; cam.data.dof.aperture_blades = 7
    foc = bpy.data.objects.new("FOCUS", None); FL.link(foc, COL); cam.data.dof.focus_object = foc
    prev = None
    for f, (loc, tgt, lens) in enumerate(path, start=1):
        if f in cuts:                                    # hard cut: the new pose already at f-0.5 (motion-blur subframes never straddle the cut)
            for ff in (f - 0.5, f):
                cam.location = loc; cam.keyframe_insert("location", frame=ff)
                e = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
                cam.rotation_euler = e; cam.keyframe_insert("rotation_euler", frame=ff)
                cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=ff)
                foc.location = tgt; foc.keyframe_insert("location", frame=ff)
            prev = e
            continue
        cam.location = loc; cam.keyframe_insert("location", frame=f)
        e = (tgt - loc).to_track_quat("-Z", "Y").to_euler("XYZ", prev) if prev else (tgt - loc).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler = e; prev = e; cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
        foc.location = tgt; foc.keyframe_insert("location", frame=f)
    return cam


def styled_pergola(pine_seed=0.37):
    """Film pergola (exact STEP RIVON parts) without the lab roof sheets (owner rule), RAL 9005 powder coat, pine."""
    root = FL.build_pergola("PERGOLA")
    for o in [o for o in bpy.data.objects if o.name.startswith("SHEET_")]:
        bpy.data.objects.remove(o, do_unlink=True)
    pc = powder_coat(neutral=2); pine = wood("pine_x", seed=pine_seed)
    for o in bpy.data.collections["PERGOLA"].all_objects:
        if o.type != "MESH":
            continue
        for ms in o.material_slots:
            if ms.material and ms.material.name.startswith("RIVON_black_powder_coat"):
                ms.material = pc
            elif ms.material and ms.material.name.startswith("pine_planed"):
                ms.material = pine
    return root


def oak_table(cx, cy, L=2.0, W=0.9, h=0.75):
    """Simple solid-oak garden table + two benches (props only, no RIVON parts)."""
    oak = wood("oak_tbl", OAK, seed=0.21, rough_side=0.55, checks=False, end_dust=False)     # QA r1: no crayon marks / dust specks on the ends
    rbox("tbl_top", (W, L, 0.045), (cx, cy, h - 0.0225), oak, bevel=0.006)
    for sx in (-1, 1):
        rbox(f"tbl_leg{sx}", (W - 0.16, 0.07, h - 0.045), (cx, cy + sx * (L / 2 - 0.22), (h - 0.045) / 2), oak, bevel=0.004)
        rbox(f"bench_top{sx}", (0.34, L - 0.1, 0.04), (cx + sx * (W / 2 + 0.33), cy, 0.44), oak, bevel=0.005)
        for sy in (-1, 1):
            rbox(f"bench_leg{sx}{sy}", (0.30, 0.06, 0.42), (cx + sx * (W / 2 + 0.33), cy + sy * (L / 2 - 0.3), 0.21), oak, bevel=0.004)


def anchors_to_json(pts, end, path_out):
    import json
    from bpy_extras.object_utils import world_to_camera_view
    S.render.resolution_x, S.render.resolution_y = 1080, 1920
    out = {k: [] for k in pts}
    for f in range(1, end + 1):
        S.frame_set(f)
        for k, p in pts.items():
            co = world_to_camera_view(S, S.camera, Vector(p))
            out[k].append([round(co.x * 1080, 1), round((1 - co.y) * 1920, 1), round(co.z, 3)])
    Path(path_out).write_text(json.dumps(out))
    print("TAGS written", path_out)


# ======================================================================================================================
# X13 = RVN-0013 «Gdzie są łączniki w gotowej pergoli?» (Detail, no voice): one continuous camera flight around a
# finished garden pergola; the edit pins three labels (Stopa / Trojak 3D / Mocowanie belek 2) to 3D anchor points.
# Set: new garden (not RVN-0001's): free-standing pergola on a slab terrace in the lawn, oak table + benches,
# house set back on the left at an angle, sprig hedges, hydrangeas, neighbours' fences/trees/houses; late-morning sun.
X13_END = 620
X13_WP = [  # frame (target arrival), camera, target, lens  -> flight_path(): one spline, continuous speed, floor 20 %   (QA r1: 540 f, longer label drifts, slower crane)
    (1,   (3.70, -7.50, 0.40), (-0.60, -1.80, 1.05), 24.0),   # hook: low over the lawn, shrub sliding past on the right
    (60,  (0.60, -5.60, 0.75), (-1.40, -2.85, 0.45), 30.0),
    (110, (-0.95, -4.15, 0.42), (-1.70, -2.99, 0.14), 40.0),  # Stopa C1
    (175, (-1.28, -3.98, 0.66), (-1.70, -2.99, 0.32), 40.0),  #   drift while the label reads
    (252, (-1.00, -4.15, 2.05), (-1.68, -3.00, 2.45), 40.0),  # crane up to Trojak 3D C1 (logo face -Y)
    (315, (-0.66, -4.05, 2.31), (-1.68, -3.00, 2.50), 40.0),  #   drift
    (380, (-0.80, -2.20, 2.02), (-1.66, -0.96, 2.52), 34.0),  # under the end beam (bottom 2.50) into the frame: Mocowanie belek 2
    (440, (-0.60, -1.60, 2.06), (-1.66, -0.58, 2.53), 34.0),  #   drift along the long beam
    (482, (0.40, -3.60, 2.25), (-0.60, -0.20, 1.90), 28.0),    # QA r2: out under the front beam, camera stays high (no bench strobe)
    (540, (2.60, -6.40, 3.20), (-0.30, 0.20, 0.60), 23.0),     #   rising pull-back
    (620, (3.90, -8.10, 3.75), (-0.30, 0.30, -0.50), 21.0),    # (tilted down: terrace corner ~1240 px, >= 80 px above the wordmark)     # QA r2: high 3/4 hero - beams read against the garden/house wall, far
]                                                               # below the eave; pergola ~80 % of the width, terrace under the logo
X13_TERRACE = (-2.2, 2.2, -3.5, 3.5)


def flight_path(wps, end, floor=0.2, sigma=9.0, ease_in=0, ease_out=34, tgt_w=0.6, mono=False):
    """One Catmull-Rom spline through the waypoints (camera, target, lens); then a speed profile: the piecewise speed
    implied by the arrival frames is Gaussian-smoothed, floored at `floor` x peak (the camera never stops on a label,
    it drifts), eased to rest over the last `ease_out` frames, renormalised to the full length and integrated.
    Arrival frames are therefore approximate; labels follow the exported anchors anyway."""
    P = np.array([list(w[1]) + list(w[2]) + [w[3]] for w in wps], float); n = len(P)
    Pe = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    U = np.linspace(0, n - 1, 6000)
    Mt = 0.5 * (Pe[2:] - Pe[:-2])                         # Catmull-Rom tangents (uniform parameter)
    if mono:                                              # QA r2 (RVN-0013): per-channel Fritsch-Carlson limit - no overshoot
        Dl = Pe[1:-1] - Pe[:-2]; Dr = Pe[2:] - Pe[1:-1]   # after a long move into a short drift (crane -> Trojak)
        lim = 3.0 * np.minimum(np.abs(Dl), np.abs(Dr))
        Mt = np.where(Dl * Dr <= 0, 0.0, np.sign(Mt) * np.minimum(np.abs(Mt), lim))
    def cr(u):
        i = min(int(u), n - 2); t = u - i; p1, p2, m1, m2 = P[i], P[i + 1], Mt[i], Mt[i + 1]
        h00 = 2 * t ** 3 - 3 * t * t + 1; h10 = t ** 3 - 2 * t * t + t; h01 = -2 * t ** 3 + 3 * t * t; h11 = t ** 3 - t * t
        return h00 * p1 + h10 * m1 + h01 * p2 + h11 * m2
    Q = np.array([cr(u) for u in U])
    d = np.linalg.norm(np.diff(Q[:, 0:3], axis=0), axis=1) + tgt_w * np.linalg.norm(np.diff(Q[:, 3:6], axis=0), axis=1) + 0.004 * np.abs(np.diff(Q[:, 6]))
    s = np.concatenate([[0], np.cumsum(d)])
    Sw = np.interp(np.arange(n), U, s); Tw = np.array([w[0] for w in wps], float)
    fr = np.arange(1, end + 1, dtype=float)
    v = np.gradient(np.interp(fr, Tw, Sw))
    k = np.exp(-0.5 * (np.arange(-40, 41) / sigma) ** 2); k /= k.sum()
    vp = np.pad(v, 40, mode="edge"); v = np.convolve(vp, k, mode="same")[40:-40]
    v = np.maximum(v, floor * v.max())
    if ease_out:
        e = np.ones(end); e[-ease_out:] = 0.5 * (1 + np.cos(np.linspace(0, np.pi, ease_out))); v = v * e
    v[0] = 0.0
    sf = np.cumsum(v); sf = sf / sf[-1] * s[-1]
    uf = np.interp(sf, s, U)
    out = []
    for u in uf:
        q = cr(u); out.append((Vector(q[0:3]), Vector(q[3:6]), float(q[6])))
    return out


def shot_X13():
    day_sun(4.6, 36.0, 228.0, sky_strength=0.085)          # darker upper sky for the white titles
    lm = varied_lawn("lawn_x13", X13_TERRACE); tame_bounce(lm)
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), lm, bevel=0)
    styled_pergola(0.37)
    rbox("x_terrace", (4.4, 7.0, 0.08), (0.0, 0.0, -0.0405), pbr("slabs_x13", "large_floor_tiles_02", scale=1.6, tint=srgb(250, 244, 236), val=1.6, sat=0.5, bump=0.35), bevel=0.004)
    rbox("x_edge", (4.58, 7.18, 0.07), (0.0, 0.0, -0.057), pbr("kerb_x13", "concrete_floor_worn_001", scale=0.7, tint=srgb(236, 232, 226), val=1.25, sat=0.4, bump=0.5), bevel=0.012)
    oak_table(0.15, 0.4)
    polish_house("x_house", -1.6, 16.0, 12.0, W=11.0, D=9.0,
                 openings=[(-3.6, 0.9, 1.4, 1.5), (3.8, 0.9, 1.6, 1.5), (-3.4, 3.35, 1.5, 1.45), (0.2, 3.35, 2.0, 1.45), (3.6, 3.35, 1.5, 1.45)],
                 door=(0.2, 0.02, 3.2, 2.3), furnish=True)
    neighbourhood(fences=[((-11.0, -18.0), (-11.0, 22.0)), ((11.5, 22.0), (11.5, -18.0)), ((-11.0, 22.5), (11.5, 22.5))],
                  trees=[(-13.5, -8.0, 1.2), (-14.0, 4.0, 1.3), (-13.0, 14.0, 1.1), (14.0, -9.0, 1.2), (14.5, 3.0, 1.1), (13.5, 13.0, 1.3),
                         (4.0, 25.0, 1.2), (9.0, 26.0, 1.1), (-2.0, 27.0, 1.3), (16.5, -16.0, 1.2),
                         (-18.0, 16.0, 1.4), (-22.0, 24.0, 1.3), (-14.0, 29.0, 1.4), (-26.0, 13.0, 1.5), (-9.0, 33.0, 1.3), (-31.0, 30.0, 1.6),
                         (-20.0, 38.0, 1.5), (-35.0, 20.0, 1.6), (-28.0, 44.0, 1.5), (-16.5, 7.0, 1.3), (17.0, 18.0, 1.4), (20.0, 8.0, 1.3)],
                  houses=[(-22.0, 6.0, -90.0), (-6.0, 36.0, 180.0), (21.0, 26.0, 160.0)])
    far_belt(28.0, 34.0, 44, seed=13, h=(3.5, 6.5))
    try:                                             # far tree belt (r 38-52 m) above the shrub belt
        trf = import_ph_model("island_tree_02", loc=(0, 0, -100)); rr = np.random.default_rng(1313)
        for k in range(64):
            a_ = 2 * math.pi * k / 64 + rr.uniform(-0.03, 0.03); r_ = rr.uniform(38.0, 52.0)
            instance(trf, (r_ * math.cos(a_), r_ * math.sin(a_), 0), rot=(0, 0, rr.uniform(0, 6.28)), scale=rr.uniform(1.4, 2.0))
    except Exception as e:
        print("WARN far trees X13", e)
    sprig_hedge("x_hedge_r", (-8.6, -12.0), (-8.6, 20.0), height=1.8, depth=0.85, density=120, seed=71)
    sprig_hedge("x_hedge_b", (1.0, 23.5), (-8.6, 23.5), height=1.8, depth=0.85, density=120, seed=72)
    flw = [plain("x_fl_a", srgb(236, 232, 222), rough=0.7), plain("x_fl_b", srgb(196, 206, 232), rough=0.7)]
    for k, (x, y) in enumerate(((-4.4, -2.6), (-4.6, -0.4), (-4.4, 1.8), (4.3, 3.6), (2.88, -5.84))):     # last one: hook foreground
        before = set(bpy.data.objects)
        sprig_ball(f"x_hydr_{k}", (x, y, 0.1 if k < 4 else 0.02), 0.48 if k < 4 else 0.44, density=150 if k < 4 else 280, flowers=None, seed=80 + k)          # QA r1: florets read as paper squares up close -> green shrubs only
        if k == 4:          # hook-only foreground plant: out of frame (behind the camera) from f100, hidden so it never sits in the logo zone
            for o in set(bpy.data.objects) - before:
                for f_, h_ in ((1, False), (100, True)):
                    o.hide_render = h_; o.keyframe_insert("hide_render", frame=f_)
                    for fc_ in _fcurves_of(o):
                        for kp in fc_.keyframe_points:
                            kp.interpolation = "CONSTANT"
    for k, (x, y, r) in enumerate(((1.25, -6.95, 0.46), (4.65, -5.25, 0.52))):     # QA r2: foreground shrubs framing the end (outside the logo zone)
        before = set(bpy.data.objects)
        sprig_ball(f"x_endshrub_{k}", (x, y, 0.04), r, density=280, flowers=None, seed=96 + k)
        for o in set(bpy.data.objects) - before:                    # end only (f480+): never in the hook's low flight
            for f_, h_ in ((1, True), (480, False)):
                o.hide_render = h_; o.keyframe_insert("hide_render", frame=f_)
                for fc_ in _fcurves_of(o):
                    for kp in fc_.keyframe_points:
                        kp.interpolation = "CONSTANT"
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -100))
        for k, (x, y, sc) in enumerate(((-6.8, 9.0, 1.2), (8.6, 2.0, 1.1), (-6.0, -12.5, 1.0))):
            instance(tr, (x, y, 0), rot=(0, 0, k * 2.3), scale=sc)
    except Exception as e:
        print("WARN trees X13", e)
    T_ = X13_TERRACE
    lawn_blades_v(-4.0, 4.8, -9.6, -3.4, 1500.0, 131, T_, daisies=1.2)       # camera-near front lawn (hook / Stopa / ending)
    lawn_blades_v(-4.0, 6.0, -12.5, -9.6, 700.0, 132, T_, daisies=0.6)
    lawn_blades_v(-6.9, -2.2, -3.4, 9.5, 600.0, 140, T_)
    lawn_blades_v(2.2, 6.9, -3.4, 9.5, 600.0, 141, T_)
    lawn_blades_v(-2.2, 2.2, 3.5, 9.5, 600.0, 142, T_)
    gf = area("x_fill", (0.4, -6.5, 2.0), (-1.7, -2.95, 1.4), 380, 2.5, srgb(246, 244, 240))
    gf.visible_glossy = False
    S.frame_start, S.frame_end = 1, X13_END
    baked_camera(flight_path(X13_WP, X13_END, floor=0.12, sigma=10.0, mono=True), fstop=5.0)   # QA r2: monotone (no Trojak overshoot), smoother speed
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.4                          # QA r2: no strobing foreground


def tags_X13(path_out):
    # anchor points on the parts' camera-facing faces (world metres): Stopa sleeve front, Trojak logo, Mocowanie L_3 plate
    pts = {"stopa": (-1.700, -3.012, 0.085),
           "trojak": (-1.630, -3.010, 2.570),
           "mocow": (-1.640, -0.965, 2.560)}
    anchors_to_json(pts, X13_END, path_out)


XSHOTS["X13"] = shot_X13; XTAGS["X13"] = tags_X13; XEXPO["X13"] = 0.15; XBAKED.add("X13")


# ======================================================================================================================
# X18 = RVN-0018 «Drewno i stal z bliska» (Motion / ASMR, no voice): four macro shots on ONE global timeline (hard cuts
# baked into the camera), garden work table in low morning sun. Trojak 3D (exact STEP) stands on its lower socket;
# a short planed pine beam slides into its arm and seats (same physics as RVN-0001 shot E: end of the beam supported
# on an offcut + ply shim, slows over the last ~12 mm, seats, holds).
#   a   1-110  hook: macro glide along the powder-coated arm to the RIVON logo (moving from frame 1)
#   b 111-215  macro on the beam's side grain while it slides; focus ends at the arm mouth as the end goes in
#   c 216-345  3/4: the beam slides deeper and seats (f300), hold
#   d 346-495  soft pull-back: Trojak + beam on the table in the garden; logo zone calm (lower third = table/lawn)
X18_END = 495
X18_CUTS = [1, 111, 216, 346]


def powder_coat_macro():
    """RAL 9005 powder coat for macro shots: deep black, satin, visible fine orange peel, no dust blotches."""
    m, T = new_mat("RIVON_RAL9005_macro"); b = T.b
    b.inputs["Base Color"].default_value = (0.0016, 0.0020, 0.0026, 1)
    b.inputs["Specular IOR Level"].default_value = 0.24; b.inputs["Specular Tint"].default_value = (0.62, 0.80, 1.0, 1)
    tc = T.n("ShaderNodeTexCoord")
    peel = T.noise(tc.outputs["Object"], 520.0, 3.0, 0.55); fine = T.noise(tc.outputs["Object"], 2600.0, 2.0, 0.5)
    T.l(T.maprange(fine.outputs["Fac"], 0.3, 0.7, 0.42, 0.52), b.inputs["Roughness"])
    bp = T.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.28; bp.inputs["Distance"].default_value = 0.00025
    T.l(peel.outputs["Fac"], bp.inputs["Height"])
    bv = T.n("ShaderNodeBevel"); bv.samples = 4; bv.inputs["Radius"].default_value = 0.0007
    T.l(bv.outputs[0], bp.inputs["Normal"]); T.l(bp.outputs[0], b.inputs["Normal"])
    return m


def garden_table(top_z=0.80, L=2.1, D=1.10):
    wpal = dict(early=srgb(128, 114, 98), late=srgb(100, 88, 76), knot=srgb(94, 82, 70), end_early=srgb(120, 106, 92), end_late=srgb(96, 84, 72), heart=srgb(255, 255, 255))
    m = wood("tbl18_oak", wpal, rough_side=0.82, img="coated_pine", tile=1.4, seed=0.29, lo=0.025, hi=0.09, heart_r=0.0, checks=False, end_dust=False)   # weathered, matte, darker than the beam
    nst = 8; sw = D / nst
    for i in range(nst):
        beam(f"tbl18_stave_{i}", L, (0, -D / 2 + sw * (i + 0.5), top_z - 0.02), m, rot=(0, math.radians(90), 0), w=0.04, h=sw - 0.004, r=0.0015)
    lm = wood("tbl18_leg", wpal, seed=0.77, rough_side=0.82, heart_r=0.0, checks=False, end_dust=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            beam(f"tbl18_leg{sx}{sy}", top_z - 0.04, (sx * (L / 2 - 0.16), sy * (D / 2 - 0.08), (top_z - 0.04) / 2), lm, rot=(0, 0, 0), w=0.08, r=0.002)
        beam(f"tbl18_rail{sx}", D - 0.16, (sx * (L / 2 - 0.16), 0, top_z - 0.12), lm, rot=(math.radians(90), 0, 0), w=0.05, h=0.08, r=0.002)
    return top_z


def shot_X18():
    world("brick_factory_01", 0.7, rot_deg=200, sky=dict(sky_type="NISHITA", sun_elevation=math.radians(22), sun_rotation=math.radians(205 - 90),
                                                          altitude=150.0, air_density=1.2, dust_density=2.0, _strength=0.12, sun_disc=False))
    sun(5.2, 22.0, 205.0, color=srgb(255, 218, 180), angle=1.2)          # low morning sun from the left, grazing the logo face (-Y): raking light
    soft = area("x18_soft", (0.35, -1.25, 1.75), (0.15, -0.05, 0.95), 55, 1.6, srgb(246, 246, 248))   # broad soft highlight on the black face
    soft.visible_glossy = True
    lm = varied_lawn("lawn_x18", (-0.01, 0.01, -0.01, 0.01)); tame_bounce(lm)   # QA r2: no khaki worn band under the table (read as carpet at f430-495)
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), lm, bevel=0)
    tz = garden_table()
    tro = trojak(neutral=True); tro.location = (0, 0, tz + 0.100); tro.data.materials[0] = powder_coat_macro()
    pal = dict(PINE); pal["knot"] = PINE["late"]; pal["late"] = srgb(198, 148, 92); pal["end_late"] = srgb(170, 126, 80)
    pal["end_early"] = srgb(204, 168, 120)                              # QA r1: end grain was near-white and sterile
    m = wood("pine_x18", pal, seed=0.43, tile=0.6, saw_marks=0.65)                    # macro: finer scanned fibre detail, stronger latewood
    yc, zc, L = -0.050, tz + 0.100 + 0.050, 0.62
    end_seat = 0.0030
    off_m = wood("pine_off18", seed=0.91)
    beam("support_block18", 0.18, (0.52, yc, tz + BEAM / 2), off_m, rot=(math.radians(90), 0, 0))
    rbox("shim18", (0.11, 0.16, 0.0088), (0.52, yc, tz + BEAM + 0.0044), pbr("ply_shim18", "plywood", scale=0.6, bump=0.2), bevel=0.0008)
    b = beam("beam_x18", L, (end_seat + L / 2 + 0.30, yc, zc), m)
    for f, xe in ((1, 0.42), (62, 0.42), (290, 0.012), (305, 0.0), (X18_END, 0.0)):   # waits, slides in (slows over the last ~12 mm), seats, holds
        b.location = (end_seat + xe + L / 2, yc, zc); b.keyframe_insert("location", frame=f)
    # garden around the table: hedge, hydrangeas, trees, a house far back (bokeh)
    sprig_hedge("x18_hedge", (-6.0, 3.4), (6.0, 3.4), height=1.9, depth=0.85, density=120, seed=181)
    flw = [plain("x18_fl_a", srgb(238, 232, 220), rough=0.7), plain("x18_fl_b", srgb(222, 196, 214), rough=0.7)]
    for k, (x, y) in enumerate(((-2.4, 2.4), (2.6, 2.5), (3.6, -1.6))):
        sprig_ball(f"x18_hydr_{k}", (x, y, 0.1), 0.45, density=150, flowers=[flw[k % 2]], seed=190 + k)
    polish_house("x18_house", -3.0, 13.0, -8.0, W=11.0, D=9.0,
                 openings=[(-3.6, 0.9, 1.4, 1.5), (3.8, 0.9, 1.6, 1.5), (-3.4, 3.35, 1.5, 1.45), (0.2, 3.35, 2.0, 1.45), (3.6, 3.35, 1.5, 1.45)],
                 door=(0.2, 0.02, 3.2, 2.3), furnish=False)
    neighbourhood(trees=[(-7.5, 7.0, 1.2), (6.5, 8.0, 1.3), (11.0, 2.0, 1.1), (-11.0, -1.0, 1.2), (2.0, 20.0, 1.2)], houses=[(14.0, 16.0, 200.0)])
    lawn_blades_v(-2.5, 3.5, -3.5, 2.6, 1300.0, 181, (-0.01, 0.01, -0.01, 0.01), daisies=1.0)
    lawn_blades_v(-1.6, 2.2, -2.4, -0.6, 2600.0, 182, (-0.01, 0.01, -0.01, 0.01), daisies=0.8)   # QA r1: denser in front of the table
    lawn_blades_v(-1.1, 1.4, -1.35, 0.35, 26000.0, 183, (-0.01, 0.01, -0.01, 0.01), daisies=0.0)  # QA r2: dense real lawn under/in front of the table (seen f425-495)
    S.frame_start, S.frame_end = 1, X18_END
    t = tz
    # glint sweep (review r1): a soft strip light slides past the logo face f1-60, seen only in reflections
    # QA r1: the strip sat above the camera's mirror line (its reflection fell above the arm) - now at the camera's mirror
    # height (z ~ face centre - (cam - face)), sweeping across the logo f1-64 and across the arm side again in shot b
    gl = area("x18_glint", (-0.25, -0.95, t + 0.10), (0.10, -0.10, t + 0.15), 20, 0.06, srgb(250, 248, 244), size_y=0.40)   # 6 cm wide vertical bar
    gl.visible_diffuse = False; gl.visible_glossy = True; gl.visible_camera = False
    for f_, (x_, y_, z_) in ((1, (-0.30, -0.95, t + 0.10)), (64, (0.62, -0.95, t + 0.10)), (110, (0.62, -0.95, t + 0.10)),
                             (111, (0.20, -0.58, t + 0.075)), (215, (0.56, -0.58, t + 0.095))):   # mirror of camera b: highlight sweeps toward the mouth
        gl.location = (x_, y_, z_); gl.keyframe_insert("location", frame=f_)
        gl.rotation_euler = Vector((0, 1, 0)).to_track_quat("-Z", "Y").to_euler(); gl.keyframe_insert("rotation_euler", frame=f_)
    for f_, e_ in ((1, 20.0 * AREA_SCALE), (64, 20.0 * AREA_SCALE), (80, 0.0), (110, 0.0), (111, 9.0 * AREA_SCALE), (215, 9.0 * AREA_SCALE)):   # board r2: 60 painted the whole face slate grey
        gl.data.energy = e_; gl.data.keyframe_insert("energy", frame=f_)
    gl.data.energy = 0.0; gl.data.keyframe_insert("energy", frame=216)
    # the open sleeve reads hollow (f80-110): a small soft light into the mouth, only during shot a
    ml = area("x18_mouth", (0.36, -0.05, t + 0.15), (0.0, -0.05, t + 0.15), 20, 0.05, srgb(252, 240, 222))
    for f_, e_ in ((1, 3.0 * AREA_SCALE), (110, 3.0 * AREA_SCALE), (111, 0.0)):     # QA r1: inner walls read as bare grey metal at 20
        ml.data.energy = e_; ml.data.keyframe_insert("energy", frame=f_)
    shots = [
        [(1,   (0.16, -0.98, t + 0.200), (0.09, -0.100, t + 0.150), 55.0), (110, (0.74, -0.58, t + 0.235), (0.38, -0.100, t + 0.160), 66.0)],   # full logo -> hollow sleeve mouth, beam end already coming in on the right
        [(111, (0.20, -0.56, t + 0.225), (0.49, -0.070, t + 0.150), 80.0), (215, (0.04, -0.58, t + 0.205), (0.33, -0.070, t + 0.150), 74.0)],   # QA r1: tracks the end in, glint on the arm   # end grain crosses the mouth ~f150-180 (mouth on the left)
        [(216, (0.80, -0.86, t + 0.33), (0.18, -0.05, t + 0.10), 50.0), (300, (0.62, -0.75, t + 0.29), (0.18, -0.06, t + 0.11), 45.0),
         (380, (0.66, -0.86, t + 0.40), (0.18, -0.03, t + 0.08), 42.0), (450, (0.84, -1.03, t + 0.60), (0.20, 0.02, t + 0.04), 40.0),
         (495, (0.88, -1.10, t + 0.635), (0.20, 0.02, t + 0.04), 40.0)],   # c+d one move: seat, then a continuous rise/pull-back (no jump cut)
    ]
    path = hermite_path(shots[0], 110) + hermite_path(shots[1], 215)[110:] + flight_path(shots[2], 495, floor=0.05, sigma=8.0, ease_out=0)[215:]
    baked_camera(path, fstop=3.2, cuts=(111, 216))
    cam = S.camera
    for f, fs in ((1, 2.8), (110, 2.8), (111, 3.2), (215, 3.2), (216, 5.6), (380, 5.6), (495, 6.3)):
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.45


XSHOTS["X18"] = shot_X18; XEXPO["X18"] = 0.3; XBAKED.add("X18"); XCUTS["X18"] = (111, 216)


# ======================================================================================================================
# X08 = RVN-0008 «Od detalu do całości» (Motion, no voice): ONE continuous camera move - from a macro of a Mocowanie
# belek 2 plate (inside the frame, under the rafters) up through the gap between two rafters and out to a high 3/4
# view of the whole pergola in a garden at golden hour. New garden: pavers, lounge set, house back-right, lit windows.
X08_END = 420
X08_TERRACE = (-2.3, 2.3, -3.6, 3.6)
X08_WP = [
    (1,   (1.30, -0.70, 2.40), (1.64, -0.93, 2.56), 55.0),    # macro: Mocowanie belek 2 (R_3) on the inner face of the long beam
    (70,  (1.20, -0.72, 2.47), (1.64, -0.91, 2.55), 48.0),    #   drift + focus on the plate (review r2: WP 90 -> 70, faster drift in the hook)
    (170, (1.12, -0.72, 3.05), (1.60, -0.90, 2.55), 38.0),    # rise through the gap between RAFTER_3 (y -0.96) and RAFTER_4 (y -0.48), still on the plate
    (255, (-0.60, -3.20, 4.30), (0.30, 0.10, 1.60), 28.0),    # 23.12 r2 (differ from RVN-0013): crane over the frame and out to the LEFT side...
    (345, (-4.45, -6.80, 2.95), (1.00, 0.20, -0.80), 22.0),    # ...and DOWN to standing height: low 3/4 from the front-left, dark house corner back-left (eave far above the pergola)
    (420, (-4.60, -7.00, 2.90), (1.00, 0.20, -0.80), 22.0),
]

def lounge_set(cx, cy):
    """Teak-frame outdoor sofa + two armchairs (cream cushions) + low coffee table with a small lantern."""
    teak = wood("teak_x08", OAK, seed=0.66, rough_side=0.5, heart_r=0.0, checks=False, end_dust=False)
    cush = plain("cush_x08", srgb(222, 214, 198), rough=0.95, col_var=0.08, noise_scale=40, noise_bump=0.2)
    def seat(nm, x, y, w, rot):
        rbox(nm + "_base", (w, 0.80, 0.30), (x, y, 0.17), teak, bevel=0.01, rot=(0, 0, rot))
        rbox(nm + "_cush", (w - 0.08, 0.72, 0.12), (x, y, 0.38), cush, bevel=0.035, rot=(0, 0, rot))
        bx, by = -math.sin(rot) * -0.34, math.cos(rot) * -0.34
        rbox(nm + "_back", (w - 0.08, 0.16, 0.42), (x - bx, y - by, 0.58), cush, bevel=0.05, rot=(0, 0, rot))
    seat("sofa_x08", cx, cy + 1.0, 2.0, math.pi)
    seat("arm1_x08", cx - 1.25, cy, 0.85, -math.pi / 2)
    seat("arm2_x08", cx + 1.25, cy, 0.85, math.pi / 2)
    rbox("ctable_x08", (1.0, 0.6, 0.06), (cx, cy, 0.38), teak, bevel=0.006)
    for sx in (-1, 1):
        rbox(f"ctleg_x08{sx}", (0.06, 0.5, 0.35), (cx + sx * 0.42, cy, 0.175), teak, bevel=0.004)
    lan = plain("lantern_x08", srgb(30, 30, 32), rough=0.4)
    # r2: open lantern frame (cap, base, 4 corner rods) so the warm candle-glass glow is actually seen
    rbox("lan_cap_x08", (0.13, 0.13, 0.02), (cx + 0.2, cy, 0.635), lan, bevel=0.004)
    rbox("lan_base_x08", (0.13, 0.13, 0.02), (cx + 0.2, cy, 0.42), lan, bevel=0.004)
    for sx_ in (-1, 1):
        for sy_ in (-1, 1):
            rbox(f"lan_rod_x08{sx_}{sy_}", (0.012, 0.012, 0.20), (cx + 0.2 + sx_ * 0.059, cy + sy_ * 0.059, 0.527), lan, bevel=0.002)
    glow = emission("lan_glow_x08", srgb(255, 190, 120), 6.0)
    rbox("lan_g_x08", (0.10, 0.10, 0.19), (cx + 0.2, cy, 0.527), glow, bevel=0.005)
    pl = bpy.data.lights.new("lan_pt_x08", "POINT"); pl.energy = 18; pl.color = srgb(255, 190, 120); pl.shadow_soft_size = 0.05
    po = bpy.data.objects.new("lan_pt_x08", pl); po.location = (cx + 0.2, cy, 0.56); FL.link(po, COL)


def shot_X08():
    golden_sun(4.8, 5.0, 125.0, sky_strength=0.09)                  # 23.12 r2: late golden hour, sun 7 deg from the left (end camera): warm side light, long shadows
    lm = varied_lawn("lawn_x08", X08_TERRACE); tame_bounce(lm)
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), lm, bevel=0)
    styled_pergola(0.52)
    # review r2: concrete pavers (not RVN-0013's large slabs), warm sandstone-tone kerb
    rbox("x08_terrace", (4.6, 7.2, 0.08), (0.0, 0.0, -0.0405), pbr("pavers_x08", "interlocking_concrete_pavers", scale=2.4, tint=srgb(240, 236, 230), val=1.55, sat=0.18, bump=0.45), bevel=0.004)
    rbox("x08_edge", (4.78, 7.38, 0.07), (0.0, 0.0, -0.057), pbr("kerb_x08", "concrete_floor_worn_001", scale=0.7, tint=srgb(214, 196, 168), val=1.0, sat=0.7, bump=0.5), bevel=0.012)
    lounge_set(-0.1, -0.2)
    # review r2: a different house - single-storey graphite bungalow at the left edge, gable toward the end camera, lit rooms
    polish_house("x08_house", 0.8, 16.1, 39.0, W=10.0, D=7.5, H=3.1,
                 openings=[(-3.2, 0.85, 1.5, 1.4), (3.3, 0.85, 1.5, 1.4)],
                 door=(0.0, 0.02, 2.6, 2.2), furnish=True, tint=(92, 92, 94), lit=3.0)
    neighbourhood(fences=[((-12.0, -18.0), (-12.0, 24.0)), ((-12.0, 24.0), (14.0, 24.0)), ((14.0, 24.0), (14.0, -18.0))],
                  trees=[(-14.5, -6.0, 1.3), (-15.0, 6.0, 1.2), (-14.0, 16.0, 1.4), (2.0, 27.0, 1.3), (-6.0, 28.0, 1.2), (16.0, 20.0, 1.3),
                         (17.0, -4.0, 1.2), (15.0, -14.0, 1.3), (-8.0, -16.0, 1.1)],
                  houses=[(-24.0, 8.0, -90.0), (-4.0, 38.0, 180.0)])
    # review r2: no far_belt (read as smooth hills) - the two rings of scanned trees close the skyline
    # control r2: the open field above the back/right fences -> tall leafy screen hedges just behind them (scanned sprigs)
    sprig_hedge("x08_bg_back", (-30.0, 27.5), (30.0, 27.5), height=4.5, depth=1.5, density=60, seed=861)
    sprig_hedge("x08_bg_right", (17.5, -24.0), (17.5, 27.0), height=4.5, depth=1.5, density=60, seed=862)                   # r2: only low underbrush - scanned trees (below) carry the skyline, no smooth "hills"
    sprig_hedge("x08_hedge_l", (-7.5, -10.0), (-7.5, 6.0), height=1.8, depth=0.85, density=120, seed=81)
    flw = [plain("x08_fl_a", srgb(238, 232, 220), rough=0.7), plain("x08_fl_b", srgb(226, 196, 210), rough=0.7)]
    for k, (x, y) in enumerate(((-3.6, 0.0), (-3.4, 3.0), (3.4, -2.2))):        # review r2: no hydrangea under the logo
        sprig_ball(f"x08_hydr_{k}", (x, y, 0.1), 0.46, density=150, flowers=[flw[k % 2]], seed=850 + k)
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -100))
        for k, (x, y, sc) in enumerate(((-9.0, 12.0, 1.3), (10.5, 6.0, 1.15), (-9.5, -4.0, 1.15), (-14.0, 19.0, 1.25), (9.0, 17.0, 1.2), (11.5, -3.0, 1.05))):
            instance(tr, (x, y, -0.07), rot=(0, 0, k * 1.7 + 0.4), scale=sc)   # control r2: sink the model's grey base disc
        rr = np.random.default_rng(808)                                 # r2: rings of scanned trees close the skyline (deterministic)
        for k in range(66):
            ring2 = k >= 30
            a_ = 2 * math.pi * ((k - 30 if ring2 else k) + rr.uniform(-0.35, 0.35)) / (36 if ring2 else 30)
            r_ = rr.uniform(30.0, 38.0) if ring2 else rr.uniform(20.0, 27.0)
            px, py, rot_, sc_ = r_ * math.cos(a_), r_ * math.sin(a_), rr.uniform(0, 6.28), rr.uniform(1.25, 1.9)
            if (-5.0 < px < 11.0 and 7.5 < py < 21.5) or math.hypot(px + 24.0, py - 8.0) < 8.0 or math.hypot(px + 4.0, py - 38.0) < 8.0:
                continue                                                  # keep clear of the house and the neighbours' houses
            instance(tr, (px, py, -0.07), rot=(0, 0, rot_), scale=sc_)
    except Exception as e:
        print("WARN trees X08", e)
    T_ = X08_TERRACE
    lawn_blades_v(-6.0, 6.5, -9.0, -3.6, 900.0, 801, T_, daisies=0.6)
    lawn_blades_v(-6.5, -2.3, -3.6, 8.0, 700.0, 802, T_)
    lawn_blades_v(2.3, 6.5, -3.6, 6.0, 700.0, 803, T_)
    lawn_blades_v(-7.5, 1.5, -8.5, -3.0, 5200.0, 804, T_, daisies=0.4)   # r2: low end pose - dense lawn in the near ground
    lawn_blades_v(2.3, 6.0, -3.6, 4.0, 3200.0, 805, T_)                  # r2: seen from above in the rise (f150-260): no flat green
    lawn_blades_v(-6.0, -2.3, -3.6, 4.0, 3200.0, 806, T_)
    lawn_blades_v(-7.0, 9.0, 3.6, 13.0, 1400.0, 807, T_)                 # review r2: mid-ground behind the pergola
    gf = area("x08_fill", (2.0, -6.0, 3.0), (0.0, 0.0, 1.5), 140, 3.0, srgb(236, 238, 246))      # cool sky fill so the shadow side keeps detail
    gf.visible_glossy = False
    S.frame_start, S.frame_end = 1, X08_END
    baked_camera(flight_path(X08_WP, X08_END, floor=0.02, sigma=7.0, ease_out=40, mono=True), fstop=4.0)   # review r2: monotone (no overshoot)   # macro start: floor in metres must be tiny
    cam = S.camera
    for f, fs in ((1, 2.8), (100, 2.8), (220, 6.3), (420, 8.0)):
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.4                          # review r2: crane f165-186 at ~50-85 px/f


XSHOTS["X08"] = shot_X08; XEXPO["X08"] = 0.25; XBAKED.add("X08")


# ======================================================================================================================
# X16 = RVN-0016 «Rama składa się w powietrzu» (Motion, no voice): the top frame of the pergola assembles in the air above
# four standing posts in synchronised moves - 4 Trojak 3D slide onto the long beams, the end beams slide into the sockets,
# the two halves close, the whole frame comes down onto the posts; then 22 Mocowanie belek 2 drop onto the inner faces,
# 11 rafters drop into them in a wave, screws go in. Ends as a finished pergola - nothing hangs.
# Poses: the validated engine directions (videos/weekly/engine.py schedule(): Trojak along the beam, end beams along X,
# R-half join along X, hangers and rafters from above, screws along their own axes) - only re-timed to move together.
# New garden: bright late-morning sun, gravel terrace on concrete footings, light-render bungalow back-right, beech
# hedge + larch fence, two concrete planters, a bench. Camera: front-right, descending orbit to a low 3/4 hero.
X16_END = 450
X16_LIFT, X16_JOIN = 1.15, 0.80
X16_T = dict(troj=(-25, 60), ends=(55, 115), join=(105, 170), drop=(165, 235), troj_scr=(236, 262),
             mocow=(228, 285), side_scr=(286, 310), raft0=272, raft_dur=56, raft_step=3.0, up_scr=(360, 384))
X16_WP = [   # pre-final review r1: no turn-back at WP150, posts C2/C4 not stacked behind Trojak C2, calm logo zone
    (1,   (3.55, -4.45, 4.35), (2.40, -3.15, 3.66), 42.0),     # hook: Trojak 3D C2 already sliding onto the floating beam end (lawn behind it)
    (60,  (3.75, -4.85, 4.40), (2.20, -3.00, 3.60), 36.0),     #   end beam A slides into the socket
    (150, (3.45, -8.60, 4.45), (-0.40, 0.10, 2.60), 24.0),     # pull back: halves close, the whole kit in frame
    (240, (3.35, -9.00, 4.15), (-0.50, 0.20, 1.20), 26.0),     # frame lands
    (340, (3.28, -9.25, 3.95), (-0.60, 0.25, 0.00), 27.5),     # hangers + rafter wave
    (450, (3.233, -9.435, 3.80), (-0.70, 0.30, -1.40), 28.0),  # high 3/4 hero, soft stop; terrace edge >= 107 px above the logo
]


def _x16_e(f, ab):
    a, b = ab
    u = max(0.0, min(1.0, (f - a) / float(b - a)))
    return u * u * (3 - 2 * u)


def x16_offsets(f):
    """-> {item id: (dx, dy, dz) | None (hidden)} for frame f (subframes allowed)."""
    T = X16_T; out = {}
    lift = X16_LIFT * (1 - _x16_e(f, T["drop"]))
    join = X16_JOIN * (1 - _x16_e(f, T["join"]))
    troj = 1 - _x16_e(f, T["troj"]); ends = 1 - _x16_e(f, T["ends"])
    R = {"BEAM_LONG_R", "TROJAK_C2", "TROJAK_C3", "BEAM_END_A", "BEAM_END_B"}
    for pid in ("BEAM_LONG_L", "BEAM_LONG_R", "BEAM_END_A", "BEAM_END_B", "TROJAK_C1", "TROJAK_C2", "TROJAK_C3", "TROJAK_C4"):
        d = [join if pid in R else 0.0, 0.0, lift]
        if pid.startswith("TROJAK"):
            sy = 1.0 if pid in ("TROJAK_C1", "TROJAK_C2") else -1.0      # engine: C1/C2 slide +Y, C3/C4 -Y (onto the beam ends)
            d[1] -= sy * 0.45 * troj
        if pid.startswith("BEAM_END"):
            d[0] -= 0.45 * ends   # review r1: 0.60 touched the Trojak C1/C4 sleeve (3 mm) on f35-56                                        # engine: end beams slide +X into the right-half sockets
        out[pid] = tuple(d)
    md = 0.55 * (1 - _x16_e(f, T["mocow"]))
    for i in range(11):
        for s in ("L", "R"):
            out[f"MOCOW_{s}_{i}"] = (join if s == "R" else 0.0, 0.0, lift + md)
        a = T["raft0"] + T["raft_step"] * i
        out[f"RAFTER_{i}"] = (0.0, 0.0, lift + 1.35 * (1 - _x16_e(f, (a, a + T["raft_dur"]))))
    return out


def _x16_screw_window(L):
    T = X16_T; g = {"troj": [], "side": [], "up": []}
    for i, fd in enumerate(L["fasteners"]):
        p = fd["part"]
        if p.startswith("STOPA"):
            continue
        k = "troj" if p.startswith("TROJAK") else ("up" if fd["axis_to_timber"][2] > 0.5 else "side")
        g[k].append(i)
    win = {}
    for k, ab in (("troj", T["troj_scr"]), ("side", T["side_scr"]), ("up", T["up_scr"])):
        a, b = ab; ids = sorted(g[k]); dur = 8
        for j, i in enumerate(ids):
            s = a + dur + (b - a - dur) * (j / max(1, len(ids) - 1))
            win[i] = (s - dur, s, fd_axis(L, i))
    return win


def fd_axis(L, i):
    return Vector(L["fasteners"][i]["axis_to_timber"]).normalized()


def x16_animate(f0, f1):
    """Key every moving RIVON part / timber / screw on each integer frame f0..f1 (LINEAR in wood_scenes for XLIN shots)."""
    L = FL.load_json("layout.json"); objs = {}
    for p in L["parts"]:
        objs[p["id"]] = bpy.data.objects[f"INST_{p['id']}"]
    for t in L["timber"]:
        objs[t["id"]] = bpy.data.objects[t["id"]]
    M0 = {k: o.matrix_world.copy() for k, o in objs.items()}
    swin = _x16_screw_window(L)
    scr = {i: bpy.data.objects[f"SCREW_{i:03d}"] for i in swin}
    S0 = {i: o.matrix_world.copy() for i, o in scr.items()}
    # screws of parts that move must ride with their part before they go in: hidden until their own window
    part_of = {i: L["fasteners"][i]["part"] for i in swin}
    for f in range(f0, f1 + 1):
        off = x16_offsets(f)
        for k, d in off.items():
            o = objs[k]; o.matrix_world = Matrix.Translation(Vector(d)) @ M0[k]
            o.keyframe_insert("location", frame=f)
        for i, o in scr.items():
            a, s, ax = swin[i]
            vis = f >= a
            pd = off.get(part_of[i], (0.0, 0.0, 0.0))
            u = max(0.0, min(1.0, (f - a) / float(s - a)))
            ins = 0.16 * (1 - (1 - (1 - u) ** 2.4)) if vis else 0.16
            o.matrix_world = Matrix.Translation(Vector(pd) - ax * ins) @ S0[i]
            o.keyframe_insert("location", frame=f)
            o.hide_render = not vis; o.keyframe_insert("hide_render", frame=f)
            o.hide_viewport = not vis; o.keyframe_insert("hide_viewport", frame=f)
    return list(objs.values()) + list(scr.values())


def x16_footings():
    """Concrete footings flush with the gravel under each Stopa (Stopa stands on concrete, not on gravel)."""
    con = pbr("footing_x16", "concrete_floor_worn_001", scale=0.6, tint=srgb(206, 202, 194), val=2.4, sat=0.5, bump=0.8)   # review r1: read as a dark steel plate
    for k, (x, y) in enumerate(((-1.70, -2.95), (1.70, -2.95), (1.70, 2.95), (-1.70, 2.95))):
        rbox(f"x16_foot{k}", (0.46, 0.46, 0.30), (x, y, -0.148), con, bevel=0.012)


def shot_X16():
    day_sun(4.8, 27.0, 76.0, sky_strength=0.14, col=(255, 228, 196))                     # late morning, sun from the front-left of the hero camera
    lm = varied_lawn("lawn_x16", (-2.6, 2.6, -3.9, 3.9)); tame_bounce(lm)
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), lm, bevel=0)
    styled_pergola(0.44)
    gravel = pbr("gravel_x16", "gravel_floor_02", scale=1.6, tint=srgb(232, 224, 210), val=1.12, sat=0.85, bump=2.0)
    rbox("x16_gravel", (5.2, 7.8, 0.07), (0.0, 0.0, -0.036), gravel, bevel=0.01)
    steel_edge = plain("edge_x16", srgb(58, 52, 44), rough=0.7)           # corten-brown timber-look edging board, not steel RIVON
    for sx in (-1, 1):
        rbox(f"x16_edge_x{sx}", (0.03, 7.86, 0.09), (sx * 2.615, 0.0, -0.03), steel_edge, bevel=0.004)
        rbox(f"x16_edge_y{sx}", (5.26, 0.03, 0.09), (0.0, sx * 3.915, -0.03), steel_edge, bevel=0.004)
    x16_footings()
    # bench + planters (props only)
    oakb = wood("oak_bench_x16", OAK, seed=0.31, rough_side=0.55, checks=False, end_dust=False)
    rbox("x16_bench", (0.42, 1.8, 0.05), (-0.95, 0.6, 0.44), oakb, bevel=0.006)
    for sy in (-1, 1):
        rbox(f"x16_bench_leg{sy}", (0.38, 0.06, 0.42), (-0.95, 0.6 + sy * 0.75, 0.21), oakb, bevel=0.004)
    pc_ = pbr("planter_x16", "concrete_floor_worn_001", scale=0.5, tint=srgb(178, 176, 172), val=0.9, sat=0.3, bump=0.4)
    for k, (x, y) in enumerate(((1.25, 1.8), (-1.5, -1.8))):   # control r1: no planter behind Trojak C2 in the hook, all 4 Stopa visible at the end
        rbox(f"x16_planter{k}", (0.6, 0.6, 0.55), (x, y, 0.275), pc_, bevel=0.015)
        sprig_ball(f"x16_box{k}", (x, y, 0.75), 0.36, density=150, flowers=None, seed=1600 + k, squash=0.9)
    # house: light-render bungalow, back-right, its long side to the garden, flat-ish pitch
    polish_house("x16_house", 11.5, 13.0, -18.0, W=13.0, D=8.0, H=3.2, pitch=22.0,
                 openings=[(-4.2, 0.85, 1.6, 1.4), (4.0, 0.85, 1.6, 1.4)], door=(0.2, 0.02, 3.2, 2.25), furnish=True, tint=(168, 150, 128))
    sprig_hedge("x16_hedge_b", (-11.0, 21.5), (18.0, 21.5), height=1.8, depth=0.8, density=120, seed=1664)   # review r1: beech hedge, not RVN-0008's plank fence
    neighbourhood(fences=[((-11.0, -16.0), (-11.0, 22.0))],
                  trees=[(-13.5, -4.0, 1.3), (-14.0, 9.0, 1.2), (-6.0, 25.0, 1.3), (4.0, 26.0, 1.2), (20.0, 2.0, 1.25), (21.0, 14.0, 1.3)],
                  houses=[(-20.0, 14.0, -90.0)])
    sprig_hedge("x16_bg_back", (-30.0, 25.5), (30.0, 25.5), height=4.5, depth=1.5, density=60, seed=1661)
    sprig_hedge("x16_bg_left", (-14.5, -24.0), (-14.5, 25.0), height=4.5, depth=1.5, density=60, seed=1662)
    sprig_hedge("x16_hedge_l", (-6.5, -8.0), (-6.5, 9.0), height=1.6, depth=0.8, density=120, seed=1663)
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -100))
        rr = np.random.default_rng(1616)
        for k in range(60):
            ring2 = k >= 28
            a_ = 2 * math.pi * ((k - 28 if ring2 else k) + rr.uniform(-0.35, 0.35)) / (32 if ring2 else 28)
            r_ = rr.uniform(30.0, 38.0) if ring2 else rr.uniform(21.0, 27.0)
            px, py = r_ * math.cos(a_), r_ * math.sin(a_)
            if math.hypot(px - 11.5, py - 13.0) < 10.0 or math.hypot(px + 20.0, py - 14.0) < 8.0:
                continue
            instance(tr, (px, py, -0.12), rot=(0, 0, rr.uniform(0, 6.28)), scale=rr.uniform(1.2, 1.9))
    except Exception as e:
        print("WARN trees X16", e)
    T_ = (-2.62, 2.62, -3.93, 3.93)
    lawn_blades_v(-6.0, 9.0, -11.0, -3.93, 2600.0, 1601, T_, daisies=0.5)
    lawn_blades_v(2.62, 9.0, -3.93, 8.0, 1600.0, 1602, T_)
    lawn_blades_v(-6.5, -2.62, -3.93, 8.0, 1200.0, 1603, T_)
    lawn_blades_v(-6.5, 9.0, 3.93, 12.0, 900.0, 1604, T_)
    gf = area("x16_fill", (6.0, -7.0, 3.5), (0.0, 0.0, 1.5), 120, 3.0, srgb(236, 240, 248)); gf.visible_glossy = False
    S.frame_start, S.frame_end = 1, X16_END
    a_ = max(1, A.start - 2); b_ = min(X16_END, A.end + 2)
    XLIN.update(o.name for o in x16_animate(a_, b_))
    baked_camera(flight_path(X16_WP, X16_END, floor=0.15, sigma=9.0, ease_out=50, mono=True), fstop=8.0)
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.4


XLIN = globals().get("XLIN", set())
XSHOTS["X16"] = shot_X16; XEXPO["X16"] = 0.1; XBAKED.add("X16")


# ======================================================================================================================
# X06 = RVN-0006 «Pergola od zera» (Motion / timelapse, no voice, natural sounds): from four concrete footings in an empty
# lawn to the finished pergola - part after part, while the sun sweeps across the sky (shadows turn: the timelapse cue).
# Same validated assembly directions as X16 (Trojak along the beam, end beams along X, R-half join, hangers/rafters from
# above, screws along their axes) but SEQUENTIAL and quick, plus Stopa and posts arriving first. Eye-level slider move
# from the front-left (X16: high 3/4 from the front-right). New garden: no terrace (pergola on the lawn over footings),
# brick-red two-storey house behind, apple-tree ring, low box hedge, gravel path, wooden garden chairs at the end.
X06_END = 450
X06_T = dict(stopa0=-2, stopa_step=6, stopa_dur=12, anch=(18, 38), post0=36, post_step=9, post_dur=16, post_scr=(80, 96),   # pre-final r1: Stopa side screws AFTER the posts
             troj=(98, 128), ends=(124, 152), join=(148, 176), drop=(172, 204), troj_scr=(205, 226),
             mocow0=218, mocow_step=1.6, mocow_dur=14, side_scr=(262, 286), raft0=282, raft_step=5.0, raft_dur=18,
             up_scr=(346, 372))
X06_LIFT, X06_JOIN = 0.55, 0.80
X06_CUTS = (280, 352)
X06_WP = [     # pre-final r1 (review_preview.md, p1.json): whole assembly incl. Trojak C2 + join inside x 95-935; rear posts never behind front ones
    (1,   (-2.20, -4.30, 0.50), (-1.70, -2.95, 0.12), 35.0),    # hook: low close on footing C1, Stopa C1 just above it
    (45,  (-2.50, -5.00, 0.90), (-1.40, -2.50, 0.50), 30.0),    #   Stopa C2-C4 land behind, rise as the first post drops
    (110, (-3.90, -10.30, 2.30), (0.80, -1.20, 1.95), 23.5),    # wider and further left: the right half (C2 with the join) in frame from f110 (control r2: P2 lean-in reverted - turn at f113-118)
    (450, (-3.10, -10.40, 3.60), (0.75, -0.20, 0.05), 29.0),    # slow slide right + rise: finished pergola, chairs, all four posts
]


def x06_offsets(f):
    """-> {id: (dx, dy, dz, visible)}"""
    T = X06_T; e = _x16_e; out = {}
    for k in range(4):
        a = T["stopa0"] + T["stopa_step"] * k
        out[f"STOPA_C{k+1}"] = (0.0, 0.0, 0.30 * (1 - e(f, (a, a + T["stopa_dur"]))), f >= a)      # pre-final r1: short drop (no 50 px smear in the hook)
        a = T["post0"] + T["post_step"] * k
        out[f"POST_C{k+1}"] = (0.0, 0.0, 2.2 * (1 - e(f, (a, a + T["post_dur"]))), f >= a)
    lift = X06_LIFT * (1 - e(f, T["drop"])); join = X06_JOIN * (1 - e(f, T["join"]))
    troj = 1 - e(f, T["troj"]); ends = 1 - e(f, T["ends"])
    R = {"BEAM_LONG_R", "TROJAK_C2", "TROJAK_C3", "BEAM_END_A", "BEAM_END_B"}
    show = f >= T["troj"][0] - 6
    for pid in ("BEAM_LONG_L", "BEAM_LONG_R", "BEAM_END_A", "BEAM_END_B", "TROJAK_C1", "TROJAK_C2", "TROJAK_C3", "TROJAK_C4"):
        d = [join if pid in R else 0.0, 0.0, lift]
        if pid.startswith("TROJAK"):
            sy = 1.0 if pid in ("TROJAK_C1", "TROJAK_C2") else -1.0
            d[1] -= sy * 0.45 * troj
        if pid.startswith("BEAM_END"):
            d[0] -= 0.45 * ends
        # the frame parts come down from above into their (lifted) start pose just before they move
        app = 1.6 * (1 - e(f, (T["troj"][0] - 6, T["troj"][0] + 6)))
        out[pid] = (d[0], d[1], d[2] + app, show)
    for i in range(11):
        for j, s in enumerate(("L", "R")):
            a = T["mocow0"] + T["mocow_step"] * (2 * i + j)
            out[f"MOCOW_{s}_{i}"] = (0.0, 0.0, 0.7 * (1 - e(f, (a, a + T["mocow_dur"]))), f >= a)
        a = T["raft0"] + T["raft_step"] * i
        out[f"RAFTER_{i}"] = (0.0, 0.0, (2.60 + 0.16 * i) * (1 - e(f, (a, a + T["raft_dur"]))), f >= a)   # control r3: start above the cutaway frame (camera z 3.9)
    return out


def _x06_screw_window(L):
    T = X06_T; g = {"anch": [], "post": [], "troj": [], "side": [], "up": []}
    for i, fd in enumerate(L["fasteners"]):
        p = fd["part"]
        k = (("anch" if fd.get("kind") == "anchor" else "post") if p.startswith("STOPA")
             else ("troj" if p.startswith("TROJAK") else ("up" if fd["axis_to_timber"][2] > 0.5 else "side")))
        g[k].append(i)
    win = {}
    for k, ab in (("anch", T["anch"]), ("post", T["post_scr"]), ("troj", T["troj_scr"]), ("side", T["side_scr"]), ("up", T["up_scr"])):
        a, b = ab; ids = sorted(g[k]); dur = 6
        for j, i in enumerate(ids):
            s = a + dur + (b - a - dur) * (j / max(1, len(ids) - 1))
            win[i] = (s - dur, s, fd_axis(L, i))
    return win


X06_FADE = 6          # pre-final r1: parts fade in over 6 frames instead of popping in (object colour alpha -> shader)
_X06_ALPHA_MATS = set()


def x06_alpha_material(o):
    """Wrap every material of o: Mix(Transparent, original) by Object Info Alpha. Alpha 1 = unchanged look."""
    for sl in o.material_slots:
        m = sl.material
        if m is None or m.name in _X06_ALPHA_MATS or not m.use_nodes:
            continue
        nt = m.node_tree; N = nt.nodes
        outs = [n for n in N if n.type == "OUTPUT_MATERIAL" and n.is_active_output] or [n for n in N if n.type == "OUTPUT_MATERIAL"]
        if not outs or not outs[0].inputs["Surface"].links:
            continue
        out = outs[0]; src = out.inputs["Surface"].links[0].from_socket
        oi = N.new("ShaderNodeObjectInfo"); tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
        nt.links.new(oi.outputs["Alpha"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(src, mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        _X06_ALPHA_MATS.add(m.name)


def x06_key_alpha(o, f, a0, fade=True):
    al = 1.0 if not fade else max(0.0, min(1.0, (f - a0 + 1) / float(X06_FADE)))
    o.color = (1.0, 1.0, 1.0, al); o.keyframe_insert("color", frame=f)


def x06_animate(f0, f1):
    L = FL.load_json("layout.json"); objs = {}; meshes = {}
    for p in L["parts"]:
        o = bpy.data.objects[f"INST_{p['id']}"]; objs[p["id"]] = o; meshes[p["id"]] = list(o.children)
    for t in L["timber"]:
        o = bpy.data.objects[t["id"]]; objs[t["id"]] = o; meshes[t["id"]] = [o]
    M0 = {k: o.matrix_world.copy() for k, o in objs.items()}
    swin = _x06_screw_window(L)
    scr = {i: bpy.data.objects[f"SCREW_{i:03d}"] for i in swin}
    S0 = {i: o.matrix_world.copy() for i, o in scr.items()}
    keyed = set()
    first = {}                                                     # first visible frame of every part (analytic: independent of f0)
    for f in range(-20, X06_END + 1):
        for k, v in x06_offsets(f).items():
            if v[3] and k not in first:
                first[k] = f
    nofade = {"STOPA_C1", "POST_C1"}                               # C1 Stopa is the hook (seen from f1), post C1 enters from above the frame
    for k in first:
        for m in meshes[k]:
            x06_alpha_material(m)
    for i in swin:
        x06_alpha_material(scr[i])
    for f in range(f0, f1 + 1):
        off = x06_offsets(f)
        for k, (dx, dy, dz, vis) in off.items():
            o = objs[k]; o.matrix_world = Matrix.Translation(Vector((dx, dy, dz))) @ M0[k]
            o.keyframe_insert("location", frame=f)
            for m in meshes[k]:
                m.hide_render = not vis; m.keyframe_insert("hide_render", frame=f)
                m.hide_viewport = not vis; m.keyframe_insert("hide_viewport", frame=f)
                x06_key_alpha(m, f, first[k], fade=k not in nofade)
                keyed.add(m.name)
        for i, o in scr.items():
            a, s, ax = swin[i]; vis = f >= a
            u = max(0.0, min(1.0, (f - a) / float(s - a)))
            ins = 0.16 * (1 - u) ** 2.4 if vis else 0.16
            o.matrix_world = Matrix.Translation(-ax * ins) @ S0[i]
            o.keyframe_insert("location", frame=f)
            o.hide_render = not vis; o.keyframe_insert("hide_render", frame=f)
            o.hide_viewport = not vis; o.keyframe_insert("hide_viewport", frame=f)
            x06_key_alpha(o, f, int(math.ceil(a)))
    return [o.name for o in objs.values()] + [o.name for o in scr.values()]


X06_FURN = 370        # 24.12: two slatted larch garden chairs + a low side table settle under the finished pergola (timelapse end)


def x06_furniture():
    """-> list of (object, arrival frame). Props only (no RIVON parts). Every board has its fibres along its long axis
    (wood() runs the grain along object Z: horizontal boards are built Z-long and tipped over)."""
    lar = wood("larch_chair_x06", OAK, seed=0.47, rough_side=0.6, heart_r=0.0, checks=False, end_dust=False)
    out = []
    def part(nm, size, loc, rot, cx, cy, yaw, fa):
        c, s_ = math.cos(yaw), math.sin(yaw)
        wx, wy = cx + c * loc[0] - s_ * loc[1], cy + s_ * loc[0] + c * loc[1]
        o = rbox(nm, size, (wx, wy, loc[2] - 0.05), lar, bevel=0.004, rot=(rot[0], rot[1], rot[2] + yaw)); out.append((o, fa))   # feet in the grass
    def chair(nm, cx, cy, yaw, fa):
        H = math.pi / 2
        for sx in (-1, 1):
            part(f"{nm}_fleg{sx}", (0.045, 0.045, 0.64), (sx * 0.27, -0.24, 0.32), (0, 0, 0), cx, cy, yaw, fa)     # front legs carry the arms
            part(f"{nm}_rleg{sx}", (0.045, 0.045, 0.86), (sx * 0.27, 0.24, 0.43), (0, 0, 0), cx, cy, yaw, fa)      # rear legs carry the back
            part(f"{nm}_arm{sx}", (0.07, 0.025, 0.60), (sx * 0.27, -0.01, 0.6525), (H, 0, 0), cx, cy, yaw, fa)
            part(f"{nm}_rail{sx}", (0.05, 0.025, 0.50), (sx * 0.27, 0.0, 0.40), (H, 0, 0), cx, cy, yaw, fa)
        for sy in (-1, 1):                                                       # cross rails under the seat-board ends
            part(f"{nm}_xrail{sy}", (0.025, 0.05, 0.50), (0.0, sy * 0.235, 0.40), (0, H, 0), cx, cy, yaw, fa)
        for k in range(5):
            part(f"{nm}_seat{k}", (0.085, 0.022, 0.52), (-0.20 + k * 0.10, 0.0, 0.424), (H, 0, 0), cx, cy, yaw, fa)
        for k in range(3):
            part(f"{nm}_back{k}", (0.075, 0.022, 0.50), (0.0, 0.245, 0.56 + k * 0.10), (0, H, 0), cx, cy, yaw, fa)
    chair("x06_chair_a", 0.05, 0.15, math.radians(59.5), X06_FURN)      # side by side across the table, both read in profile from the end camera
    chair("x06_chair_b", 1.15, -0.55, math.radians(-120.5), X06_FURN + 5)
    ft = X06_FURN + 9; tx, ty = 0.60, -0.20
    for sx in (-1, 1):
        for sy in (-1, 1):
            part(f"x06_tbl_leg{sx}{sy}", (0.04, 0.04, 0.42), (sx * 0.21, sy * 0.21, 0.21), (0, 0, 0), tx, ty, 0.3, ft)
    for sy in (-1, 1):                                                           # battens under the top boards
        part(f"x06_tbl_bat{sy}", (0.04, 0.04, 0.50), (0.0, sy * 0.21, 0.40), (0, math.pi / 2, 0), tx, ty, 0.3, ft)
    for k in range(5):
        part(f"x06_tbl_top{k}", (0.09, 0.022, 0.52), (-0.21 + k * 0.105, 0.0, 0.431), (math.pi / 2, 0, 0), tx, ty, 0.3, ft)
    return out


def x06_furniture_animate(items, f0, f1, drop=0.55, dur=12):
    e = _x16_e; names = []
    for o, fa in items:
        z0 = o.location.z; x06_alpha_material(o)
        for f in range(f0, f1 + 1):
            o.location.z = z0 + drop * (1 - e(f, (fa, fa + dur))); o.keyframe_insert("location", frame=f)
            vis = f >= fa; o.hide_render = not vis; o.keyframe_insert("hide_render", frame=f)
            o.hide_viewport = not vis; o.keyframe_insert("hide_viewport", frame=f)
            x06_key_alpha(o, f, fa)
        names.append(o.name)
    return names


def x06_wall_texture(m):
    """Base Color x two Object-space noises (2.5 -> 0.94-1.06, 0.8 -> 0.97-1.03): the wall stops reading as flat plastic."""
    if m is None:
        return
    nt = m.node_tree; N = nt.nodes; Lk = nt.links.new
    b = next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)
    if b is None or not b.inputs["Base Color"].links:
        return
    src = b.inputs["Base Color"].links[0].from_socket
    tc = N.new("ShaderNodeTexCoord"); cur = src
    for sc, lo, hi in ((2.5, 0.88, 1.12), (0.8, 0.94, 1.06), (6.0, 0.96, 1.04)):   # final QA r1 D2: sigma >= 3
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = sc; nz.inputs["Detail"].default_value = 3.0
        Lk(tc.outputs["Object"], nz.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.35; mr.inputs["From Max"].default_value = 0.65
        mr.inputs["To Min"].default_value = lo; mr.inputs["To Max"].default_value = hi; Lk(nz.outputs["Fac"], mr.inputs["Value"])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
        Lk(cur, mx.inputs[6]); Lk(mr.outputs[0], mx.inputs[7]); cur = mx.outputs[2]
    Lk(cur, b.inputs["Base Color"])


def shot_X06():
    sn = day_sun(4.6, 32.0, 205.0, sky_strength=0.14, col=(255, 230, 200))
    sky = [n for n in S.world.node_tree.nodes if n.type == "TEX_SKY"]
    for f, az, el, col in ((1, 205.0, 32.0, (255, 232, 206)), (X06_END, 300.0, 24.0, (255, 214, 174))):   # timelapse: sun sweeps ~95 deg, sinks 8 deg, warms
        d = Vector((math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
        sn.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sn.keyframe_insert("rotation_euler", frame=f)
        sn.data.color = srgb(*col); sn.data.keyframe_insert("color", frame=f)
        for n in sky:
            n.sun_rotation = math.radians(az - 90); n.keyframe_insert("sun_rotation", frame=f)
            n.sun_elevation = math.radians(el); n.keyframe_insert("sun_elevation", frame=f)
    lm = varied_lawn("lawn_x06", (90.0, 90.4, -90.4, -90.0)); tame_bounce(lm)      # 24.12: no terrace - the worn-band rect is parked far off-camera (was a pale square at the origin)
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), lm, bevel=0)
    styled_pergola(0.61)
    con = pbr("footing_x06", "concrete_floor_worn_001", scale=0.6, tint=srgb(206, 202, 194), val=2.2, sat=0.5, bump=0.8)
    for k, (x, y) in enumerate(((-1.70, -2.95), (1.70, -2.95), (1.70, 2.95), (-1.70, 2.95))):
        rbox(f"x06_foot{k}", (0.42, 0.42, 0.30), (x, y, -0.150), con, bevel=0.012)
    # gravel stepping path from the house to the pergola + low clipped box hedge along it
    gravel = pbr("gravel_x06", "gravel_concrete", scale=1.2, tint=srgb(220, 214, 204), val=1.05, sat=0.8, bump=1.2)
    rbox("x06_path", (1.1, 9.0, 0.05), (0.0, 8.0, -0.045), gravel, bevel=0.01)
    sprig_hedge("x06_box_l", (-0.85, 3.9), (-0.85, 12.0), height=0.55, depth=0.45, density=140, seed=611)
    sprig_hedge("x06_box_r", (0.85, 3.9), (0.85, 12.0), height=0.55, depth=0.45, density=140, seed=612)
    polish_house("x06_house", -1.0, 17.0, 4.0,                                  # 24.12: front facade (windows, door) faces the path and the pergola (was 184: blank back wall)
                  W=12.0, D=9.0, H=5.8, pitch=38.0,
                 openings=[(-3.6, 0.9, 1.4, 1.4), (3.6, 0.9, 1.4, 1.4), (-3.6, 3.3, 1.3, 1.3), (0.0, 3.3, 1.3, 1.3), (3.6, 3.3, 1.3, 1.3)],
                 door=(0.0, 0.02, 1.1, 2.2), furnish=True, tint=(150, 102, 86))           # brick-red render (X13 white, X08 graphite, X16 sand)
    x06_wall_texture(bpy.data.materials.get("x06_house_render"))      # control r1 (B): mid-scale render variation, X06 only
    neighbourhood(fences=[((14.0, -16.0), (14.0, 24.0))], trees=[], houses=[])
    sprig_hedge("x06_bg_left", (-15.0, -20.0), (-15.0, 26.0), height=3.2, depth=1.2, density=70, seed=613)
    sprig_hedge("x06_bg_back", (-30.0, 27.0), (30.0, 27.0), height=4.5, depth=1.5, density=60, seed=614)
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -100))
        for k, (x, y, sc) in enumerate(((-8.0, 4.0, 1.05), (-9.5, 11.0, 1.15), (8.5, 6.0, 1.1), (9.5, -4.5, 1.0))):     # apple trees in the lawn
            instance(tr, (x, y, -0.12), rot=(0, 0, k * 1.9 + 0.3), scale=sc)
        rr = np.random.default_rng(606)
        for k in range(58):
            ring2 = k >= 28
            a_ = 2 * math.pi * ((k - 28 if ring2 else k) + rr.uniform(-0.35, 0.35)) / (30 if ring2 else 28)
            r_ = rr.uniform(30.0, 38.0) if ring2 else rr.uniform(21.0, 27.0)
            px, py = r_ * math.cos(a_), r_ * math.sin(a_)
            if math.hypot(px + 1.0, py - 17.0) < 9.0:
                continue
            instance(tr, (px, py, -0.12), rot=(0, 0, rr.uniform(0, 6.28)), scale=rr.uniform(1.2, 1.9))
    except Exception as e:
        print("WARN trees X06", e)
    T_ = (90.0, 90.4, -90.4, -90.0)
    lawn_blades_v(-9.0, 6.0, -12.0, -3.4, 2600.0, 601, T_, daisies=0.6)
    lawn_blades_v(-9.0, 7.0, -3.4, 4.0, 2000.0, 602, T_, daisies=0.3)
    lawn_blades_v(-9.0, 9.0, 4.0, 14.0, 900.0, 603, T_)
    lawn_blades_v(7.0, 13.8, -3.4, 4.0, 700.0, 604, T_)      # final QA r1 D3: no smooth pale plane right of the blades up to the fence
    lawn_blades_v(9.0, 13.8, 4.0, 14.0, 500.0, 605, T_)
    # control r1 (A): two low shrubs in the lower right of the end frame (not in the logo zone, 2.6 m+ off the camera path)
    # final QA r1 D1: denser sprigs, the smooth core is not seen by the camera / in reflections, moved below the descriptor
    sprig_ball("x06_shrub_a", (-0.70, -7.45, 0.20), 0.42, density=420, flowers=None, seed=631, squash=0.75)
    sprig_ball("x06_shrub_b", (-1.30, -7.75, 0.18), 0.35, density=420, flowers=None, seed=632, squash=0.75)
    for nm in ("x06_shrub_a", "x06_shrub_b"):
        co = bpy.data.objects.get(nm)
        if co is not None:
            co.visible_camera = False; co.visible_glossy = False
    gf = area("x06_fill", (-6.0, -8.0, 3.5), (0.0, 0.0, 1.3), 110, 3.0, srgb(236, 240, 248)); gf.visible_glossy = False
    S.frame_start, S.frame_end = 1, X06_END
    a_ = max(1, A.start - 2); b_ = min(X06_END, A.end + 2)
    XLIN.update(x06_animate(a_, b_))
    XLIN.update(x06_furniture_animate(x06_furniture(), a_, b_))
    wide = flight_path(X06_WP, X06_END, floor=0.10, sigma=14.0, ease_out=40, mono=True)       # = final r1 camera (validated)
    # final QA r2: one cutaway inside the frame for the rafter wave (f280-351): from above the front end beam, looking along
    # the pergola - Mocowanie belek 2 on both inner faces, rafters drop in one after another away from the camera; back to the
    # unchanged wide shot at f352 for the screws, the chairs and the logo
    cut = hermite_path([(280, (-1.00, -4.60, 3.90), (-0.05, 0.20, 2.30), 26.0), (351, (-0.86, -4.28, 3.80), (-0.03, 0.30, 2.32), 27.0)], 351)
    baked_camera(wide[:279] + cut[279:351] + wide[351:], fstop=8.0, cuts=X06_CUTS)
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.4


XSHOTS["X06"] = shot_X06; XEXPO["X06"] = 0.1; XBAKED.add("X06"); XCUTS["X06"] = X06_CUTS


# ======================================================================================================================
# X02 = RVN-0002 «Słup, dwie belki, Trojak 3D» (Motion, no voice): ONE corner (C1) close up - Trojak 3D slides along the
# long beam onto its end (macro), the end beam slides into the second sleeve against the long beam's inner face (3/4 from
# above, logo face), the assembled frame comes down and the post top enters the lower sleeve (low camera looking up),
# then one monotone pull-back to the whole corner (post on Stopa on a concrete footing) in a winter garden.
# Same validated directions as X16 (Trojak along the beam, end beams along X, R-half join along X, frame drops onto the
# posts) - re-timed for one corner; no hangers / rafters in this film (a bare frame), no screw close-ups: the Trojak screws
# sit on the inner faces / undersides and are switched on at the cut to the pull-back (camera outside and above them).
# New garden (not X13/X18/X08/X16/X06): low winter midday sun, dormant khaki lawn, bare deciduous trees, firs and pines,
# a dark vertical-board «stodoła» house, a clipped evergreen hedge.
X02_END = 450
X02_LIFT, X02_JOIN = 0.60, 0.45     # pre-final r1 P1.1: shorter join (gap to the C1/C4 sockets ~0.25 m) - the end beam is in frame from f<=80
X02_T = dict(troj=(-15, 60), join=(64, 146), drop=(176, 250), scr_on=271)
X02_CUTS = (76, 166, 271)


def _x02_drop(f, ab):
    """Frame drop: slow start, then it keeps falling and stops within the last ~4 frames (pre-final r1 P2.4: the main hit
    lands on a fast stop, not on a smoothstep standstill). Monotone, never past 1."""
    a, b = ab; u = max(0.0, min(1.0, (f - a) / float(b - a)))
    u0 = 1.0 - 4.0 / (b - a)
    if u <= u0:
        return u * u
    g0, m0, h, d = u0 * u0, 2 * u0, 1.0 - u0, 1.0 - u0 * u0
    s = (u - u0) / h
    return g0 + (2 * s ** 3 - 3 * s * s + 1) * 0 + (s ** 3 - 2 * s * s + s) * h * m0 + (-2 * s ** 3 + 3 * s * s) * d


def x02_offsets(f):
    T = X02_T; e = _x16_e; out = {}
    lift = X02_LIFT * (1 - _x02_drop(f, T["drop"])); join = X02_JOIN * (1 - e(f, T["join"]))
    troj = 1 - e(f, T["troj"])
    R = {"BEAM_LONG_R", "TROJAK_C2", "TROJAK_C3", "BEAM_END_A", "BEAM_END_B"}
    for pid in ("BEAM_LONG_L", "BEAM_LONG_R", "BEAM_END_A", "BEAM_END_B", "TROJAK_C1", "TROJAK_C2", "TROJAK_C3", "TROJAK_C4"):
        d = [join if pid in R else 0.0, 0.0, lift]
        if pid in ("TROJAK_C1", "TROJAK_C4"):                            # pre-final r1 P1.1: only the L-half Trojak slide (C2/C3 never seen)
            sy = 1.0 if pid == "TROJAK_C1" else -1.0                     # engine: C1 slides +Y, C4 -Y (onto the beam ends)
            d[1] -= sy * 0.45 * troj
        out[pid] = tuple(d)                                              # end beams sit in the C2/C3 sockets from f1
    return out


def x02_animate(f0, f1):
    L = FL.load_json("layout.json"); objs = {}
    for p in L["parts"]:
        objs[p["id"]] = bpy.data.objects[f"INST_{p['id']}"]
    for t in L["timber"]:
        objs[t["id"]] = bpy.data.objects[t["id"]]
    # bare frame: no hangers, no rafters (and none of their screws)
    for k, o in objs.items():
        if k.startswith("MOCOW") or k.startswith("RAFTER"):
            for m in [o] + list(o.children_recursive):
                m.hide_render = True; m.hide_viewport = True
    trs = []
    for i, fd in enumerate(L["fasteners"]):
        o = bpy.data.objects.get(f"SCREW_{i:03d}")
        if o is None:
            continue
        p = fd["part"]
        if p.startswith("MOCOW"):
            o.hide_render = True; o.hide_viewport = True
        elif p.startswith("TROJAK"):
            trs.append(o)
    M0 = {k: o.matrix_world.copy() for k, o in objs.items()}
    moving = []
    for f in range(f0, f1 + 1):
        off = x02_offsets(f)
        for k, d in off.items():
            o = objs[k]; o.matrix_world = Matrix.Translation(Vector(d)) @ M0[k]
            o.keyframe_insert("location", frame=f)
        for o in trs:                           # switched on at the cut to the pull-back (inner faces / undersides: not seen)
            vis = f >= X02_T["scr_on"]
            o.hide_render = not vis; o.keyframe_insert("hide_render", frame=f)
            o.hide_viewport = not vis; o.keyframe_insert("hide_viewport", frame=f)
    return [objs[k].name for k in x02_offsets(1)]


def x02_bare_trees(tr, spots):
    """Winter deciduous trees: copies of island_tree_02 with the leaf faces removed (trunk + branches only)."""
    import bmesh
    done = {}
    for o in [c for c in tr.children_recursive if c.type == "MESH"]:
        me = o.data
        if me.name in done:
            continue
        li = [i for i, m in enumerate(me.materials) if m and "leaves" in m.name.lower()]
        nm = me.copy(); nm.name = me.name + "_bare"
        bm = bmesh.new(); bm.from_mesh(nm)
        bmesh.ops.delete(bm, geom=[f_ for f_ in bm.faces if f_.material_index in li], context="FACES")
        bm.to_mesh(nm); bm.free(); done[me.name] = nm
    out = []
    for k, (x, y, sc, rz) in enumerate(spots):
        r = instance(tr, (x, y, -0.12), rot=(0, 0, rz), scale=sc)
        for c in r.children_recursive:
            if c.type == "MESH" and c.data.name in done:
                c.data = done[c.data.name]
        out.append(r)
    return out


def x02_stodola(name, cx, cy, rot_deg):
    """Dark vertical-board barn house («stodoła»): steep gable, big glazing, boards run vertically on the facade."""
    polish_house(name, cx, cy, rot_deg, W=10.0, D=8.0, H=3.4, pitch=48.0,
                 openings=[(-2.6, 0.5, 2.4, 2.0), (2.8, 0.9, 1.2, 1.4)],      # pre-final r1 P0.1: no opening above the eaves (it poked through the roof)
                 door=(-0.1, 0.02, 1.0, 2.2), furnish=True, tint=(70, 64, 58))
    planks = pbr(name + "_planks", "dark_wooden_planks", scale=1.6, tint=srgb(120, 112, 104), val=0.9, sat=0.6, bump=0.8, rot_y=90.0)
    for o in bpy.data.objects:
        if o.name.startswith(name) and o.type == "MESH":
            for i, m in enumerate(o.data.materials):
                if m and m.name == name + "_render":
                    o.data.materials[i] = planks


X02_SHOTS = [
    [(1,  (-2.55, -3.80, 3.65), (-1.70, -3.08, 3.13), 45.0), (75,  (-2.42, -3.66, 3.56), (-1.70, -3.00, 3.12), 50.0)],     # 3/4 from above-left: Trojak slides along the beam onto its end
    [(76, (-0.80, -4.25, 3.45), (-1.56, -2.95, 3.28), 34.0), (165, (-0.95, -4.10, 3.40), (-1.60, -2.95, 3.27), 37.0)],     # front-right, a little above: logo face at an angle, end beam slides in toward the node
    [(166, (-2.95, -4.55, 1.70), (-1.70, -2.95, 2.66), 35.0), (270, (-2.87, -4.42, 1.75), (-1.70, -2.95, 2.60), 36.0)],   # pre-final r1 P2.3: firs into the lower frame    # low, looking up: frame comes down onto the post
    [(271, (-2.20, -3.70, 3.02), (-1.65, -2.90, 2.45), 34.0), (360, (-4.60, -5.30, 3.05), (-1.50, -2.70, 1.50), 29.0),
     (450, (-7.02, -6.68, 3.00), (-1.34, -2.47, 0.90), 26.0)],                                                              # one monotone pull-back to the left side: C1 corner, C2/C3 behind, C4 out of frame
]


def shot_X02():
    day_sun(4.4, 15.0, 248.0, sky_strength=0.12, col=(255, 214, 172))     # low winter sun from the front-left of the cameras
    lm = varied_lawn("lawn_x02", (90.0, 90.4, -90.4, -90.0)); tame_bounce(lm)
    hs = lm.node_tree.nodes.new("ShaderNodeHueSaturation"); b_ = lm.node_tree.nodes["Principled BSDF"]
    src = b_.inputs["Base Color"].links[0].from_socket
    hs.inputs["Saturation"].default_value = 0.62; hs.inputs["Hue"].default_value = 0.47; hs.inputs["Value"].default_value = 0.92   # dormant winter lawn
    lm.node_tree.links.new(src, hs.inputs["Color"]); lm.node_tree.links.new(hs.outputs["Color"], b_.inputs["Base Color"])
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), lm, bevel=0)
    styled_pergola(0.52)
    pcm = powder_coat_macro()                                    # control r1 K3: macro RAL 9005 on the Trojak (no dust blotches on the top face at 45-50 mm)
    for k in range(1, 5):
        for c in bpy.data.objects[f"INST_TROJAK_C{k}"].children_recursive:
            if c.type == "MESH":
                for i in range(len(c.data.materials)):
                    c.data.materials[i] = pcm
    con = pbr("footing_x02", "concrete_floor_worn_001", scale=0.6, tint=srgb(204, 200, 192), val=2.2, sat=0.5, bump=0.8)
    for k, (x, y) in enumerate(((-1.70, -2.95), (1.70, -2.95), (1.70, 2.95), (-1.70, 2.95))):
        rbox(f"x02_foot{k}", (0.42, 0.42, 0.30), (x, y, -0.150), con, bevel=0.012)
    x02_stodola("x02_house", 17.0, -2.0, -63.0)          # facade toward the end view
    sprig_hedge("x02_hedge_b", (-14.0, 9.5), (2.0, 9.5), height=1.7, depth=0.8, density=120, seed=2021)
    sprig_hedge("x02_bg_back", (-30.0, 26.0), (30.0, 26.0), height=4.0, depth=1.5, density=60, seed=2022)
    sprig_hedge("x02_bg_right", (24.0, -22.0), (24.0, 24.0), height=3.2, depth=1.2, density=70, seed=2023)
    neighbourhood(fences=[((-12.0, -14.0), (-12.0, 9.0))], trees=[], houses=[])
    try:
        fir = import_ph_model("fir_sapling_medium", loc=(0, 0, -200))      # 3 young firs (7-9 m) per instance
        rr = np.random.default_rng(202)
        for k in range(16):
            a_ = 2 * math.pi * (k + rr.uniform(-0.3, 0.3)) / 16; r_ = rr.uniform(24.0, 32.0)
            px, py = r_ * math.cos(a_), r_ * math.sin(a_)
            if py < -6.0 and px < 6.0:
                continue                                               # behind the cameras
            if math.hypot(px - 29.0, py - 0.5) < 9.0:
                continue                                               # not right behind the house roof in the end view
            instance(fir, (px, py, -0.1), rot=(0, 0, rr.uniform(0, 6.28)), scale=rr.uniform(1.0, 1.45))
        tr = import_ph_model("island_tree_02", loc=(0, 0, -100))
        x02_bare_trees(tr, [(3.8, 7.0, 1.15, 2.6), (8.5, 2.0, 1.05, 0.4), (-7.5, 6.5, 1.15, 2.1), (9.5, -6.5, 0.95, 4.0), (-4.0, 15.0, 1.2, 1.2),
                            (17.0, 15.0, 1.1, 5.1), (-13.0, -2.0, 1.0, 3.3)])
    except Exception as e:
        print("WARN trees X02", e)
    T_ = (90.0, 90.4, -90.4, -90.0)
    for k, (x0, x1, y0, y1, dn) in enumerate(((-7.0, 5.0, -10.0, -3.4, 2400.0), (-7.0, 7.0, -3.4, 4.0, 1800.0), (-9.0, 11.0, 4.0, 9.4, 900.0))):
        bl = lawn_blades_v(x0, x1, y0, y1, dn, 2001 + k, T_, daisies=0.0)
        for m in bl.data.materials:                                    # dormant blades: duller, a touch of straw
            bb = m.node_tree.nodes["Principled BSDF"]; c = bb.inputs["Base Color"].default_value
            g = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
            bb.inputs["Base Color"].default_value = (g + 0.62 * (c[0] - g) + 0.012, g + 0.62 * (c[1] - g), g + 0.62 * (c[2] - g) - 0.004, 1.0)
    gf = area("x02_fill", (-6.0, -8.0, 3.5), (0.0, 0.0, 1.5), 110, 3.0, srgb(232, 238, 248)); gf.visible_glossy = False
    S.frame_start, S.frame_end = 1, X02_END
    a_ = max(1, A.start - 2); b_ = min(X02_END, A.end + 2)
    XLIN.update(x02_animate(a_, b_))
    sh = X02_SHOTS
    path = (hermite_path(sh[0], 75) + hermite_path(sh[1], 165)[75:] + hermite_path(sh[2], 270)[165:]
            + flight_path(sh[3], X02_END, floor=0.12, sigma=10.0, ease_out=40, mono=True)[270:])
    baked_camera(path, fstop=2.8, cuts=X02_CUTS)
    cam = S.camera
    for f, fs in ((1, 2.8), (75, 2.8), (76, 4.0), (165, 4.0), (166, 2.8), (270, 2.8), (271, 4.0), (360, 6.3), (450, 8.0)):
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.35


XSHOTS["X02"] = shot_X02; XEXPO["X02"] = 0.15; XBAKED.add("X02"); XCUTS["X02"] = X02_CUTS


# ======================================================================================================================
# X10 = RVN-0010 «Pergola na rodzinne kolacje» (Projects, voice): blue hour after sunset, long table under a RIVON
# pergola (exact STEP, no roof), three strings of warm bulbs lying on the rafters, candles in glass lanterns, warm-tone
# deck inside the post line, posts on light concrete footings in a gravel band, two-storey house in the back with a lit
# HS door on the table axis, tall hornbeam hedges. One continuous camera move (all monotone in y):
#   A   1-80   hook: slow pull-back over the near end of the laid table, bulbs switch on f4-12
#   B  80-215  rising pull-back under the rafters/garlands, out under the front end beam, pan left to Trojak 3D C1 (logo face)
#   C 215-340  descent outside the corner: post -> Stopa on its footing
#   D 340-525  pull-back and swing onto the table axis: the whole lit pergola, house door at the end; calm deck/lawn under the logo
X10_END = 525
X10_WP = [
    (1,   (0.00, -1.62, 1.14), (0.00, 1.30, 0.86), 32.0),       # hook: over the near end of the laid table, bulbs switch on
    (80,  (-0.18, -2.25, 1.42), (-0.20, 1.10, 1.70), 30.0),     #   tilt up to the garlands under the rafters
    (140, (-0.62, -3.15, 1.80), (-1.15, -1.40, 2.40), 34.0),    # out under the front end beam: Mocowanie belek 2 on the inner face of beam L
    (205, (-2.28, -4.09, 2.15), (-1.70, -2.98, 2.36), 42.0),    # full f200: less empty sky above the Trojak    # arc left in front of C1: Trojak 3D (logo face) against the lit rafters
    (250, (-2.44, -4.20, 1.72), (-1.70, -2.97, 1.86), 42.0),
    (310, (-2.54, -4.36, 0.85), (-1.70, -2.95, 0.36), 38.0),    # pre-final r1 P0-1/P0-5: no bounce, Stopa above the caption zone    # down the post: Stopa on its footing, lit deck/table behind
    (350, (-2.56, -4.90, 0.55), (-1.55, -2.55, 0.05), 36.0),
    (430, (-1.45, -6.00, 1.20), (-0.40, 0.00, 0.95), 31.0),     # diagonal pull-back onto the table axis
    (500, (-0.04, -7.15, 1.84), (0.00, 0.60, 1.60), 30.0),      # P1-3: deck edge >= 80 px above the descriptor      # hero: the whole lit pergola, house door at the end of the table
    (525, (0.00, -7.20, 1.85), (0.00, 0.60, 1.60), 30.0),
]
X10_BULB = dict(on=(4, 12), strength=17.0, watt=4.0)


def lathe(name, prof, loc, mat, seg=40, smooth=True):
    """Surface of revolution about local Z from a (r, z) profile list (open or closed)."""
    V, F = [], []
    n = len(prof)
    for (r, z) in prof:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            V.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(n - 1):
        for k in range(seg):
            a0 = i * seg + k; a1 = i * seg + (k + 1) % seg
            F.append((a0, a1, a1 + seg, a0 + seg))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); ob.location = loc; FL.link(ob, COL)
    return ob


def table_glass_mat():
    m = bpy.data.materials.get("x10_glass")
    if m:
        return m
    m = bpy.data.materials.new("x10_glass"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; N.clear()
    out = N.new("ShaderNodeOutputMaterial"); tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (0.98, 0.99, 0.985, 1)
    gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.02
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.12
    mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 0.03; mr.inputs[4].default_value = 0.45   # full f1: glasses read as dark goblets -> more clear pass
    nt.links.new(lw.outputs["Fresnel"], mr.inputs[0])
    mx = N.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def x10_night_world():
    """Blue hour: camera rays see a deep blue gradient (lighter, slightly teal toward the horizon, a faint warm afterglow
    low in the west/left); lighting = the daytime HDRI pushed down and tinted cool (skylight after sunset)."""
    w = bpy.data.worlds.new("world_x10"); S.world = w; w.use_nodes = True
    nt = w.node_tree; N = nt.nodes; Lk = nt.links.new
    out = N["World Output"]; bg = N["Background"]
    env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(str(PH / "hdri" / "brick_factory_01_1k.hdr"), check_existing=True)
    mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(40))
    Lk(tc.outputs["Generated"], mp.inputs[0]); Lk(mp.outputs[0], env.inputs[0])
    tint = N.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs[0].default_value = 1.0
    Lk(env.outputs[0], tint.inputs[6]); tint.inputs[7].default_value = (0.30, 0.42, 0.85, 1)
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.5
    Lk(tint.outputs[2], hs.inputs["Color"]); Lk(hs.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.05
    sp = N.new("ShaderNodeSeparateXYZ"); Lk(tc.outputs["Generated"], sp.inputs[0])
    nrm = N.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"; Lk(tc.outputs["Generated"], nrm.inputs[0])
    sp2 = N.new("ShaderNodeSeparateXYZ"); Lk(nrm.outputs[0], sp2.inputs[0])
    rp = N.new("ShaderNodeValToRGB"); Lk(sp2.outputs[2], rp.inputs[0])
    el = rp.color_ramp.elements
    el[0].position = 0.0; el[0].color = (0.060, 0.085, 0.150, 1)
    el[1].position = 0.55; el[1].color = (0.006, 0.011, 0.034, 1)
    e2 = el.new(0.12); e2.color = (0.030, 0.050, 0.110, 1)
    # warm afterglow: low on the horizon toward -X (left of all cameras)
    dx = N.new("ShaderNodeMath"); dx.operation = "MULTIPLY"; Lk(sp2.outputs[0], dx.inputs[0]); dx.inputs[1].default_value = -1.0
    g1 = N.new("ShaderNodeMapRange"); Lk(dx.outputs[0], g1.inputs[0]); g1.inputs[1].default_value = 0.2; g1.inputs[2].default_value = 1.0
    g2 = N.new("ShaderNodeMapRange"); Lk(sp2.outputs[2], g2.inputs[0]); g2.inputs[1].default_value = 0.16; g2.inputs[2].default_value = 0.0
    gm = N.new("ShaderNodeMath"); gm.operation = "MULTIPLY"; Lk(g1.outputs[0], gm.inputs[0]); Lk(g2.outputs[0], gm.inputs[1])
    gw = N.new("ShaderNodeMath"); gw.operation = "MULTIPLY"; Lk(gm.outputs[0], gw.inputs[0]); gw.inputs[1].default_value = 0.55
    mxs = N.new("ShaderNodeMix"); mxs.data_type = "RGBA"; Lk(gw.outputs[0], mxs.inputs[0]); Lk(rp.outputs[0], mxs.inputs[6])
    mxs.inputs[7].default_value = (0.20, 0.11, 0.06, 1)
    bg2 = N.new("ShaderNodeBackground"); Lk(mxs.outputs[2], bg2.inputs[0]); bg2.inputs[1].default_value = 1.0
    lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMixShader")
    Lk(lp.outputs["Is Camera Ray"], mx.inputs[0]); Lk(bg.outputs[0], mx.inputs[1]); Lk(bg2.outputs[0], mx.inputs[2])
    Lk(mx.outputs[0], out.inputs[0])
    return w


def x10_key(obj_or_data, path, pairs):
    for f, v in pairs:
        setattr(obj_or_data, path, v) if not isinstance(path, tuple) else None
        obj_or_data.keyframe_insert(path, frame=f)


def x10_garlands():
    """3 strings along Y lying on the rafter tops (catenary sag between rafters), one bulb per span on a short drop
    cord; ends wrapped around the outer rafters; the feed cable drops down the inside of RAFTER_10 to the deck.
    Nothing touches a steel part. Bulbs: emission (camera/glossy only) + one point light each, both keyed on f4-12."""
    ry = [-2.400 + 0.480 * i for i in range(11)]; top = 2.597
    cord = plain("x10_cord", srgb(26, 24, 22), rough=0.55)
    sock = plain("x10_socket", srgb(40, 34, 30), rough=0.45)
    a0, a1 = X10_BULB["on"]
    bulb = emission("x10_bulb", srgb(255, 178, 102), X10_BULB["strength"])
    em = bulb.node_tree.nodes["Emission"]
    for f, v in ((1, 0.0), (a0, 0.0), (a0 + 3, X10_BULB["strength"] * 0.55), (a1, X10_BULB["strength"])):
        em.inputs["Strength"].default_value = v; em.inputs["Strength"].keyframe_insert("default_value", frame=f)
    shell = table_glass_mat()
    def wire(nm, pts, r=0.0028):
        cu = bpy.data.curves.new(nm, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 2
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for p_, q in zip(sp.points, pts):
            p_.co = (q[0], q[1], q[2], 1.0)
        cu.materials.append(cord); ob = bpy.data.objects.new(nm, cu); FL.link(ob, COL); return ob
    k = 0; rng = np.random.default_rng(1010)
    for si, x in enumerate((-1.15, -0.58, 0.58, 1.15)):     # full f500: a string at x = 0 stacked its bulbs on the camera axis
        pts = []
        # wrap around RAFTER_0 (45 x 95 section, y -2.4225..-2.3775, z 2.502..2.597)
        y0 = ry[0]
        for q in ((x - 0.004, y0 + 0.026, top + 0.003), (x - 0.003, y0 - 0.026, top + 0.003), (x - 0.002, y0 - 0.026, 2.499), (x + 0.0, y0 + 0.026, 2.499),
                  (x + 0.002, y0 + 0.026, top + 0.003)):
            pts.append(q)
        for i in range(10):
            ya, yb = ry[i] + 0.023, ry[i + 1] - 0.023
            sag = 0.085 + 0.012 * rng.uniform(-1, 1)
            for t in np.linspace(0, 1, 9):
                pts.append((x + 0.004 * math.sin(i + si), ya + (yb - ya) * t, top + 0.003 - sag * 4 * t * (1 - t)))
            pts.append((x, ry[i + 1] + 0.023 if i < 9 else ry[i + 1], top + 0.003))
            yb_mid = ya + (yb - ya) * 0.5; zl = top + 0.003 - sag
            drop = 0.07 + 0.02 * rng.uniform(0, 1)
            wire(f"x10_drop_{k}", [(x, yb_mid, zl), (x, yb_mid, zl - drop)], r=0.0022)
            FL.cyl(f"x10_sock_{k}", 0.012, 0.034, (x, yb_mid, zl - drop - 0.017), sock, COL, seg=16)
            bz = zl - drop - 0.034 - 0.027
            b = FL.sphere(f"x10_bulb_{k}", 0.026, (x, yb_mid, bz), bulb, COL, seg=20, scale=(1, 1, 1.12))
            b.visible_diffuse = False; b.visible_shadow = False; b.visible_volume_scatter = False
            g = FL.sphere(f"x10_bshell_{k}", 0.029, (x, yb_mid, bz), shell, COL, seg=20, scale=(1, 1, 1.12)); g.visible_shadow = False
            L = bpy.data.lights.new(f"x10_bl_{k}", "POINT"); L.color = srgb(255, 182, 110); L.shadow_soft_size = 0.024
            for f, v in ((1, 0.0), (a0, 0.0), (a0 + 3, X10_BULB["watt"] * 0.55), (a1, X10_BULB["watt"])):
                L.energy = v; L.keyframe_insert("energy", frame=f)
            lo = bpy.data.objects.new(f"x10_bl_{k}", L); lo.location = (x, yb_mid, bz - 0.002); FL.link(lo, COL)
            k += 1
        y1 = ry[10]
        for q in ((x + 0.002, y1 + 0.026, top + 0.003), (x + 0.003, y1 + 0.026, 2.499), (x + 0.004, y1 - 0.026, 2.499), (x + 0.005, y1 - 0.026, top + 0.003)):
            pts.append(q)
        wire(f"x10_string_{si}", pts)
    # feed: from the right string's end along the top of RAFTER_10 is avoided (Mocowanie at the rafter end) - the cable
    # drops from the wrap at x = +0.95 down the deck side of RAFTER_10 to the deck and runs off under the far end
    return k


def x10_table(cx=0.0, cy=0.25, L=2.60, W=0.96, h=0.76):
    """Long oak table for eight (staves along the length, fibres along Y), two benches, laid: linen runner, 8 plates,
    napkins, 8 wine glasses, 2 water carafes, 3 low glass lanterns with burning candles. No food."""
    pal = dict(early=srgb(150, 112, 76), late=srgb(118, 84, 54), knot=srgb(96, 66, 44), end_early=srgb(150, 112, 76), end_late=srgb(118, 84, 54), heart=srgb(255, 255, 255))
    oak = wood("x10_oak", pal, seed=0.31, rough_side=0.6, heart_r=0.0, checks=False, end_dust=False)
    ns = 5; sw = W / ns
    for i in range(ns):
        beam(f"x10_top_{i}", L, (cx - W / 2 + sw * (i + 0.5), cy, h - 0.0225), oak, rot=(math.radians(90), 0, 0), w=sw - 0.004, h=0.045, r=0.003)
    for sy in (-1, 1):
        beam(f"x10_apron_{sy}", W - 0.12, (cx, cy + sy * (L / 2 - 0.26), h - 0.09), oak, rot=(0, math.radians(90), 0), w=0.05, h=0.09, r=0.003)
        for sx in (-1, 1):
            beam(f"x10_leg_{sx}{sy}", h - 0.045, (cx + sx * (W / 2 - 0.09), cy + sy * (L / 2 - 0.26), (h - 0.045) / 2 + 0.045), oak, rot=(0, 0, 0), w=0.085, r=0.003)
    for sx in (-1, 1):
        beam(f"x10_rail_{sx}", L - 0.7, (cx + sx * (W / 2 - 0.09), cy, h - 0.09), oak, rot=(math.radians(90), 0, 0), w=0.05, h=0.09, r=0.003)
        bx = cx + sx * (W / 2 + 0.34)
        for i in range(2):
            beam(f"x10_bench_{sx}_{i}", L - 0.12, (bx - 0.085 + 0.17 * i, cy, 0.445), oak, rot=(math.radians(90), 0, 0), w=0.165, h=0.04, r=0.003)
        for sy in (-1, 1):
            beam(f"x10_bleg_{sx}{sy}", 0.38, (bx, cy + sy * (L / 2 - 0.36), 0.235), oak, rot=(0, 0, 0), w=0.30, h=0.06, r=0.003)
            beam(f"x10_bcap_{sx}{sy}", 0.34, (bx, cy + sy * (L / 2 - 0.36), 0.410), oak, rot=(0, math.radians(90), 0), w=0.06, h=0.03, r=0.002)
    linen = plain("x10_linen", srgb(206, 198, 182), rough=0.92, noise_bump=0.25, noise_scale=900, col_var=0.06)
    rbox("x10_runner", (0.40, L - 0.10, 0.003), (cx, cy, h + 0.0015), linen, bevel=0.001)
    cer = plain("x10_ceramic", srgb(238, 236, 230), rough=0.22, spec=0.5, coat=0.4)
    nap = plain("x10_napkin", srgb(176, 168, 150), rough=0.95, noise_bump=0.3, noise_scale=800)
    gl = table_glass_mat()
    plate = [(0.0, 0.0), (0.085, 0.0), (0.095, 0.004), (0.112, 0.013), (0.132, 0.021), (0.135, 0.024), (0.131, 0.025), (0.110, 0.017), (0.094, 0.008), (0.080, 0.0065), (0.0, 0.0065)]
    wine = [(0.0, 0.0), (0.036, 0.0), (0.037, 0.002), (0.006, 0.007), (0.0045, 0.095), (0.012, 0.104), (0.034, 0.128), (0.042, 0.160), (0.039, 0.205),
            (0.0375, 0.205), (0.0405, 0.160), (0.0325, 0.128), (0.011, 0.106), (0.0, 0.104)]
    car = [(0.0, 0.0), (0.050, 0.0), (0.056, 0.006), (0.058, 0.090), (0.050, 0.150), (0.030, 0.205), (0.028, 0.250), (0.031, 0.258), (0.0285, 0.259), (0.0255, 0.251),
           (0.0275, 0.205), (0.0475, 0.150), (0.055, 0.090), (0.053, 0.008), (0.0, 0.006)]
    water = plain("x10_water", srgb(200, 214, 220), rough=0.05, spec=0.6)
    water.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1.0
    water.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33
    rnd = np.random.default_rng(1011)
    for side in (-1, 1):
        for j, oy in enumerate((-0.975, -0.325, 0.325, 0.975)):
            px = cx + side * 0.295; py = cy + oy + rnd.uniform(-0.015, 0.015)
            lathe(f"x10_plate_{side}_{j}", plate, (px, py, h + 0.001), cer, seg=48)
            lathe(f"x10_plate2_{side}_{j}", [(r * 0.72, z) for r, z in plate], (px, py, h + 0.0075), cer, seg=40)
            rbox(f"x10_nap_{side}_{j}", (0.13, 0.05, 0.010), (px, py, h + 0.022), nap, bevel=0.004, rot=(0, 0, math.radians(rnd.uniform(-14, 14))))
            lathe(f"x10_wine_{side}_{j}", wine, (px - side * 0.12, py + 0.17 * side, h), gl, seg=36)
    for k_, oy in enumerate((-0.62, 0.66)):
        lathe(f"x10_carafe_{k_}", car, (cx + 0.06 * (1 if k_ else -1), cy + oy, h + 0.003), gl, seg=40)
        lathe(f"x10_cwater_{k_}", [(0.0, 0.008), (0.052, 0.008), (0.054, 0.09), (0.047, 0.13), (0.0, 0.13)], (cx + 0.06 * (1 if k_ else -1), cy + oy, h + 0.003), water, seg=36)
    for k_, oy in enumerate((-0.95, 0.0, 0.95)):
        x10_lantern(f"x10_lan_{k_}", (cx - 0.03 + 0.06 * (k_ % 2), cy + oy, h + 0.003))


def x10_lantern(nm, p, scale=1.0, light=1.2):
    """Low glass lantern: oiled wood base and cap ring, glass cylinder, white candle, flame (emission) + point light."""
    x, y, z = p; s = scale
    wd = plain(nm + "_wood", srgb(120, 88, 58), rough=0.6)
    wax = plain(nm + "_wax", srgb(240, 234, 220), rough=0.5)
    wax.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.5
    FL.cyl(nm + "_base", 0.068 * s, 0.018 * s, (x, y, z + 0.009 * s), wd, COL, seg=40, bevel=0.003)
    lathe(nm + "_glass", [(0.060 * s, 0.018 * s), (0.060 * s, 0.170 * s), (0.057 * s, 0.170 * s), (0.057 * s, 0.020 * s)], (x, y, z), table_glass_mat(), seg=40)
    lathe(nm + "_ring", [(0.064 * s, 0.168 * s), (0.064 * s, 0.180 * s), (0.055 * s, 0.180 * s), (0.055 * s, 0.168 * s), (0.064 * s, 0.168 * s)], (x, y, z), wd, seg=40)
    FL.cyl(nm + "_candle", 0.026 * s, 0.075 * s, (x, y, z + 0.018 * s + 0.0375 * s), wax, COL, seg=28)
    fl = FL.sphere(nm + "_flame", 0.0055 * s, (x, y, z + 0.018 * s + 0.075 * s + 0.013 * s), emission(nm + "_flm", srgb(255, 170, 80), 16.0), COL, seg=12, scale=(1, 1, 2.3))
    fl.visible_diffuse = False; fl.visible_shadow = False
    L = bpy.data.lights.new(nm + "_pt", "POINT"); L.energy = light; L.color = srgb(255, 168, 86); L.shadow_soft_size = 0.008
    lo = bpy.data.objects.new(nm + "_pt", L); lo.location = (x, y, z + 0.018 * s + 0.075 * s + 0.016 * s); FL.link(lo, COL)


def x10_deck():
    """Warm-tone deck inside the post line (boards along Y on a perimeter rim), on the ground; gravel band around it;
    light concrete footings under the four Stopa (outside the deck)."""
    pal = dict(early=srgb(168, 124, 86), late=srgb(136, 98, 66), knot=srgb(104, 72, 48), end_early=srgb(160, 118, 82), end_late=srgb(130, 94, 62), heart=srgb(255, 255, 255))
    dk = wood("x10_deckw", pal, seed=0.47, rough_side=0.72, heart_r=0.0, checks=False, end_dust=False)
    X0, X1, Y0, Y1 = -1.55, 1.55, -2.78, 2.78
    rim = 0.045
    nb = 21; bw = (X1 - X0 - 2 * rim) / nb
    for i in range(nb):
        beam(f"x10_board_{i}", (Y1 - Y0) - 2 * rim - 0.004, (X0 + rim + bw * (i + 0.5), 0.0, 0.031), dk, rot=(math.radians(90), 0, 0), w=bw - 0.006, h=0.028, r=0.002)
    for sx in (-1, 1):
        beam(f"x10_rimx_{sx}", Y1 - Y0, (sx * (X1 - rim / 2), 0.0, -0.008), dk, rot=(math.radians(90), 0, 0), w=rim, h=0.106, r=0.002)
    for sy in (-1, 1):
        beam(f"x10_rimy_{sy}", X1 - X0 - 2 * rim, (0.0, sy * (Y1 - rim / 2), -0.008), dk, rot=(0, math.radians(90), 0), w=rim, h=0.106, r=0.002)
    gr = pbr("x10_gravel", "gravel_floor_02", scale=0.8, tint=srgb(200, 196, 188), val=1.0, sat=0.4, bump=1.6)     # P1-5: visible stones, darker than the footings
    rbox("x10_gravel", (4.6, 7.4, 0.05), (0.0, 0.0, -0.075), gr, bevel=0.01)     # top -0.05: footings show 5 cm of concrete side (full f310: read as a dark plate)
    edge = pbr("x10_edge", "concrete_floor_worn_001", scale=0.7, tint=srgb(200, 196, 188), val=1.4, sat=0.4, bump=0.5)
    for sx in (-1, 1):
        rbox(f"x10_edgex_{sx}", (0.06, 7.46, 0.08), (sx * 2.33, 0.0, -0.045), edge, bevel=0.006)
    for sy in (-1, 1):
        rbox(f"x10_edgey_{sy}", (4.60, 0.06, 0.08), (0.0, sy * 3.73, -0.045), edge, bevel=0.006)
    con = pbr("x10_footing", "concrete_floor_worn_001", scale=0.6, tint=srgb(214, 210, 202), val=3.2, sat=0.45, bump=0.8)
    for k, (x, y) in enumerate(((-1.70, -2.95), (1.70, -2.95), (1.70, 2.95), (-1.70, 2.95))):
        rbox(f"x10_foot{k}", (0.40, 0.40, 0.30), (x, y, -0.150), con, bevel=0.012)


def shot_X10():
    x10_night_world()
    lm = varied_lawn("lawn_x10", (90.0, 90.4, -90.4, -90.0)); tame_bounce(lm)
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), lm, bevel=0)
    styled_pergola(0.44)
    x10_deck()
    x10_table()
    nb = x10_garlands()
    print("X10 bulbs", nb)
    polish_house("x10_house", 0.0, 21.0, 0.0, W=11.0, D=9.0, H=5.2, pitch=15.0,     # P0-2: ridge below the sight line over the front beam
                 openings=[(-3.4, 3.30, 1.3, 1.40), (3.4, 3.30, 1.3, 1.40), (-3.6, 0.85, 1.4, 1.45)],
                 door=(0.0, 0.02, 3.0, 2.30), furnish=True, tint=(196, 192, 186), lit=2.2)
    sc_m = plain("x10_sconce", srgb(226, 222, 214), rough=0.5); sc_g = emission("x10_sconce_g", srgb(255, 186, 116), 14.0)
    for sx in (-1, 1):                                       # two warm wall lights beside the HS door: light pools on the render
        xx, yy = sx * 2.05, 21.0 - 4.5 - 0.06
        rbox(f"x10_sconce_{sx}", (0.12, 0.10, 0.22), (xx, yy, 2.45), sc_m, bevel=0.01)
        g_ = rbox(f"x10_sconce_g{sx}", (0.09, 0.02, 0.16), (xx, yy - 0.05, 2.45), sc_g, bevel=0.004); g_.visible_diffuse = False
        for zz, dz in ((2.33, -1), (2.57, 1)):
            Ls = bpy.data.lights.new(f"x10_scl_{sx}{dz}", "SPOT"); Ls.energy = 22; Ls.color = srgb(255, 186, 116); Ls.spot_size = math.radians(110); Ls.spot_blend = 0.8; Ls.shadow_soft_size = 0.03
            lo_ = bpy.data.objects.new(f"x10_scl_{sx}{dz}", Ls); lo_.location = (xx, yy - 0.08, zz); FL.link(lo_, COL)
            lo_.rotation_euler = (math.pi if dz > 0 else 0.0, 0, 0)
    x10_lantern("x10_glan_c1", (-0.98, -3.32, -0.05), scale=1.6, light=5.0)    # gravel lantern at the front-left corner (warm on Stopa C1)
    x10_lantern("x10_glan_c3", (2.05, 3.35, -0.05), scale=1.6, light=2.2)
    sprig_hedge("x10_hedge_l", (-5.4, -12.0), (-5.4, 9.5), height=2.6, depth=1.0, density=110, seed=1001)
    sprig_hedge("x10_hedge_r", (5.6, -12.0), (5.6, 9.5), height=2.6, depth=1.0, density=110, seed=1002)
    sprig_hedge("x10_bg_back", (-30.0, 28.0), (30.0, 28.0), height=4.2, depth=1.5, density=55, seed=1003)
    sprig_hedge("x10_hedge_bl", (-5.4, 10.0), (-1.7, 10.0), height=1.5, depth=0.8, density=120, seed=1006)     # garden room: low hedge with a gap on the axis
    sprig_hedge("x10_hedge_br", (1.7, 10.0), (5.6, 10.0), height=1.5, depth=0.8, density=120, seed=1007)
    sprig_hedge("x10_bg_l", (-16.0, -14.0), (-16.0, 24.0), height=3.8, depth=1.4, density=55, seed=1004)
    sprig_hedge("x10_bg_r", (16.0, -14.0), (16.0, 24.0), height=3.8, depth=1.4, density=55, seed=1005)
    try:
        for k, (x, y, r) in enumerate(((-3.05, -1.55, 0.46), (2.85, -2.6, 0.42), (-2.9, 2.2, 0.50), (3.0, 3.2, 0.44), (-4.4, 6.8, 0.62), (4.5, 7.5, 0.6))):
            sprig_ball(f"x10_shrub_{k}", (x, y, 0.06), r, density=170, flowers=None, seed=1020 + k)     # PH shrub_02 left a stray child at the table (ray-cast f1)
        tr = import_ph_model("island_tree_02", loc=(0, 0, -150))
        for k, (x, y, sc) in enumerate(((-8.8, 4.0, 1.30), (-9.6, 15.5, 1.20), (9.4, 16.5, 1.25), (8.8, 2.5, 1.10), (-4.5, 31.0, 1.9), (3.5, 33.0, 2.0), (9.0, 30.5, 1.7))):
            instance(tr, (x, y, -0.07), rot=(0, 0, 0.9 + 1.7 * k), scale=sc)          # P0-2: crowns behind the house, not a ring
    except Exception as e:
        print("WARN plants X10", e)
    T_ = (90.0, 90.4, -90.4, -90.0)
    lawn_blades_v(-5.0, 5.2, -10.0, -3.75, 1400.0, 1011, T_)
    lawn_blades_v(-5.0, -2.36, -3.75, 9.0, 1000.0, 1012, T_)
    lawn_blades_v(2.36, 5.2, -3.75, 9.0, 1000.0, 1013, T_)
    lawn_blades_v(-2.36, 2.36, 3.76, 9.0, 1000.0, 1014, T_)
    gf = area("x10_fill", (-1.5, -8.0, 4.0), (0.0, 0.0, 1.2), 14, 4.0, srgb(150, 170, 230)); gf.visible_glossy = False
    area("x10_troj_key", (-1.00, -4.38, 2.82), (-1.72, -3.00, 2.45), 14, 0.8, srgb(255, 196, 140))      # P1-1: hidden warm key, mirror rule: face + logo read on Trojak C1
    pf = area("x10_post_fill", (-2.9, -3.1, 1.3), (-1.75, -2.95, 1.6), 4, 0.6, srgb(255, 200, 150)); pf.visible_glossy = False   # -X face of post C1 vs the sleeve
    S.frame_start, S.frame_end = 1, X10_END
    baked_camera(flight_path(X10_WP, X10_END, floor=0.12, sigma=10.0, ease_out=24, mono=True), fstop=2.8)
    cam = S.camera
    for f, fs in ((1, 2.8), (80, 3.2), (205, 4.0), (330, 4.0), (440, 5.0), (525, 5.6)):
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.35


XSHOTS["X10"] = shot_X10; XEXPO["X10"] = 0.2; XBAKED.add("X10")
XCYC = globals().get("XCYC", {}); XCYC["X10"] = dict(transparent_max_bounces=16, transmission_bounces=8, max_bounces=12, sample_clamp_indirect=4.0)   # P0-3: glass read black at 4 transparent bounces


# ======================================================================================================================
# X04 / X04B = RVN-0004 «Pusty taras, a potem pergola» (Projects, voice): the same camera flight over a slab terrace in
# front of a Polish house - X04B "before" (bare slabs, midday sun, nothing else) and X04 "after" (styled pergola on exact
# STEP parts, table for four, chairs, potted greenery). The edit wipes before -> after (f100-130) on the moving camera.
# New set for the series: terrace attached to the house (free-standing pergola, facade 0.85 m behind the back beams,
# nothing fixed to the wall), patio_tiles slabs, warm sand render, midday sun with rafter-stripe shade, table + chairs.
X04_END = 480
X04_TERR = (-2.55, 2.55, -3.70, 4.00)
X04_WP = [
    (1,   (3.40, -7.10, 1.55), (0.10, 0.40, 1.00), 26.0),     # hook: already trucking left along the terrace front (pre-final r1 P1-2: longer, faster truck)
    (130, (0.50, -6.20, 1.85), (-0.30, 0.20, 1.05), 26.0),    #   (wipe before -> after in the edit f100-130)
    (180, (-0.20, -5.35, 2.05), (-1.20, -2.40, 2.00), 32.0),  #   rise toward the corner
    (250, (-0.95, -4.58, 2.20), (-1.70, -2.92, 2.42), 40.0),  # arc round the corner C1 (Trojak 3D, logo face -Y): y peaks while x keeps moving left
    (285, (-1.35, -4.60, 2.14), (-1.70, -2.92, 2.40), 40.0),
    (315, (-1.70, -4.82, 2.06), (-1.60, -2.70, 2.20), 36.0),
    (415, (-2.27, -8.40, 1.70), (0.44, 0.24, 1.01), 20.2),    # eye-level 3/4 from the front-left: whole pergola, striped shade on the table, HS door
    (480, (-2.30, -8.60, 1.70), (0.45, 0.25, 1.00), 20.0),    #   pre-final r1 P0-1: kerb >= 80 px above the wordmark (f420-480)
]


def smooth_path(path, sigma=6.0):
    """Gaussian low-pass of a per-frame (loc, target, lens) path (RVN-0004): removes the one-frame direction kinks the
    per-channel monotone limiter leaves at waypoints where y/z peak; ends are extended linearly (motion continues)."""
    A_ = np.array([list(l) + list(t) + [ln] for l, t, ln in path], float); n = len(A_); r = int(4 * sigma)
    pre = A_[0] - (A_[1] - A_[0]) * np.arange(r, 0, -1)[:, None]; post = A_[-1] + (A_[-1] - A_[-2]) * np.arange(1, r + 1)[:, None]
    E = np.vstack([pre, A_, post]); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    Sm = np.array([np.convolve(E[:, c], k, mode="same") for c in range(7)]).T[r:r + n]
    return [(Vector(q[0:3]), Vector(q[3:6]), float(q[6])) for q in Sm]


def x04_chair(nm, x, y, rot, mat):
    """Simple solid-wood dining chair (slatted seat and back), props only."""
    c, s = math.cos(rot), math.sin(rot)
    def P(dx, dy):
        return (x + c * dx - s * dy, y + s * dx + c * dy)
    for i, dx in enumerate((-0.15, 0.0, 0.15)):
        px, py = P(dx, 0.0)
        rbox(f"{nm}_seat{i}", (0.13, 0.44, 0.028), (px, py, 0.455), mat, bevel=0.004, rot=(0, 0, rot))
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = P(sx * 0.19, sy * 0.19)
            hh = 0.44 if sy < 0 else 0.86
            rbox(f"{nm}_leg{sx}{sy}", (0.04, 0.04, hh), (px, py, hh / 2), mat, bevel=0.003, rot=(0, 0, rot))
        px, py = P(sx * 0.0, sx * 0.19)
        rbox(f"{nm}_rail{sx}", (0.36, 0.03, 0.05), (px, py, 0.415), mat, bevel=0.003, rot=(0, 0, rot))
    for k, z in enumerate((0.60, 0.70, 0.80)):
        px, py = P(0.0, 0.205)
        rbox(f"{nm}_back{k}", (0.40, 0.022, 0.07), (px, py, z), mat, bevel=0.004, rot=(0, 0, rot))


def x04_furniture():
    names0 = set(o.name for o in bpy.data.objects)
    pal = dict(early=srgb(164, 124, 86), late=srgb(132, 94, 62), knot=srgb(104, 72, 48), end_early=srgb(164, 124, 86), end_late=srgb(132, 94, 62), heart=srgb(255, 255, 255))
    oak = wood("x04_oak", pal, seed=0.58, rough_side=0.6, heart_r=0.0, checks=False, end_dust=False)
    cx, cy, L, W, h = 0.0, -0.35, 1.70, 0.92, 0.76
    ns = 4; sw = W / ns
    for i in range(ns):
        beam(f"x04f_top_{i}", L, (cx - W / 2 + sw * (i + 0.5), cy, h - 0.0225), oak, rot=(math.radians(90), 0, 0), w=sw - 0.004, h=0.045, r=0.003)
    for sy in (-1, 1):
        beam(f"x04f_apron_{sy}", W - 0.12, (cx, cy + sy * (L / 2 - 0.12), h - 0.09), oak, rot=(0, math.radians(90), 0), w=0.05, h=0.09, r=0.003)
        for sx in (-1, 1):
            beam(f"x04f_leg_{sx}{sy}", h - 0.045, (cx + sx * (W / 2 - 0.07), cy + sy * (L / 2 - 0.12), (h - 0.045) / 2), oak, rot=(0, 0, 0), w=0.07, r=0.003)
    for sx in (-1, 1):
        beam(f"x04f_rail_{sx}", L - 0.3, (cx + sx * (W / 2 - 0.07), cy, h - 0.09), oak, rot=(math.radians(90), 0, 0), w=0.04, h=0.09, r=0.003)
    k = 0
    for sx in (-1, 1):
        for oy in (-0.42, 0.42):
            x04_chair(f"x04f_ch{k}", cx + sx * 0.66, cy + oy + 0.02 * sx, (math.pi / 2 if sx < 0 else -math.pi / 2) + math.radians(4 * sx * (1 if oy > 0 else -1)), oak)
            k += 1
    cer = plain("x04f_ceramic", srgb(236, 233, 226), rough=0.25, spec=0.5, coat=0.4)
    cup = [(0.0, 0.0), (0.030, 0.0), (0.034, 0.004), (0.040, 0.060), (0.042, 0.080), (0.039, 0.080), (0.037, 0.064), (0.031, 0.009), (0.0, 0.009)]
    sau = [(0.0, 0.0), (0.050, 0.0), (0.066, 0.007), (0.070, 0.011), (0.066, 0.012), (0.050, 0.006), (0.0, 0.006)]
    jug = [(0.0, 0.0), (0.055, 0.0), (0.062, 0.010), (0.066, 0.090), (0.056, 0.160), (0.046, 0.190), (0.050, 0.205), (0.046, 0.207), (0.042, 0.192), (0.052, 0.160), (0.062, 0.090), (0.058, 0.012), (0.0, 0.012)]
    for j, (px, py) in enumerate(((-0.24, -0.62), (0.22, -0.10))):
        lathe(f"x04f_saucer{j}", sau, (cx + px, cy + py, h + 0.001), cer, seg=40)
        lathe(f"x04f_cup{j}", cup, (cx + px, cy + py, h + 0.008), cer, seg=36)
        rbox(f"x04f_handle{j}", (0.010, 0.026, 0.040), (cx + px + 0.046, cy + py, h + 0.05), cer, bevel=0.004)
    lathe("x04f_jug", jug, (cx - 0.12, cy + 0.38, h + 0.001), plain("x04f_jugm", srgb(200, 160, 118), rough=0.45, coat=0.2), seg=40)
    linen = plain("x04f_linen", srgb(214, 206, 190), rough=0.92, noise_bump=0.25, noise_scale=900, col_var=0.06)
    rbox("x04f_runner", (0.36, L - 0.12, 0.003), (cx, cy, h + 0.0015), linen, bevel=0.001)
    clay = plain("x04f_pot", srgb(176, 120, 86), rough=0.75, noise_bump=0.4, noise_scale=80, col_var=0.12)
    soil = plain("x04f_soil", srgb(52, 40, 30), rough=0.95, noise_bump=0.6, noise_scale=300)
    pot = [(0.0, 0.0), (0.20, 0.0), (0.24, 0.05), (0.29, 0.52), (0.31, 0.56), (0.28, 0.56), (0.26, 0.53), (0.21, 0.06), (0.0, 0.06)]
    for j, (px, py, sc) in enumerate(((2.25, -1.30, 1.0), (-2.22, 1.55, 0.9), (1.75, 3.55, 0.8))):
        po = lathe(f"x04f_pot{j}", [(r * sc, z * sc) for r, z in pot], (px, py, 0.0), clay, seg=40)
        lathe(f"x04f_soil{j}", [(0.0, 0.50 * sc), (0.27 * sc, 0.50 * sc)], (px, py, 0.0), soil, seg=32)
        sprig_ball(f"x04f_green{j}", (px, py, 0.50 * sc + 0.30 * sc), 0.42 * sc, density=170, flowers=None, seed=4040 + j)
    return [o.name for o in bpy.data.objects if o.name not in names0]


def x04_house_details(cx, yf, W, D, H, pitch, clad=True):
    """RVN-0004 final QA D3/D4: overlapping roof tile courses on the front slope, thermo-timber cladding round the terrace door."""
    t = math.tan(math.radians(pitch)); ov = 0.55; Rh = (D / 2) * t; sl = math.hypot(D / 2 + ov, (D / 2 + ov) * t); a = math.radians(pitch)
    m = plain("x04_tiles", srgb(58, 57, 58), rough=0.62, noise_bump=0.25, noise_scale=60); T = NT(m); b = T.b
    geo = T.n("ShaderNodeNewGeometry"); sp = T.n("ShaderNodeSeparateXYZ"); T.l(geo.outputs["Position"], sp.inputs[0]); oi = T.n("ShaderNodeObjectInfo")
    u = T.math("ADD", T.math("DIVIDE", sp.outputs[0], 0.30), T.math("MULTIPLY", oi.outputs["Random"], 0.0)); fr = T.math("FRACT", T.math("ADD", u, 100.0))
    wn = T.n("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "2D"; T.l(T.comb(T.math("FLOOR", T.math("ADD", u, 100.0)), T.math("MULTIPLY", oi.outputs["Random"], 97.0), 0.0), wn.inputs["Vector"])
    moss = T.noise(geo.outputs["Position"], 0.9, 4.0, 0.6)
    c = T.mix(T.maprange(wn.outputs["Value"], 0.0, 1.0, 0.0, 1.0), srgb(50, 49, 50), srgb(74, 72, 71)); c = T.mix(T.maprange(moss.outputs["Fac"], 0.55, 0.75, 0.0, 0.35), c, srgb(92, 88, 78))
    T.l(c, b.inputs["Base Color"])
    wv = T.math("ABSOLUTE", T.math("SUBTRACT", fr, 0.5)); bp = T.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.9; bp.inputs["Distance"].default_value = 0.022
    T.l(T.math("POWER", T.math("MULTIPLY", wv, 2.0), 3.0), bp.inputs["Height"]); T.l(bp.outputs[0], b.inputs["Normal"])
    n = int(sl / 0.335); step = sl / n; ca, sa = math.cos(a), math.sin(a); ye, ze = yf - ov, H - ov * t + 0.20       # eave line, on top of the 0.18 m roof slab
    for i in range(n):
        s_ = (i + 0.5) * step; lift = 0.022
        rbox(f"x04_course{i}", (W + 2 * ov + 0.02, step + 0.05, 0.022), (cx, ye + s_ * ca - lift * sa, ze + s_ * sa + lift * ca), m, bevel=0.004, rot=(a - 0.045, 0, 0))
    if not clad:
        return
    cl = wood("x04_clad", dict(early=srgb(124, 92, 68), late=srgb(92, 66, 48), knot=srgb(64, 46, 34), end_early=srgb(120, 90, 66), end_late=srgb(90, 64, 46), heart=srgb(255, 255, 255)), seed=0.37, rough_side=0.6, heart_r=0.0, checks=False, end_dust=False)
    for sx in (-1, 1):
        for i in range(8):
            beam(f"x04_clad{sx}_{i}", 2.33, (cx + sx * (1.40 + 0.065 + 0.125 * i), yf - 0.012, 0.45 + 1.165), cl, rot=(0, 0, 0), w=0.117, h=0.024, r=0.002)
    for i in range(22):
        beam(f"x04_cladt_{i}", 0.45, (cx - 1.3125 + 0.125 * i, yf - 0.012, 2.33 + 0.225), cl, rot=(0, 0, 0), w=0.117, h=0.024, r=0.002)


def shot_X04(before=False):
    day_sun(6.2, 55.0, 295.0, sky_strength=0.10, hdri=1.0, clamp=2.0)          # from the front-right: rafter stripes across slabs and table
    lm = varied_lawn("lawn_x04", X04_TERR, dry=0.30); tame_bounce(lm)
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), lm, bevel=0)
    x0, x1, y0, y1 = X04_TERR
    rbox("x04_terrace", (x1 - x0, y1 - y0, 0.08), ((x0 + x1) / 2, (y0 + y1) / 2, -0.0405),
         pbr("tiles_x04", "patio_tiles", scale=1.6, tint=srgb(236, 230, 220), val=1.35, sat=0.35, bump=0.4), bevel=0.004)
    rbox("x04_kerb", (x1 - x0 + 0.16, y1 - y0 + 0.08, 0.06), ((x0 + x1) / 2, (y0 + y1) / 2 - 0.04, -0.05),
         pbr("kerb_x04", "concrete_floor_worn_001", scale=0.7, tint=srgb(206, 200, 190), val=1.0, sat=0.5, bump=0.5), bevel=0.012)
    styled_pergola(0.61)
    polish_house("x04_house", 0.0, 4.0 + 4.25, 0.0, W=10.6, D=8.5, H=5.6, pitch=38.0,
                 openings=[(-3.55, 0.85, 1.40, 1.45), (3.65, 0.95, 0.90, 1.35), (-2.7, 3.35, 1.30, 1.40), (0.0, 3.35, 1.00, 1.40), (2.7, 3.35, 1.30, 1.40)],
                 door=(0.0, 0.02, 2.80, 2.30), furnish=True, tint=(230, 220, 204), lit=0.0, downpipes=(5.05,), plinth_z=-0.16)
    x04_house_details(0.0, 4.0, W=10.6, D=8.5, H=5.6, pitch=38.0)
    sprig_hedge("x04_hedge_l", (-6.8, -12.0), (-6.8, 3.6), height=2.2, depth=0.95, density=110, seed=4001)
    sprig_hedge("x04_hedge_r", (7.0, -12.0), (7.0, 3.6), height=2.2, depth=0.95, density=110, seed=4002)
    sprig_hedge("x04_bg_front", (-16.0, -15.0), (16.0, -15.0), height=3.2, depth=1.2, density=60, seed=4003)
    neighbourhood(fences=[((-9.0, -14.0), (-9.0, 16.0)), ((9.5, -14.0), (9.5, 16.0))],
                  trees=[(-11.5, 6.0, 1.3), (-12.5, 16.0, 1.4), (11.5, 9.0, 1.25), (-3.0, 22.0, 1.6), (4.5, 23.0, 1.7), (12.0, -6.0, 1.15)],
                  houses=[(-22.0, 10.0, -90.0), (22.0, 6.0, 90.0)])
    for k, (x, y, r) in enumerate(((3.4, 2.6, 0.46), (-3.6, 3.2, 0.50), (-6.2, 1.0, 0.55), (6.4, -1.5, 0.55))):
        sprig_ball(f"x04_shrub_{k}", (x, y, 0.06), r, density=170, flowers=None, seed=4020 + k)
    fur = x04_furniture()                       # after the hedges/shrubs: shared sprig sources are not in the 'before' kill list
    T_ = X04_TERR
    lawn_blades_v(-6.5, 6.8, -10.5, -3.75, 4200.0, 4011, T_, daisies=0.25)
    lawn_blades_v(-5.2, 3.4, -8.3, -3.75, 4500.0, 4014, T_)          # dense near ground of the hero shot (no bald patches)
    lawn_blades_v(-6.5, -2.65, -3.75, 4.0, 2600.0, 4012, T_)
    lawn_blades_v(2.65, 6.8, -3.75, 4.0, 2600.0, 4013, T_)
    gf = area("x04_fill", (-2.0, -9.0, 4.0), (0.0, 0.0, 1.2), 60, 4.0, srgb(226, 232, 246)); gf.visible_glossy = False
    tk = area("x04_troj_key", (-2.55, -4.50, 2.75), (-1.72, -3.05, 2.45), 10, 0.9, srgb(255, 246, 234))   # mirror rule for the logo face at f250
    rc = bpy.data.collections.new("x04_key_receivers")                    # final QA D1: only the Trojak sees it (it showed as a white rectangle in the door glass)
    for c in bpy.data.objects["INST_TROJAK_C1"].children_recursive:
        if c.type == "MESH": rc.objects.link(c)
    tk.light_linking.receiver_collection = rc
    if before:
        kill = [o for o in bpy.data.collections["PERGOLA"].all_objects] + [bpy.data.objects[n] for n in fur if n in bpy.data.objects]
        for o in kill:
            o.hide_render = True; o.hide_viewport = True
        for o in [o for o in bpy.data.objects if o.name.startswith("x04_troj_key")]:
            o.hide_render = True
    S.frame_start, S.frame_end = 1, X04_END
    baked_camera(smooth_path(flight_path(X04_WP, X04_END, floor=0.15, sigma=10.0, ease_out=30, mono=True), 6.0), fstop=5.6)
    cam = S.camera
    for f, fs in ((1, 5.6), (200, 4.0), (300, 4.0), (420, 6.3), (480, 6.3)):
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.35


def shot_X04B():
    shot_X04(before=True)


XSHOTS["X04"] = shot_X04; XEXPO["X04"] = 0.0; XBAKED.add("X04")
XSHOTS["X04B"] = shot_X04B; XEXPO["X04B"] = 0.0; XBAKED.add("X04B")


# ======================================================================================================================
# X07 = RVN-0007 «Słup nad ziemią, nie w ziemi» (Detail, voice): garden right after a summer rain. Shot A: down an old
# neighbour's picket-fence post (NOT RIVON, no steel) dug into the soil - dark damp band at the ground line. Cut on the same
# downward move to the RIVON post C1 -> Stopa macro (marking face -Y) -> low view: light footing above the lawn, timber
# clear of the ground; pull-back to the whole pergola with the old fence still at the left edge.
X07_END, X07_CUT = 495, 188
X07_G = -0.11                                                   # ground level (lawn / bed); footing tops at z 0
X07_PH = (-4.20, -3.60)
X07_A = [
    (1,   (-3.52, -4.42, 0.84), (-4.20, -3.60, 0.56), 50.0),
    (74,  (-3.58, -4.34, 0.36), (-4.20, -3.60, -0.045), 55.0),    # ground line clear of the subtitle zone on «wchodzi w ziemię»
    (187, (-3.66, -4.25, 0.17), (-4.20, -3.60, -0.075), 60.0),
]
X07_B = [                                                        # frames relative to the cut (1 = f188)
    (1,   (-1.10, -3.72, 0.62), (-1.70, -2.95, 0.30), 60.0),
    (50,  (-1.42, -3.80, 0.24), (-1.70, -2.99, -0.03), 62.0),    # Stopa above the subtitle zone from f221
    (115, (-1.72, -3.86, 0.13), (-1.70, -2.99, -0.035), 60.0),   # Stopa, marking face -Y
    (188, (-2.08, -4.05, 0.07), (-1.68, -2.95, -0.04), 42.0),    # low: step of the footing above the grass, clear of the subtitle
    (262, (-1.52, -7.05, 1.25), (0.42, 0.00, 0.52), 22.5),
    (308, (-1.32, -7.95, 1.55), (0.80, 0.20, 0.36), 21.0),       # near-frontal hero: stepping stones lead under the pergola to the shed
]


def x07_weathered(name, seed, wet=0.13, algae=True):
    """Old untreated fence timber: silver-grey, and (soil contact) a damp dark band with a ragged upper edge at the ground."""
    pal = dict(early=srgb(148, 151, 153), late=srgb(100, 103, 106), knot=srgb(74, 72, 70), end_early=srgb(140, 142, 142), end_late=srgb(100, 102, 104), heart=srgb(255, 255, 255))
    m = wood(name, pal, seed=seed, rough_side=0.85, heart_r=0.0, checks=True, end_dust=False); T = NT(m); b = T.b
    src = b.inputs["Base Color"].links[0].from_socket
    geo = T.n("ShaderNodeNewGeometry"); P = geo.outputs["Position"]
    sp = T.n("ShaderNodeSeparateXYZ"); T.l(P, sp.inputs[0]); z = sp.outputs[2]
    st = T.vmath("MULTIPLY", P, (1.0, 1.0, 0.18)).outputs[0]                     # damp creeps up along the fibres: tongues, not blobs
    n1 = T.noise(st, 60.0, 3.0, 0.6); n2 = T.noise(P, 9.0, 2.0, 0.5); n3 = T.noise(P, 45.0, 3.0, 0.6)
    top = T.math("ADD", X07_G + wet, T.math("ADD", T.math("MULTIPLY", T.math("SUBTRACT", n1.outputs["Fac"], 0.5), 0.10), T.math("MULTIPLY", T.math("SUBTRACT", n2.outputs["Fac"], 0.5), 0.09)))
    damp = T.maprange(T.math("SUBTRACT", top, z), -0.022, 0.030, 0.0, 1.0, "SMOOTHSTEP")
    streak = T.noise(T.vmath("MULTIPLY", P, (1.0, 1.0, 0.05)).outputs[0], 170.0, 3.0, 0.6)       # raised grain of weathered timber
    col = T.mix(T.maprange(streak.outputs["Fac"], 0.50, 0.70, 0.0, 0.68), src, srgb(84, 84, 84))
    crk = T.noise(T.vmath("MULTIPLY", P, (1.0, 1.0, 0.022)).outputs[0], 62.0, 2.0, 0.5)                 # long drying cracks
    col = T.mix(T.maprange(T.math("ABSOLUTE", T.math("SUBTRACT", crk.outputs["Fac"], 0.5)), 0.010, 0.002, 0.0, 0.8), col, srgb(34, 31, 28))
    lic = T.noise(P, 38.0, 4.0, 0.7)
    col = T.mix(T.math("MULTIPLY", T.maprange(lic.outputs["Fac"], 0.63, 0.70, 0.0, 0.6), T.maprange(z, X07_G + 0.35, X07_G + 1.0, 0.0, 1.0)), col, srgb(158, 164, 138))
    dk = T.n("ShaderNodeMix"); dk.data_type = "RGBA"; dk.blend_type = "MULTIPLY"; T.l(damp, dk.inputs["Factor"]); T.l(col, dk.inputs[6]); dk.inputs[7].default_value = (0.26, 0.22, 0.18, 1)
    col = dk.outputs[2]
    if algae:
        ga = T.math("MULTIPLY", T.maprange(T.math("SUBTRACT", z, X07_G), 0.10, 0.01, 0.0, 1.0), T.maprange(n3.outputs["Fac"], 0.45, 0.62, 0.0, 0.55))
        col = T.mix(ga, col, srgb(74, 84, 44))
    T.l(col, b.inputs["Base Color"])
    T.l(T.maprange(damp, 0.0, 1.0, 0.86, 0.46), b.inputs["Roughness"])
    return m


def x07_fence():
    """Old picket fence along x = -4.20: square posts sunk into the bed, two rails and pickets on the neighbour's side. Timber only."""
    rr = np.random.default_rng(707)
    mp = x07_weathered("x07_post_old", 0.23, wet=0.14); mk = x07_weathered("x07_picket_old", 0.61, wet=0.05, algae=False)
    x, h = X07_PH[0], 1.02
    for k in range(-3, 5):
        y = X07_PH[1] + 1.8 * k; t_ = (0.0, 0.0) if k == 0 else tuple(rr.normal(0, 0.010, 2))
        beam(f"x07_fpost_{k}", h + 0.45, (x, y, X07_G + h / 2 - 0.225), mp, rot=(t_[0], t_[1], rr.normal(0, 0.02)), w=0.09, r=0.008)
    y0, y1 = X07_PH[1] - 5.6, 3.66
    for j, zz in enumerate((0.20, 0.72)):
        beam(f"x07_frail_{j}", y1 - y0, (x - 0.065, (y0 + y1) / 2, X07_G + zz + 0.02), mk, rot=(math.radians(90), 0, 0), w=0.038, h=0.07, r=0.003)
    n = int((y1 - y0) / 0.118)
    for i in range(n):
        y = y0 + 0.06 + i * 0.118; hh = 0.90 + rr.normal(0, 0.012)
        beam(f"x07_pick_{i}", hh, (x - 0.096, y, X07_G + 0.06 + hh / 2), mk, rot=(rr.normal(0, 0.008), 0, math.radians(90)), w=0.076, h=0.020, r=0.002)


def x07_water_mat():
    m = plain("x07_water", srgb(40, 38, 34), rough=0.03, spec=0.7); m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33
    return m


def x07_feather(ob, cx, cy, r0, r1, seed):
    """Thin a dense blade patch out with distance (no rectangular edge in the wide shot)."""
    me = ob.data; n = len(me.polygons); V = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3, 3)
    mi = np.zeros(n, np.int32); me.polygons.foreach_get("material_index", mi)
    d = np.hypot(V[:, 0, 0] - cx, V[:, 0, 1] - cy); p = np.clip((r1 - d) / (r1 - r0), 0, 1); p = p * p * (3 - 2 * p)
    k = np.random.default_rng(seed).uniform(0, 1, n) < p; W = V[k].reshape(-1, 3)
    m2 = bpy.data.meshes.new(me.name + "_f"); m2.from_pydata(W.tolist(), [], np.arange(len(W)).reshape(-1, 3).tolist()); m2.update()
    for m in me.materials: m2.materials.append(m)
    m2.polygons.foreach_set("material_index", mi[k]); ob.data = m2


def x07_puddle(name, cx, cy, z, rx, ry, seed, mat):
    rr = np.random.default_rng(seed); ph = rr.uniform(0, 6.28, 4); V = []
    for k in range(72):
        a = 2 * math.pi * k / 72; q = 1 + 0.16 * math.sin(2 * a + ph[0]) + 0.11 * math.sin(3 * a + ph[1]) + 0.06 * math.sin(5 * a + ph[2]) + 0.03 * math.sin(9 * a + ph[3])
        V.append((cx + rx * q * math.cos(a), cy + ry * q * math.sin(a), z))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], [list(range(72))]); me.materials.append(mat); me.update()
    o = bpy.data.objects.new(name, me); FL.link(o, COL); return o


def x07_bed():
    """Damp planting bed along the fence: scanned soil, real relief near the hook post, bark mulch chips, low perennials."""
    soil = pbr("x07_soil", "farm_soil", scale=0.9, tint=srgb(120, 98, 80), val=0.62, sat=0.8, bump=1.2)
    x0, x1, y0, y1 = -4.75, -3.62, -9.4, 3.45; nx, ny = 90, 980
    from mathutils import noise as _mn
    def hz(xx, yy):
        e = max(0.0, min(1.0, (x1 + 0.05 * math.sin(yy * 5.0) - xx) / 0.10, (y1 - yy) / 0.15)); p = Vector((xx * 7.0, yy * 7.0, 3.1))
        h = 0.014 * _mn.noise(p) + 0.009 * _mn.noise(p * 3.1) + 0.006 * _mn.noise(p * 8.0) + 0.0035 * _mn.noise(p * 21.0)
        return X07_G + 0.004 + max(0.004, h + 0.030) * e - 0.03 * (1 - e)
    X = np.linspace(x0, x1, nx); Y = np.linspace(y0, y1, ny); V = [(xx, yy, hz(xx, yy)) for yy in Y for xx in X]
    F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    me = bpy.data.meshes.new("x07_bed"); me.from_pydata(V, [], F); me.update(); me.materials.append(soil)
    for p_ in me.polygons: p_.use_smooth = True
    FL.link(bpy.data.objects.new("x07_bed", me), COL)
    rr = np.random.default_rng(717); chips = [plain(f"x07_chip{k}", c, rough=0.85, noise_bump=0.7, noise_scale=220, col_var=0.35) for k, c in enumerate((srgb(56, 44, 35), srgb(40, 31, 26), srgb(66, 53, 43)))]
    Vc, Fc, Mc = [], [], []
    for k in range(26000):
        near = k < 19000; crumb = k % 5 < 3                     # fibrous shreds + fine crumbs, half sunk into the relief
        cx = rr.uniform(-4.68, -3.70); cy = X07_PH[1] + (rr.normal(0, 0.48) if near else rr.uniform(-5.0, 6.9))
        if abs(cx - X07_PH[0]) < 0.056 and any(abs(cy - (X07_PH[1] + 1.8 * j)) < 0.056 for j in range(-3, 5)): continue
        L_ = rr.uniform(0.003, 0.009) if crumb else 0.010 + 0.034 * rr.beta(1.3, 3.0); W_ = L_ * (rr.uniform(0.5, 0.9) if crumb else rr.uniform(0.12, 0.38)); H_ = W_ * rr.uniform(0.25, 0.6)
        R = Matrix.Rotation(rr.uniform(0, 6.28), 3, "Z") @ Matrix.Rotation(rr.normal(0, 0.16), 3, "X") @ Matrix.Rotation(rr.normal(0, 0.16), 3, "Y"); c0 = len(Vc); zc = hz(cx, cy) + H_ * rr.uniform(0.0, 0.25)
        t0, t1, bow = rr.uniform(0.15, 0.7), rr.uniform(0.15, 0.7), rr.normal(0, 0.12) * L_           # 3 sections, tapered ragged ends
        for sx, tw in ((-1, t0), (rr.uniform(-0.3, 0.3), 1.0), (1, t1)):
            for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                q = R @ Vector((sx * L_ / 2 * rr.uniform(0.82, 1.15), sy * W_ / 2 * tw * rr.uniform(0.7, 1.2) + bow * (1 - sx * sx), sz * H_ / 2 * rr.uniform(0.6, 1.2))); Vc.append((cx + q.x, cy + q.y, zc + q.z))
        fs = [(0, 1, 2, 3), (11, 10, 9, 8)] + [(4 * u + v, 4 * u + 4 + v, 4 * u + 4 + (v + 1) % 4, 4 * u + (v + 1) % 4) for u in (0, 1) for v in range(4)]
        for f_ in fs: Fc.append([c0 + i for i in f_]); Mc.append(k % 3)
    mc = bpy.data.meshes.new("x07_mulch"); mc.from_pydata(Vc, [], Fc); mc.update()
    for c in chips: mc.materials.append(c)
    mc.polygons.foreach_set("material_index", np.array(Mc, np.int32)); FL.link(bpy.data.objects.new("x07_mulch", mc), COL)
    for k, (x, y, r) in enumerate(((-4.02, -2.35, 0.24), (-4.45, -1.2, 0.30), (-4.0, 0.3, 0.27), (-4.05, 2.3, 0.33), (-4.05, -6.1, 0.27), (-4.1, -8.0, 0.3))):
        sprig_ball(f"x07_per{k}", (x, y, X07_G + r * 0.55), r, density=190, flowers=None, seed=7100 + k)


def x07_shed(cx, cy, rot):
    """Timber garden shed: dark vertical boards (single boards, shadow gaps), gable roof in dark shingles, plank door."""
    root = bpy.data.objects.new("x07_shed", None); FL.link(root, COL)
    bd = wood("x07_shed_b", dict(early=srgb(104, 80, 60), late=srgb(74, 56, 42), knot=srgb(52, 40, 30), end_early=srgb(96, 74, 56), end_late=srgb(70, 54, 40), heart=srgb(255, 255, 255)), seed=0.47, rough_side=0.7, heart_r=0.0, checks=False, end_dust=False)
    tr_ = wood("x07_shed_t", dict(early=srgb(176, 146, 110), late=srgb(140, 110, 80), knot=srgb(100, 74, 52), end_early=srgb(170, 140, 104), end_late=srgb(136, 106, 76), heart=srgb(255, 255, 255)), seed=0.72, rough_side=0.7, heart_r=0.0, checks=False, end_dust=False)
    rf = plain("x07_shed_r", srgb(62, 58, 54), rough=0.85, noise_bump=0.8, noise_scale=26, col_var=0.3)
    W, D, H, rise = 3.2, 2.4, 2.05, 0.85
    def P(o): o.parent = root; return o
    P(rbox("x07_shed_core", (W - 0.06, D - 0.06, H), (0, 0, H / 2), plain("x07_shed_dark", srgb(26, 22, 18), rough=0.9), bevel=0))
    nb = int(W / 0.135)
    for i in range(nb):                                         # gable fronts: boards run up to the roof line
        x = -W / 2 + W * (i + 0.5) / nb; hh = H + rise * (1 - abs(x) / (W / 2)) - 0.03
        for sy in (-1, 1): P(beam(f"x07_sb_{i}_{sy}", hh, (x, sy * D / 2, hh / 2), bd, rot=(0, 0, 0), w=W / nb - 0.008, h=0.022, r=0.002))
    ns = int(D / 0.135)
    for i in range(ns):
        for sx in (-1, 1): P(beam(f"x07_ss_{i}_{sx}", H, (sx * W / 2, -D / 2 + D * (i + 0.5) / ns, H / 2), bd, rot=(0, 0, math.radians(90)), w=D / ns - 0.008, h=0.022, r=0.002))
    sl = math.hypot(W / 2, rise); a = math.atan2(rise, W / 2)
    for sx in (-1, 1):
        P(rbox(f"x07_sr_{sx}", (sl + 0.24, D + 0.44, 0.05), (sx * (W / 4 + 0.10), 0, H + rise / 2 - 0.045 + 0.02), rf, bevel=0.006, rot=(0, sx * a, 0)))
    for i in range(6): P(beam(f"x07_sd_{i}", 1.86, (-0.375 + 0.15 * i, -D / 2 - 0.028, 0.96), tr_, rot=(0, 0, 0), w=0.144, h=0.022, r=0.002))
    for zz in (0.35, 1.55): P(rbox(f"x07_sz_{zz}", (0.86, 0.02, 0.10), (0, -D / 2 - 0.05, zz), tr_, bevel=0.003))
    P(rbox("x07_shed_slab", (W + 0.26, D + 0.26, 0.40), (0, 0, -0.2003), pbr("x07_slab_s", "concrete_floor_worn_001", scale=0.8, tint=srgb(214, 210, 202), val=3.0, sat=0.4, bump=0.6), bevel=0.01))
    for zz, ww, hh_ in ((1.90, 0.98, 0.05), ): P(rbox("x07_sf_t", (ww, 0.03, hh_), (0, -D / 2 - 0.04, zz + 0.03), bd, bevel=0.003))
    for sx in (-1, 1): P(rbox(f"x07_sf_{sx}", (0.05, 0.03, 1.93), (sx * 0.478, -D / 2 - 0.04, 0.965), bd, bevel=0.003))
    root.location = (cx, cy, X07_G + 0.10); root.rotation_euler = (0, 0, math.radians(rot)); return root


def shot_X07():
    day_sun(6.4, 30.0, 312.0, sky_strength=0.12, col=(255, 228, 198), hdri=1.0, clamp=2.0)                     # after the rain, low sun from the front-right: lights the fence post and the Stopa marking face
    lm = varied_lawn("lawn_x07", (90.0, 90.4, -90.4, -90.0), dry=0.30); tame_bounce(lm)
    rbox("lawn", (600, 600, 0.02), (0, 0, X07_G - 0.01), lm, bevel=0)
    styled_pergola(0.61)
    pcm = powder_coat_macro()
    for k in range(1, 5):
        for c in bpy.data.objects[f"INST_STOPA_C{k}"].children_recursive:
            if c.type == "MESH":
                for i in range(len(c.data.materials)):
                    if c.data.materials[i] and "powder" in c.data.materials[i].name.lower(): c.data.materials[i] = pcm
    con = pbr("footing_x07", "concrete_floor_worn_001", scale=0.6, tint=srgb(216, 212, 204), val=3.3, sat=0.40, bump=0.9)
    for k, (x, y) in enumerate(((-1.70, -2.95), (1.70, -2.95), (1.70, 2.95), (-1.70, 2.95))):
        rbox(f"x07_foot{k}", (0.34, 0.34, 0.60), (x, y, -0.3003), con, bevel=0.010, seg=4)
    x07_fence(); x07_bed()
    slab = pbr("slab_x07", "concrete_floor_worn_001", scale=0.8, tint=srgb(212, 207, 198), val=3.3, sat=0.45, bump=0.7)
    slab.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.5
    ys = [-3.80 + 0.74 * k for k in range(16)]; rr = np.random.default_rng(727)
    for k, y in enumerate(ys):
        rbox(f"x07_step{k}", (0.95, 0.52, 0.08), (rr.normal(0, 0.012), y, X07_G - 0.012), slab, bevel=0.008, rot=(0, 0, rr.normal(0, 0.012)))
    bp = wood("x07_bench", PINE, seed=0.83, rough_side=0.6, checks=True, end_dust=False)
    beam("x07_bench_top", 1.55, (2.75, 1.30, X07_G + 0.50), bp, rot=(math.radians(90), 0, 0), w=0.34, h=0.085, r=0.006)
    for sy in (-1, 1): (beam(f"x07_bench_leg{sy}", 0.40, (2.75, 1.30 + sy * 0.52, X07_G + 0.2575), bp, rot=(0, 0, 0), w=0.26, h=0.10, r=0.005), rbox(f"x07_bench_pad{sy}", (0.42, 0.30, 0.20), (2.75, 1.30 + sy * 0.52, X07_G - 0.0425), con, bevel=0.008))
    x07_shed(3.9, 7.6, -14.0)
    n0 = set(bpy.data.objects)
    sprig_hedge("x07_hedge_b", (-9.0, 11.2), (12.0, 11.2), height=2.3, depth=1.0, density=140, seed=7001)
    sprig_hedge("x07_bg_back", (-26.0, 24.0), (26.0, 24.0), height=5.0, depth=1.6, density=55, seed=7004)
    sprig_hedge("x07_bg_far_l", (-15.0, -16.0), (-15.0, 24.0), height=4.6, depth=1.5, density=55, seed=7005)
    sprig_hedge("x07_hedge_r", (8.0, -12.0), (8.0, 11.0), height=2.1, depth=0.95, density=140, seed=7002)
    sprig_hedge("x07_bg_l", (-9.5, -14.0), (-9.5, 12.0), height=2.9, depth=1.2, density=70, seed=7003)
    for o in set(bpy.data.objects) - n0:                            # review P1-3: hedges stood on z 0, the lawn is at -0.11
        if o.parent is None and o.name.startswith(("x07_hedge", "x07_bg")): o.location.z -= 0.15
    for k, (x, y, r) in enumerate(((1.5, 7.2, 0.5), (6.3, 6.0, 0.62), (-2.6, 9.6, 0.7), (6.8, 1.0, 0.55), (-6.2, -1.4, 0.6), (-6.6, 2.4, 0.75))):
        sprig_ball(f"x07_shrub_{k}", (x, y, X07_G + 0.10), r, density=160, flowers=None, seed=7020 + k)
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -150))
        for k, (x, y, sc) in enumerate(((-11.5, 4.0, 1.35), (-12.5, 14.0, 1.6), (-5.5, 17.0, 2.7), (0.6, 19.0, 3.1), (6.6, 17.5, 2.6), (12.5, 15.0, 2.9), (-1.8, 15.5, 2.1), (3.6, 21.0, 3.4), (9.6, 19.5, 3.0), (13.0, 9.0, 1.9), (12.0, 1.0, 1.3), (-11.0, -8.0, 1.2), (-1.5, 26.0, 2.1), (12.0, 24.0, 2.0))):
            instance(tr, (x, y, X07_G - 0.05), rot=(0, 0, 0.6 + 1.9 * k), scale=sc)
    except Exception as e:
        print("WARN trees X07", e)
    T_ = (90.0, 90.4, -90.4, -90.0)
    for k, (a0, a1, b0, b1, d) in enumerate(((-3.60, -0.50, -11.0, 4.0, 3200.0), (0.50, 6.5, -11.0, 4.0, 1900.0), (-0.50, 0.50, -11.0, -4.07, 3200.0), (0.50, 4.2, -8.0, -2.6, 2600.0), (-3.60, -0.50, -8.0, -3.0, 1600.0), (-0.50, 0.50, -8.0, -4.07, 1600.0), (-3.60, 7.5, 4.0, 10.6, 500.0), (-3.62, -0.50, -6.8, 0.6, 5500.0))):
        o = lawn_blades_v(a0, a1, b0, b1, d, 7010 + k, T_); o.location.z = X07_G + 0.06
        if d > 5000: x07_feather(o, -1.75, -3.10, 0.6, 3.6, 7090)
    for k in range(len(ys) - 1):                                  # grass in the joints of the stepping stones
        o = lawn_blades_v(-0.50, 0.50, ys[k] + 0.27, ys[k + 1] - 0.27, 2200.0, 7040 + k, T_); o.location.z = X07_G + 0.06
    gl = area("x07_stopa_glint", (-1.25, -4.55, 0.95), (-1.70, -3.00, 0.09), 16.0, 0.9, srgb(236, 240, 250), size_y=0.7)       # soft gradient on the marking face (P2-4), steel of C1 only
    rc = bpy.data.collections.new("x07_glint_receivers")
    for c in bpy.data.objects["INST_STOPA_C1"].children_recursive:
        if c.type == "MESH": rc.objects.link(c)
    gl.light_linking.receiver_collection = rc
    gf = area("x07_fill", (-1.5, -8.0, 4.0), (-0.5, 0.0, 1.0), 70, 4.0, srgb(222, 232, 250)); gf.visible_glossy = False
    S.frame_start, S.frame_end = 1, X07_END
    pA = smooth_path(flight_path(X07_A, X07_CUT - 1, floor=0.35, sigma=12.0, ease_out=0, mono=True), 6.0)
    pB = smooth_path(flight_path(X07_B, X07_END - X07_CUT + 1, floor=0.18, sigma=10.0, ease_out=34, mono=True), 6.0)
    baked_camera(pA + pB, fstop=4.0, cuts=(X07_CUT,))
    cam = S.camera
    for f, fs in ((1, 4.5), (187, 5.6), (188, 5.6), (256, 8.0), (372, 9.0), (440, 6.3), (495, 6.3)):
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.35


XSHOTS["X07"] = shot_X07; XEXPO["X07"] = 0.28; XBAKED.add("X07"); XCUTS["X07"] = (188,)


# ======================================================================================================================
# X61 = RVN-0061 «Trzy sposoby na pergolę z RIVON» (Detail, voice): one lateral camera move along a restored red-brick farm
# building, cobbled yard, clear morning. Station 1: the connector set of one pergola on a low old platform; station 2: the
# same set + the timber of the same pergola stacked on stickers; station 3: the finished pergola. Sets/stack come from
# layout.json (4 Stopa, 4 Trojak 3D, 22 Mocowanie belek 2; 4 posts, 4 beams, 11 rafters) - the same exact STEP meshes.
X61_END = 546
X61_S1, X61_S2, X61_ST = (-11.0, -2.55), (-7.35, -2.55), (-4.95, -2.95)           # platform centres; stack front-end centre
X61_WP = [                                                        # pre-final r1 P0-4: whole pergola in frame from f429
    (1,   (-11.95, -4.45, 1.30), (-11.50, -2.55, 0.20), 34.0),
    (104, (-10.75, -4.75, 1.42), (-10.70, -2.45, 0.20), 31.0),
    (158, (-7.85, -4.95, 1.46), (-7.25, -2.40, 0.22), 30.0),
    (262, (-5.55, -5.30, 1.40), (-5.20, -2.30, 0.26), 28.0),
    (318, (-3.20, -6.35, 1.64), (-1.00, -2.00, 1.50), 26.0),
    (372, (-2.40, -7.20, 1.70), (0.10, -0.80, 1.42), 22.5),
    (430, (-2.10, -7.75, 1.72), (0.38, 0.00, 1.00), 21.0),
    (546, (-1.95, -8.40, 1.74), (0.42, 0.00, 0.55), 21.0),
]


X61_SETS = []


def x61_place(ref, dst, rotz, z0):
    """Linked copies of one RIVON part (exact STEP mesh, orientation as mounted), bounding box bottom on z0, centred on dst."""
    emp = bpy.data.objects[ref]; bpy.context.view_layer.update(); kids = [c for c in emp.children_recursive if c.type == "MESH" and c.name.startswith(ref[5:] + "_s")]
    P = np.array([list(c.matrix_world @ Vector(b)) for c in kids for b in c.bound_box]); lo, hi = P.min(0), P.max(0); c0 = (lo + hi) / 2
    M = Matrix.Translation((dst[0], dst[1], z0)) @ Matrix.Rotation(rotz, 4, "Z") @ Matrix.Translation((-c0[0], -c0[1], -lo[2]))
    out = []
    for c in kids:
        me = bpy.data.meshes.get("x61set_" + c.data.name)
        if me is None:                                                       # same exact geometry, own material slot (satin RAL 9005 readable at 2-3 m)
            me = c.data.copy(); me.name = "x61set_" + c.data.name
            for i in range(len(me.materials)): me.materials[i] = bpy.data.materials.get("x61_coat") or x61_coat()
        o = bpy.data.objects.new(f"x61p_{c.name}", me); o.matrix_world = M @ c.matrix_world; FL.link(o, COL); out.append(o); X61_SETS.append(o)
    return out, hi - lo


def x61_coat():
    m = powder_coat(neutral=2); m.name = "x61_coat"; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = 0.5; b.inputs["Specular Tint"].default_value = (0.86, 0.93, 1.0, 1); return m


def x61_platform(nm, cx, cy, rotz, seed):
    """Low platform of old grey planks (clearly not RIVON timber) with the connector set."""
    pal = dict(early=srgb(134, 124, 112), late=srgb(96, 88, 80), knot=srgb(70, 62, 54), end_early=srgb(120, 112, 100), end_late=srgb(90, 82, 74), heart=srgb(255, 255, 255))
    old = wood(nm + "_old", pal, seed=seed, rough_side=0.85, heart_r=0.0, checks=True, end_dust=False)
    leg = wood(nm + "_leg", dict(pal, end_early=srgb(104, 98, 90), end_late=srgb(88, 82, 75)), seed=seed + 0.37, rough_side=0.85, heart_r=0.0, checks=False, end_dust=False, pith=(0.16, -0.11))
    blk = wood(nm + "_blk", pal, seed=seed + 0.2, rough_side=0.6, heart_r=0.0, checks=False, end_dust=False)
    R = Matrix.Rotation(rotz, 3, "Z"); H = 0.30
    def W(x, y): v = R @ Vector((x, y, 0)); return (cx + v.x, cy + v.y)
    for i in range(12):
        x, y = W(0, -0.82 + 0.15 * i); beam(f"{nm}_pl{i}", 2.16, (x, y, H - 0.0175), old, rot=(0, math.radians(90), rotz), w=0.035, h=0.144, r=0.004)
    for sx in (-0.82, 0.0, 0.82):
        x, y = W(sx, 0); beam(f"{nm}_br{sx}", 1.70, (x, y, (H - 0.035 - 0.016) / 2), leg, rot=(math.radians(90), 0, rotz), w=0.10, h=H - 0.035 + 0.016, r=0.005)
    for i in range(4):                                                      # back row: Trojak 3D as mounted (logo face to the camera), arms on small oak blocks
        dx = -0.75 + 0.50 * i; x, y = W(dx, 0.56); obs, sz = x61_place(f"INST_TROJAK_C1", (x, y), rotz, H)
        bpy.context.view_layer.update()
        for bx, by in ((dx + 0.095, 0.56 - sz[1] / 2 + 0.05), (dx - sz[0] / 2 + 0.05, 0.56 + 0.095)):
            q = W(bx, by); rbox(f"{nm}_b{i}_{bx:.2f}_{by:.2f}", (0.06, 0.06, sz[2] - 0.1005), (q[0], q[1], H + (sz[2] - 0.1005) / 2), blk, bevel=0.003, rot=(0, 0, rotz))
        x, y = W(dx, 0.06); x61_place("INST_STOPA_C1", (x, y), rotz, H)     # Stopa, marking face to the camera
    for k in range(22):
        r_, c_ = divmod(k, 11); x, y = W(-0.90 + 0.18 * c_, -0.36 - 0.28 * r_); x61_place("INST_MOCOW_L_0", (x, y), rotz, H)


def x61_stack(cx, cy, rotz):
    """The pergola's own timber (sizes from layout.json) stacked on stickers, front ends flush."""
    import json as _j
    T = {t["id"]: t for t in _j.loads((HERE.parents[2] / "videos/rivon_film/layout.json").read_text())["timber"]}
    pine = wood("x61_pine", seed=0.61); R = Matrix.Rotation(rotz, 3, "Z"); n = 0
    st = wood("x61_stick", PINE, seed=0.13, rough_side=0.75, checks=False)
    def put(L, x, z, w, h):
        nonlocal n
        v = R @ Vector((x, L / 2, 0)); beam(f"x61_t{n}", L, (cx + v.x, cy + v.y, z), pine, rot=(math.radians(90), 0, rotz), w=w, h=h, r=0.002); n += 1
    Z0 = -0.0135; n_before = set(bpy.data.objects)
    big = sorted((max(t["size_mm"]) / 1000 for t in T.values() if t["kind"] in ("post", "beam")), reverse=True); raf = [max(t["size_mm"]) / 1000 for t in T.values() if t["kind"] == "rafter"]
    order = [big[0], big[2], big[4], big[6], big[7], big[5], big[3], big[1]]; bw = 0.094; z = 0.12 + 0.10
    def stick(y, z_, L=1.06): v = R @ Vector((0, y, 0)); beam(f"x61_s{y:.1f}_{z_:.2f}", L, (cx + v.x, cy + v.y, z_), st, rot=(0, math.radians(90), rotz), w=0.028, r=0.002)
    for y in (0.35, 1.25, 2.15): v = R @ Vector((0, y, 0)); beam(f"x61_base{y}", 1.10, (cx + v.x, cy + v.y, 0.05), st, rot=(0, math.radians(90), rotz), w=0.10, r=0.004); stick(y, 0.114)
    for y in (3.1, 4.6): v = R @ Vector((0, y, 0)); beam(f"x61_base{y}", 1.10, (cx + v.x, cy + v.y, 0.05), st, rot=(0, math.radians(90), rotz), w=0.10, r=0.004); stick(y, 0.114)
    z = 0.128 + bw / 2
    for i, L in enumerate(order): put(L, -0.42 + 0.12 * i, z, bw, bw)
    z2 = 0.128 + bw
    for y in (0.35, 1.25, 2.15): stick(y, z2 + 0.014)
    z = z2 + 0.028 + 0.0475
    for i in range(6): put(raf[i], -0.40 + 0.16 * i, z, 0.045, 0.095)
    for y in (0.35, 1.25, 2.15): stick(y, z + 0.0475 + 0.014, 0.92)
    z = z + 0.0475 + 0.028 + 0.0475
    for i in range(5): put(raf[6 + i], -0.32 + 0.16 * i, z, 0.045, 0.095)
    for o in set(bpy.data.objects) - n_before: o.location.z += Z0             # P0-1: base blocks rest on the cobbles


def x61_brick_mat():
    """Brick wall in world space (no seams between wall boxes), real course height 75 mm (12 courses per 0.9 m tile); three samples
    shifted by whole courses (4 / 8 of 12) are switched by large noise patches, so no horizontal bands repeat."""
    m, T = new_mat("x61_brick"); b = T.b; P = T.n("ShaderNodeNewGeometry").outputs["Position"]; sc = 0.90
    def smp(dz, dx):
        mp = T.n("ShaderNodeMapping"); mp.inputs["Location"].default_value = (dx, 0, dz); mp.inputs["Scale"].default_value = (1 / sc,) * 3; T.l(P, mp.inputs[0])
        return [T.img(ph_tex("large_red_bricks", k), mp.outputs[0], proj="BOX", **({} if k == "diff" else dict(cs="Non-Color"))).outputs[0] for k in ("diff", "rough")]
    A_, B_, C_ = smp(0, 0), smp(4 / 12, 0), smp(8 / 12, 0)
    n1 = T.noise(P, 1.1, 3.0, 0.55); n2 = T.noise(T.vmath("ADD", P, (13.7, 0, 5.1)).outputs[0], 1.3, 3.0, 0.55)
    w1 = T.maprange(n1.outputs["Fac"], 0.485, 0.515, 0.0, 1.0); w2 = T.maprange(n2.outputs["Fac"], 0.485, 0.515, 0.0, 1.0)
    col = T.mix(w2, T.mix(w1, A_[0], B_[0]), C_[0]); rg = T.mix(w2, T.mix(w1, A_[1], B_[1]), C_[1])
    bw = T.n("ShaderNodeRGBToBW"); T.l(col, bw.inputs[0])
    hs = T.n("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.66; hs.inputs["Value"].default_value = 0.95; T.l(T.mix(1.0, col, srgb(214, 186, 160), "MULTIPLY"), hs.inputs["Color"])
    n3 = T.noise(P, 0.45, 4.0, 0.6); n4 = T.noise(P, 2.3, 3.0, 0.6)
    c = T.mix(1.0, hs.outputs[0], T.mix(T.maprange(n3.outputs["Fac"], 0.35, 0.65, 0.0, 1.0), srgb(208, 194, 180), srgb(255, 246, 236)), "MULTIPLY")
    c = T.mix(T.maprange(n4.outputs["Fac"], 0.56, 0.76, 0.0, 0.30), c, srgb(150, 106, 84)); T.l(c, b.inputs["Base Color"])
    rb = T.n("ShaderNodeRGBToBW"); T.l(rg, rb.inputs[0]); T.l(rb.outputs[0], b.inputs["Roughness"])
    bp = T.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.004; T.l(bw.outputs[0], bp.inputs["Height"]); T.l(bp.outputs[0], b.inputs["Normal"])
    return m


def x61_yard_mat():
    """Cobbles in world space: softer relief, moss in some joints, large damp / dry patches."""
    m = pbr("x61_cobble", "cobblestone_square", scale=1.7, tint=srgb(226, 216, 202), val=1.25, sat=0.55, bump=0.75); T = NT(m); b = T.b
    src = b.inputs["Base Color"].links[0].from_socket; P = T.n("ShaderNodeNewGeometry").outputs["Position"]
    bw = T.n("ShaderNodeRGBToBW"); T.l(src, bw.inputs[0]); joint = T.maprange(bw.outputs[0], 0.20, 0.07, 0.0, 1.0)
    n1 = T.noise(P, 0.55, 4.0, 0.6); n2 = T.noise(P, 1.9, 4.0, 0.65)
    c = T.mix(T.math("MULTIPLY", joint, T.maprange(n2.outputs["Fac"], 0.46, 0.60, 0.0, 0.85)), src, srgb(74, 88, 42))
    c = T.mix(1.0, c, T.mix(T.maprange(n1.outputs["Fac"], 0.38, 0.62, 0.0, 1.0), srgb(196, 192, 190), srgb(255, 252, 246)), "MULTIPLY"); T.l(c, b.inputs["Base Color"])
    return m


def x61_barn(y=5.2, x0=-17.0, x1=8.6, H=3.15):
    """Restored brick farm building: brick wall on a stone plinth, two timber windows, a big plank gate, clay-tile roof."""
    br = x61_brick_mat()
    holes = [(-13.2, 1.0, 1.1, 1.1), (-9.1, 1.0, 1.1, 1.1), (5.1, 1.0, 1.1, 1.1)]; gate = (-4.6, 0.0, 2.7, 2.5); xs = sorted([(h[0] - h[2] / 2, h[0] + h[2] / 2, h[1], h[1] + h[3]) for h in holes + [gate]]); cur = x0
    def wall(a, b, za, zb, k): rbox(f"x61_w{k}", (b - a, 0.40, zb - za), ((a + b) / 2, y + 0.20, (za + zb) / 2), br, bevel=0)
    for k, (a, b, za, zb) in enumerate(xs):
        wall(cur, a, 0.0, H, f"m{k}"); wall(a, b, zb, H, f"t{k}")
        if za > 0.01: wall(a, b, 0.0, za, f"b{k}")
        cur = b
    wall(cur, x1, 0.0, H, "end")
    rbox("x61_side", (0.40, 7.0, H), (x1 - 0.20, y + 3.7, H / 2), br, bevel=0)
    st = pbr("x61_plinth", "concrete_floor_worn_001", scale=0.7, tint=srgb(188, 180, 168), val=1.7, sat=0.5, bump=1.2)
    segs = [(x0, gate[0] - gate[2] / 2), (gate[0] + gate[2] / 2, x1 + 0.03)]
    for k, (a, b) in enumerate(segs): rbox(f"x61_pl{k}", (b - a, 0.10, 0.62), ((a + b) / 2, y - 0.02, 0.21), st, bevel=0.01)
    dk = plain("x61_dark", srgb(24, 21, 18), rough=0.95); rbox("x61_inner", (x1 - x0 - 0.9, 0.05, H), ((x0 + x1) / 2, y + 1.6, H / 2), dk, bevel=0)
    lint = wood("x61_oldoak", dict(early=srgb(112, 84, 60), late=srgb(78, 58, 42), knot=srgb(54, 40, 30), end_early=srgb(110, 82, 58), end_late=srgb(76, 56, 40), heart=srgb(255, 255, 255)), seed=0.9, rough_side=0.75, heart_r=0.0, checks=True, end_dust=False)
    wf = plain("x61_wframe", srgb(226, 220, 206), rough=0.55, noise_bump=0.2, noise_scale=120, col_var=0.05); gl = window_glass_mat()
    for k, (cx, z, w, h) in enumerate(holes):
        beam(f"x61_lin{k}", w + 0.5, (cx, y + 0.09, z + h + 0.09), lint, rot=(0, math.radians(90), 0), w=0.18, h=0.20, r=0.006)
        rbox(f"x61_sill{k}", (w + 0.16, 0.30, 0.06), (cx, y + 0.06, z - 0.02), st, bevel=0.008)
        fy = y + 0.17
        for nm, sz, c in (("l", (0.07, 0.06, h - 0.15), (cx - w / 2 + 0.035, fy, z + h / 2 + 0.005)), ("r", (0.07, 0.06, h - 0.15), (cx + w / 2 - 0.035, fy, z + h / 2 + 0.005)), ("b", (w, 0.06, 0.08), (cx, fy, z + 0.04)), ("t", (w, 0.06, 0.07), (cx, fy, z + h - 0.035)),
                          ("m", (0.06, 0.055, h), (cx, fy, z + h / 2)), ("h1", (w, 0.045, 0.028), (cx, fy, z + h * 0.36)), ("h2", (w, 0.045, 0.028), (cx, fy, z + h * 0.68))):
            rbox(f"x61_wf{k}{nm}", sz, c, wf, bevel=0.004)
        g = rbox(f"x61_gl{k}", (w - 0.1, 0.008, h - 0.1), (cx, fy + 0.012, z + h / 2), gl, bevel=0); g.visible_shadow = False
    gm = wood("x61_gate", dict(early=srgb(96, 104, 88), late=srgb(70, 78, 66), knot=srgb(54, 56, 46), end_early=srgb(92, 100, 84), end_late=srgb(68, 74, 62), heart=srgb(255, 255, 255)), seed=0.33, rough_side=0.7, heart_r=0.0, checks=False, end_dust=False)
    n = 18
    for i in range(n): beam(f"x61_g{i}", gate[3] - 0.05, (gate[0] - gate[2] / 2 + gate[2] * (i + 0.5) / n, y + 0.17, gate[3] / 2 + 0.01), gm, rot=(0, 0, 0), w=gate[2] / n - 0.008, h=0.03, r=0.003)
    for zz in (0.45, 1.95):
        for sx in (-1, 1): rbox(f"x61_gr{zz}{sx}", (gate[2] / 2 - 0.08, 0.03, 0.14), (gate[0] + sx * gate[2] / 4, y + 0.14, zz), gm, bevel=0.004)
    rbox("x61_gslit", (0.012, 0.02, gate[3] - 0.05), (gate[0], y + 0.152, gate[3] / 2), dk, bevel=0)
    beam("x61_glin", gate[2] + 0.6, (gate[0], y + 0.09, gate[3] + 0.11), lint, rot=(0, math.radians(90), 0), w=0.18, h=0.24, r=0.006)
    m = plain("x61_tiles", srgb(150, 86, 62), rough=0.8, noise_bump=0.3, noise_scale=50); T = NT(m); b = T.b          # clay tiles
    geo = T.n("ShaderNodeNewGeometry"); sp = T.n("ShaderNodeSeparateXYZ"); T.l(geo.outputs["Position"], sp.inputs[0]); oi = T.n("ShaderNodeObjectInfo")
    u = T.math("ADD", T.math("DIVIDE", sp.outputs[0], 0.18), 200.0); wn = T.n("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "2D"; T.l(T.comb(T.math("FLOOR", u), T.math("MULTIPLY", oi.outputs["Random"], 91.0), 0.0), wn.inputs["Vector"])
    big = T.noise(geo.outputs["Position"], 0.7, 4.0, 0.6); c = T.mix(wn.outputs["Value"], srgb(112, 70, 56), srgb(146, 98, 76)); c = T.mix(T.maprange(big.outputs["Fac"], 0.44, 0.66, 0.0, 0.7), c, srgb(84, 72, 62)); T.l(c, b.inputs["Base Color"])
    bp = T.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.0; bp.inputs["Distance"].default_value = 0.03
    T.l(T.math("POWER", T.math("MULTIPLY", T.math("ABSOLUTE", T.math("SUBTRACT", T.math("FRACT", u), 0.5)), 2.0), 2.0), bp.inputs["Height"]); T.l(bp.outputs[0], b.inputs["Normal"])
    a = math.radians(40.0); ca, sa = math.cos(a), math.sin(a); ye, ze = y - 0.42, H + 0.02 - 0.42 * math.tan(a) + 0.28
    rbox("x61_roofbase", (x1 - x0 + 0.5, 5.2, 0.10), ((x0 + x1) / 2, ye + 2.6 * ca + 0.06 * sa, ze + 2.6 * sa - 0.06 * ca), lint, bevel=0.004, rot=(a, 0, 0))
    for i in range(24):
        s_ = (i + 0.5) * 0.217; rbox(f"x61_c{i}", (x1 - x0 + 0.6, 0.262, 0.020), ((x0 + x1) / 2, ye + s_ * ca - 0.025 * sa, ze + s_ * sa + 0.025 * ca), m, bevel=0.005, rot=(a - 0.06, 0, 0))
    for i in range(int((x1 - x0) / 0.8)): beam(f"x61_raf{i}", 0.62, (x0 + 0.5 + 0.8 * i, y - 0.16, H - 0.02 + 0.10), lint, rot=(math.radians(90) - 0 + a, 0, 0), w=0.10, r=0.004)


def shot_X61():
    day_sun(5.6, 36.0, 238.0, sky_strength=0.12, col=(255, 234, 208), hdri=1.0, clamp=2.0)          # clear morning, one sun from the front-left
    cob = x61_yard_mat()
    rbox("x61_yard", (60, 40, 0.02), (0, -4.0, -0.0225), cob, bevel=0)
    styled_pergola(0.61); pcm = powder_coat_macro()
    for o in bpy.data.collections["PERGOLA"].all_objects:                    # shared STEP meshes: pergola and the laid-out sets get the same coat
        if o.type == "MESH" and not o.name.startswith("SCREW"):
            for i in range(len(o.data.materials)):
                if o.data.materials[i] and "powder" in o.data.materials[i].name.lower(): o.data.materials[i] = pcm
    con = pbr("footing_x61", "concrete_floor_worn_001", scale=0.6, tint=srgb(216, 212, 204), val=2.9, sat=0.40, bump=0.8)
    for k, (x, y) in enumerate(((-1.70, -2.95), (1.70, -2.95), (1.70, 2.95), (-1.70, 2.95))): rbox(f"x61_foot{k}", (0.44, 0.44, 0.40), (x, y, -0.2003), con, bevel=0.010, seg=4)
    x61_barn()
    x61_platform("x61_s1", X61_S1[0], X61_S1[1], 0.0, 0.42)
    x61_platform("x61_s2", X61_S2[0], X61_S2[1], 0.0, 0.77)
    x61_stack(X61_ST[0], X61_ST[1], math.radians(12.0))
    clay = plain("x61_pot", srgb(168, 112, 82), rough=0.8, noise_bump=0.4, noise_scale=80, col_var=0.15); soil = plain("x61_soil", srgb(52, 40, 30), rough=0.95, noise_bump=0.6, noise_scale=300)
    pot = [(0.0, 0.0), (0.20, 0.0), (0.24, 0.05), (0.29, 0.52), (0.31, 0.56), (0.28, 0.56), (0.26, 0.53), (0.21, 0.06), (0.0, 0.06)]
    for j, (x, y, sc) in enumerate(((-11.2, 4.55, 1.0), (-7.0, 4.55, 0.9), (-2.75, 4.6, 1.05), (3.3, 4.5, 0.95), (6.0, 4.55, 1.0))):
        lathe(f"x61_pot{j}", [(r * sc, z * sc) for r, z in pot], (x, y, -0.012), clay, seg=40); lathe(f"x61_soil{j}", [(0.0, 0.50 * sc), (0.27 * sc, 0.50 * sc)], (x, y, -0.012), soil, seg=32)
        sprig_ball(f"x61_green{j}", (x, y, 0.80 * sc), 0.42 * sc, density=270, flowers=None, seed=6140 + j)
    tb = wood("x61_table", dict(early=srgb(150, 112, 76), late=srgb(118, 84, 54), knot=srgb(96, 66, 44), end_early=srgb(150, 112, 76), end_late=srgb(118, 84, 54), heart=srgb(255, 255, 255)), seed=0.5, rough_side=0.6, heart_r=0.0, checks=False, end_dust=False)
    for i in range(3): beam(f"x61_bt{i}", 1.7, (-0.75 + 0.145 * i, 0.9, 0.436), tb, rot=(math.radians(90), 0, 0), w=0.138, h=0.045, r=0.004)          # plain bench under the pergola
    for sy in (-1, 1): beam(f"x61_bl{sy}", 0.39, (-0.605, 0.9 + sy * 0.6, 0.181), tb, rot=(0, 0, 0), w=0.36, h=0.06, r=0.004)
    rr = np.random.default_rng(6161); lf = [plain(f"x61_leaf{k}", c, rough=0.75, col_var=0.2, noise_scale=30) for k, c in enumerate((srgb(150, 104, 52), srgb(118, 78, 44), srgb(164, 132, 70)))]; Vl, Fl, Ml = [], [], []
    for k in range(95):                                                      # scattered dry leaves (curled, resting on the stones)
        x, y = rr.uniform(-13.5, 5.0), rr.uniform(-7.6, 4.2); a, L_ = rr.uniform(0, 6.28), rr.uniform(0.035, 0.060); c0 = len(Vl)
        for u, w_ in ((-0.5, 0.0), (-0.2, 0.24), (0.15, 0.26), (0.5, 0.0)):
            for v in ((-1, 1) if w_ else (0,)):
                px, py = u * L_, v * w_ * L_; Vl.append((x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a), -0.0085 + 0.010 * abs(v) * rr.uniform(0.3, 1.0) + 0.006 * abs(u)))
        Fl += [[c0, c0 + 1, c0 + 2], [c0 + 1, c0 + 3, c0 + 4, c0 + 2], [c0 + 3, c0 + 5, c0 + 4]]; Ml += [k % 3] * 3
    ml = bpy.data.meshes.new("x61_leaves"); ml.from_pydata(Vl, [], Fl); ml.update(); [ml.materials.append(q) for q in lf]; ml.polygons.foreach_set("material_index", np.array(Ml, np.int32)); FL.link(bpy.data.objects.new("x61_leaves", ml), COL)
    sprig_hedge("x61_bg_r", (11.5, -14.0), (11.5, 16.0), height=3.6, depth=1.4, density=120, seed=6101); sprig_hedge("x61_bg_l", (-19.5, -14.0), (-19.5, 14.0), height=3.6, depth=1.4, density=100, seed=6102)
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -150))
        for k, (x, y, sc) in enumerate(((-15.0, 15.0, 1.5), (-11.0, 16.5, 1.6), (-7.2, 15.2, 1.45), (-3.0, 16.4, 1.6), (0.8, 15.0, 1.5), (4.4, 16.6, 1.6), (8.2, 15.4, 1.5), (12.0, 16.0, 1.6), (15.5, 12.0, 1.5), (15.0, 3.0, 1.5))): instance(tr, (x, y, 5.1 if x < 10 else -0.05), rot=(0, 0, 0.8 + 1.9 * k), scale=sc)
    except Exception as e:
        print("WARN trees X61", e)
    rc = bpy.data.collections.new("x61_glint_receivers")                    # soft cards seen only in the coat of the laid-out parts (never in glass / timber)
    for o in X61_SETS: rc.objects.link(o)
    for k, (cx, _) in enumerate((X61_S1, X61_S2)):
        for nm, loc, tgt, e in (("lo", (cx + 0.6, -5.6, 0.35), (cx, -2.6, 0.45), 90.0), ("hi", (cx, 1.4, 1.65), (cx, -2.5, 0.40), 26.0)):
            g_ = area(f"x61_gl_{nm}{k}", loc, tgt, e, 3.0, srgb(240, 243, 250), size_y=1.0); g_.visible_diffuse = False; g_.light_linking.receiver_collection = rc
    gf = area("x61_fill", (-4.0, -10.0, 4.5), (-4.0, 0.0, 0.8), 60, 5.0, srgb(224, 232, 248)); gf.visible_glossy = False
    S.frame_start, S.frame_end = 1, X61_END
    baked_camera(smooth_path(flight_path(X61_WP, X61_END, floor=0.30, sigma=12.0, ease_out=40, mono=True), 8.0), fstop=5.6)
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.35


XSHOTS["X61"] = shot_X61; XEXPO["X61"] = 0.25; XBAKED.add("X61")


# ======================================================================================================================
# X12 = RVN-0012 «Części na trawie, pergola w jednym ujęciu» (Motion one-shot, no voice): the whole kit of one pergola lies
# neatly on a birch-plywood board and on timber stickers in the grass (knolling, seen from above) next to four concrete
# footings. In ONE continuous camera move (no cut) every part lifts off the kit and flies into its place in the
# validated X06 assembly order/directions: Stopa -> posts -> frame (long beams, Trojak 3D slide on, end beams, join,
# drop) -> Mocowanie belek 2 wave -> rafter wave -> screws. Ends low 3/4 at golden hour, the empty board in the
# foreground-left, a lake with a far forest shore and a timber jetty behind. New plot: lakeside summer cottage (dark
# stained boards), pines (fir saplings) and sandy lawn - no polish_house render facade, no terrace, no brick.
from mathutils import Quaternion
X12_END = 450
X12_KIT = dict(board=(-5.30, 0.0), timber_x0=-7.30, raft_x0=-4.42)
X12_T = dict(stopa=(-2, 9, 30), stopa_set=10, post=(30, 11, 36), post_drop=12, anch=(52, 80), post_scr=(118, 136),
             long=((100, 136), (92, 128)), troj=(112, 6, 30), ends=((124, 158), (130, 164)),
             tr_slide=(166, 184), en_slide=(180, 198), join=(196, 216), drop=(214, 236), troj_scr=(236, 256),
             mocow=(234, 1.7, 24), mocow_drop=10, side_scr=(300, 322), raft=(288, 6.0, 28), raft_drop=12, up_scr=(370, 396))
X12_LIFT, X12_JOIN, X12_TROJ, X12_ENDS = 0.55, 0.80, 0.45, 0.45
X12_WP = [                                                      # one move; pre-final r1 (review_prefinal_r1.md) P0-1/P0-2/P1-5
    (1,   (-5.10, -1.30, 3.10), (-5.05, 0.25, 0.00), 25.0),     # hook: almost straight down on the board (Stopa / Trojak rows, Mocowanie grid, timber)
    (22,  (-5.30, -2.10, 3.40), (-4.90, 0.25, 0.05), 24.5),     # P0-2: slow drift first - the knolling reads >= 0.7 s
    (70,  (-7.00, -6.30, 5.40), (-1.30, 0.20, 0.20), 19.0),     # rise + pull back: kit lower left, all four footings in frame for the post landings
    (170, (-7.50, -7.60, 5.00), (-0.40, 0.20, 1.50), 21.0),     # high 3/4 from the left: frame assembles at 3.1 m, the kit lower left
    (300, (-6.20, -8.60, 4.60), (0.40, 0.30, 0.60), 21.5),      # orbit right through the hanger / rafter waves (height monotone)
    (450, (-2.12, -9.00, 4.60), (1.30, 0.40, -0.60), 24.0),     # 3/4 from ~12 deg above the roof: rafter rhythm + hangers read, lake behind
]


def _x12_q(R3):
    return R3.to_quaternion()


def x12_kit_rot(pid):
    """Rotation (3x3, world) applied about the part centre: final pose -> pose lying in the kit."""
    H = math.pi / 2
    if pid.startswith("POST"):
        return Matrix.Rotation(H, 3, "X")                                     # vertical -> along Y, lying
    if pid.startswith("BEAM_END") or pid.startswith("RAFTER"):
        R = Matrix.Rotation(H, 3, "Z")                                        # along X -> along Y
        if pid.startswith("RAFTER"):
            R = Matrix.Rotation(H, 3, "Y") @ R                                # on edge -> flat (95 mm face down)
        return R
    return Matrix.Identity(3)                                                 # beams along Y, connectors as mounted


def x12_world_box(o_list, M_extra=None, about=None):
    P = []
    for c in o_list:
        for b in c.bound_box:
            v = c.matrix_world @ Vector(b)
            if M_extra is not None:
                v = M_extra @ (v - about) + about
            P.append(list(v))
    P = np.array(P); return P.min(0), P.max(0)


X12_BLOCKS = []


def x12_kit_layout(objs, meshes):
    """-> {pid: (kit centre Vector, kit rotation 3x3)} : timber on stickers left of the board, rafters right of it,
    connectors on the board (Stopa row, Trojak row, Mocowanie grid)."""
    bx, by = X12_KIT["board"]; out = {}; top_board = 0.048; top_stick = 0.020
    def put(pid, x, y, z_bottom):
        R = x12_kit_rot(pid); lo, hi = x12_world_box(meshes[pid]); c0 = Vector(((lo + hi) / 2).tolist())
        lo2, hi2 = x12_world_box(meshes[pid], R, c0)
        out[pid] = (Vector((x, y, z_bottom + (c0.z - lo2[2]))), R, c0)
    xs = X12_KIT["timber_x0"]
    for k, pid in enumerate(("BEAM_LONG_L", "BEAM_LONG_R", "BEAM_END_A", "BEAM_END_B", "POST_C1", "POST_C4", "POST_C2", "POST_C3")):
        put(pid, xs + 0.125 * k, 0.0, top_stick)
    for i in range(11):
        put(f"RAFTER_{i}", X12_KIT["raft_x0"] + 0.118 * i, 0.0, top_stick)
    for k in range(4):
        put(f"STOPA_C{k+1}", bx - 0.42 + 0.28 * k, by + 1.82, top_board)
        put(f"TROJAK_C{k+1}", bx + (-0.30 if k % 2 == 0 else 0.30), by + (1.40 if k < 2 else 0.86), top_board)
    for n in range(22):                         # L hangers (nearer beam) in the two right columns, R in the two left ones:
        i, s = divmod(n, 2); pid = f"MOCOW_{'LR'[s]}_{i}"; r_ = i // 2; c_ = (i % 2) + (2 if s == 0 else 0)   # R flies over the lying L ones
        put(pid, bx - 0.42 + 0.28 * c_, by + 0.42 - 0.30 * r_, top_board)
    return out


def x12_offsets(f, pid):
    """X06-style offsets (after the flight) -> (dx, dy, dz)."""
    T = X12_T; e = _x16_e
    if pid.startswith("STOPA"):
        k = int(pid[-1]) - 1; a = T["stopa"][0] + T["stopa"][1] * k + T["stopa"][2]
        return (0.0, 0.0, 0.22 * (1 - e(f, (a, a + T["stopa_set"]))))
    if pid.startswith("POST"):
        k = ("POST_C1", "POST_C4", "POST_C2", "POST_C3").index(pid); a = T["post"][0] + T["post"][1] * k + T["post"][2]
        return (0.0, 0.0, 0.60 * (1 - e(f, (a, a + T["post_drop"]))))
    if pid.startswith("MOCOW"):
        i = int(pid.split("_")[2]); s = 0 if "_L_" in pid else 1; a = T["mocow"][0] + T["mocow"][1] * (2 * i + s) + T["mocow"][2]
        return (0.0, 0.0, 0.42 * (1 - e(f, (a, a + T["mocow_drop"]))))
    if pid.startswith("RAFTER"):
        i = int(pid.split("_")[1]); a = T["raft"][0] + T["raft"][1] * i + T["raft"][2]
        return (0.0, 0.0, 0.40 * (1 - e(f, (a, a + T["raft_drop"]))))
    lift = X12_LIFT * (1 - e(f, T["drop"])); join = X12_JOIN * (1 - e(f, T["join"]))
    R = {"BEAM_LONG_R", "TROJAK_C2", "TROJAK_C3", "BEAM_END_A", "BEAM_END_B"}
    d = [join if pid in R else 0.0, 0.0, lift]
    if pid.startswith("TROJAK"):
        sy = 1.0 if pid in ("TROJAK_C1", "TROJAK_C2") else -1.0
        d[1] -= sy * X12_TROJ * (1 - e(f, T["tr_slide"]))
    if pid.startswith("BEAM_END"):
        d[0] -= X12_ENDS * (1 - e(f, T["en_slide"]))
    return tuple(d)


def x12_flight_window(pid):
    T = X12_T
    if pid.startswith("STOPA"):
        k = int(pid[-1]) - 1; a = T["stopa"][0] + T["stopa"][1] * k; return a, a + T["stopa"][2], 0.55
    if pid.startswith("POST"):
        k = ("POST_C1", "POST_C4", "POST_C2", "POST_C3").index(pid); a = T["post"][0] + T["post"][1] * k; return a, a + T["post"][2], 1.0
    if pid == "BEAM_LONG_L": return T["long"][0] + (0.7,)
    if pid == "BEAM_LONG_R": return T["long"][1] + (1.1,)
    if pid.startswith("TROJAK"):
        k = int(pid[-1]) - 1; a = T["troj"][0] + T["troj"][1] * k; return a, a + T["troj"][2], 0.8
    if pid == "BEAM_END_A": return T["ends"][0] + (1.5,)
    if pid == "BEAM_END_B": return T["ends"][1] + (1.5,)
    if pid.startswith("MOCOW"):
        i = int(pid.split("_")[2]); s = 0 if "_L_" in pid else 1; a = T["mocow"][0] + T["mocow"][1] * (2 * i + s); return a, a + T["mocow"][2], 0.75 + 0.55 * s
    i = int(pid.split("_")[1]); a = T["raft"][0] + T["raft"][1] * i; return a, a + T["raft"][2], 2.1


X12_PHASE = {"RAFTER": (0.34, 1.0, 0.12, 0.48),       # lift off the pile, turn in the air, then travel already parallel to the others
             "MOCOW_R": (0.26, 1.0, 0.10, 0.85)}      # R hangers rise first and pass over the L ones


def x12_pose(pid, f, kit, M0):
    """World matrix of a part at (sub)frame f."""
    a, b, H = x12_flight_window(pid); kc, KR, c0 = kit[pid]
    d_end = Vector(x12_offsets(b, pid)); c1 = c0 + d_end
    if f <= a:
        return Matrix.Translation(kc) @ KR.to_4x4() @ Matrix.Translation(-c0) @ M0
    if f >= b:
        return Matrix.Translation(Vector(x12_offsets(f, pid))) @ M0
    t = (f - a) / float(b - a)
    sm = lambda u: u * u * (3 - 2 * u)
    h0, h1, r0, r1 = X12_PHASE.get(pid.split("_")[0] + ("_R" if pid.startswith("MOCOW_R") else ""), (0.12, 0.92, 0.10, 0.85))
    th = sm(max(0.0, min(1.0, (t - h0) / (h1 - h0))))                      # horizontal: after a vertical lift-off
    tv = sm(t)
    p = kc.lerp(c1, th); p.z = kc.z + (c1.z - kc.z) * tv + H * math.sin(math.pi * min(1.0, t / 0.92)) ** 1.2 * (1.0 if t < 0.92 else 0.0)
    p.z = max(p.z, kc.z + (c1.z - kc.z) * tv)
    tr = sm(max(0.0, min(1.0, (t - r0) / (r1 - r0))))
    if pid.startswith("RAFTER"):          # un-roll about the long axis first (still along Y), then yaw Y -> X: the rafter never tilts
        u = sm(max(0.0, min(1.0, (t - r0) / (0.45 * (r1 - r0))))); w = sm(max(0.0, min(1.0, (t - r0 - 0.40 * (r1 - r0)) / (0.60 * (r1 - r0)))))
        q = (Matrix.Rotation(math.radians(90) * (1 - u), 3, "Y") @ Matrix.Rotation(math.radians(90) * (1 - w), 3, "Z")).to_quaternion()
    else:
        q = KR.to_quaternion().slerp(Quaternion(), tr)
    return Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-c0) @ M0


def _x12_screw_window(L):
    T = X12_T; g = {"anch": [], "post": [], "troj": [], "side": [], "up": []}
    for i, fd in enumerate(L["fasteners"]):
        p = fd["part"]
        k = (("anch" if fd.get("kind") == "anchor" else "post") if p.startswith("STOPA")
             else ("troj" if p.startswith("TROJAK") else ("up" if fd["axis_to_timber"][2] > 0.5 else "side")))
        g[k].append(i)
    win = {}
    for k, ab in (("anch", T["anch"]), ("post", T["post_scr"]), ("troj", T["troj_scr"]), ("side", T["side_scr"]), ("up", T["up_scr"])):
        a, b = ab; ids = sorted(g[k]); dur = 6
        for j, i in enumerate(ids):
            s = a + dur + (b - a - dur) * (j / max(1, len(ids) - 1))
            win[i] = (s - dur, s, fd_axis(L, i))
    return win


def x12_animate(f0, f1):
    L = FL.load_json("layout.json"); objs = {}; meshes = {}
    for p in L["parts"]:
        o = bpy.data.objects[f"INST_{p['id']}"]; objs[p["id"]] = o; meshes[p["id"]] = list(o.children)
    for t in L["timber"]:
        o = bpy.data.objects[t["id"]]; objs[t["id"]] = o; meshes[t["id"]] = [o]
    bpy.context.view_layer.update()
    M0 = {k: o.matrix_world.copy() for k, o in objs.items()}
    kit = x12_kit_layout(objs, meshes)
    x12_trojak_blocks(kit)                                                    # before any key: matrix_world = final pose here
    swin = _x12_screw_window(L)
    scr = {i: bpy.data.objects[f"SCREW_{i:03d}"] for i in swin}
    S0 = {i: o.matrix_world.copy() for i, o in scr.items()}
    for i in swin:
        x06_alpha_material(scr[i])
    prevq = {}
    for o in objs.values():
        o.rotation_mode = "QUATERNION"
    for f in range(f0, f1 + 1):
        for k, o in objs.items():
            o.matrix_world = x12_pose(k, f, kit, M0[k])
            q = o.rotation_quaternion.copy()
            if k in prevq: q.make_compatible(prevq[k])
            o.rotation_quaternion = q; prevq[k] = q
            o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
        for i, o in scr.items():
            a, s, ax = swin[i]; vis = f >= a
            u = max(0.0, min(1.0, (f - a) / float(s - a)))
            ins = 0.16 * (1 - u) ** 2.4 if vis else 0.16
            o.matrix_world = Matrix.Translation(-ax * ins) @ S0[i]
            o.keyframe_insert("location", frame=f)
            o.hide_render = not vis; o.keyframe_insert("hide_render", frame=f)
            o.hide_viewport = not vis; o.keyframe_insert("hide_viewport", frame=f)
            x06_key_alpha(o, f, int(math.ceil(a)))
    return [o.name for o in objs.values()] + [o.name for o in scr.values()], kit


def x12_kit_props(kit):
    """Birch plywood board on three battens (connectors), square timber stickers (posts, beams, rafters)."""
    bx, by = X12_KIT["board"]
    ply = pbr("x12_ply", "plywood", scale=0.9, tint=srgb(242, 230, 206), val=3.8, sat=0.65, bump=0.3)      # P0-3: light birch, lighter than the pine
    stick = wood("x12_stick", PINE, seed=0.29, rough_side=0.8, checks=False, end_dust=False)
    rbox("x12_board", (1.30, 3.30, 0.018), (bx, by + 0.38, 0.039), ply, bevel=0.002)
    for k, y in enumerate((-1.10, 0.38, 1.86)):
        rbox(f"x12_batten{k}", (1.22, 0.07, 0.06), (bx, by + y, 0.0), stick, bevel=0.003)
    for k, y in enumerate((-2.55, -1.10, 0.0, 1.10, 2.55)):
        for nm, x0, x1 in (("t", X12_KIT["timber_x0"] - 0.10, X12_KIT["timber_x0"] + 0.125 * 7 + 0.10), ("r", X12_KIT["raft_x0"] - 0.10, X12_KIT["raft_x0"] + 0.118 * 10 + 0.10)):
            if nm == "r" and abs(y) > 1.6:
                continue
            if nm == "t" and abs(y) > 1.6:
                x1 = X12_KIT["timber_x0"] + 0.125 + 0.10                      # only the two long beams reach these stickers
            rbox(f"x12_st{nm}{k}", (x1 - x0, 0.05, 0.05), ((x0 + x1) / 2, y, -0.005), stick, bevel=0.003)
    return ply


def x12_trojak_blocks(kit):
    """Two small oak blocks under the horizontal arms of every Trojak standing on the board (sleeve + 2 blocks)."""
    blk = wood("x12_blk", OAK, seed=0.71, rough_side=0.6, heart_r=0.0, checks=False, end_dust=False)
    bpy.context.view_layer.update()
    for k in range(4):
        pid = f"TROJAK_C{k+1}"; o = bpy.data.objects[f"INST_{pid}"]
        kc, R, c0 = kit[pid]
        V = np.array([list(c.matrix_world @ v.co) for c in o.children for v in c.data.vertices])
        V = V + np.array(list(kc - c0)); lo, hi = V.min(0), V.max(0)
        low = V[V[:, 2] < lo[2] + 0.01]; sx, sy = low[:, 0].mean(), low[:, 1].mean()          # sleeve mouth (lowest ring)
        arm_z = V[V[:, 2] > hi[2] - 0.11][:, 2].min()                                             # underside of the arms
        far_x = lo[0] if abs(lo[0] - sx) > abs(hi[0] - sx) else hi[0]; far_y = lo[1] if abs(lo[1] - sy) > abs(hi[1] - sy) else hi[1]
        h = arm_z - lo[2]
        for j, (bx_, by_) in enumerate(((far_x - math.copysign(0.07, far_x - sx), sy), (sx, far_y - math.copysign(0.07, far_y - sy)))):
            rbox(f"x12_tb{k}{j}", (0.06, 0.06, h), (bx_, by_, lo[2] + h / 2), blk, bevel=0.003)


def x12_lake():
    """Lake behind the plot: sandy shore strip, reeds tufts, calm water with fine ripples, far forest shore."""
    sand = pbr("x12_sand", "gravel_floor_02", scale=1.6, tint=srgb(228, 204, 160), val=1.45, sat=0.85, bump=0.5)
    rbox("x12_shore", (300, 3.4, 0.02), (0, 15.5, -0.075), sand, bevel=0)
    m = plain("x12_water", srgb(28, 40, 46), rough=0.04, spec=0.6); T = NT(m); b = T.b; b.inputs["IOR"].default_value = 1.33
    P = T.n("ShaderNodeNewGeometry").outputs["Position"]; n1 = T.noise(T.vmath("MULTIPLY", P, (1.0, 3.0, 1.0)).outputs[0], 1.4, 4.0, 0.6)
    bp = T.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12; bp.inputs["Distance"].default_value = 0.02; T.l(n1.outputs["Fac"], bp.inputs["Height"]); T.l(bp.outputs[0], b.inputs["Normal"])
    rbox("x12_lake", (500, 100, 0.02), (0, 66.0, -0.14), m, bevel=0)
    fm = plain("x12_farshore", srgb(40, 54, 36), rough=0.9, col_var=0.30, noise_scale=0.6, noise_bump=0.6)
    rbox("x12_farbank", (500, 40, 1.0), (0, 112.0, 0.2), fm, bevel=0)                       # far shore bank under the trees
    rr = np.random.default_rng(1212)
    try:                                                                                     # mixed forest: 3 loose rows, varied sizes
        fir = import_ph_model("fir_sapling_medium", loc=(0, 0, -300))
        tr = import_ph_model("island_tree_02", loc=(0, 0, -320))
        for c in range(15):                                                  # P1-4: clusters with gaps, strong size spread, two depths
            cx_, cy_ = -125 + 250 * (c + rr.uniform(-0.3, 0.3)) / 15, rr.uniform(96.0, 116.0)
            for k in range(int(rr.integers(2, 6))):
                instance(fir, (cx_ + rr.normal(0, 3.2), cy_ + rr.normal(0, 2.5), 0.5), rot=(0, 0, rr.uniform(0, 6.28)), scale=float(rr.uniform(0.7, 2.6)))
            for k in range(int(rr.integers(0, 3))):
                instance(tr, (cx_ + rr.normal(0, 4.0), cy_ + rr.uniform(2.0, 6.0), 0.5), rot=(0, 0, rr.uniform(0, 6.28)), scale=float(rr.uniform(1.3, 2.8)))
    except Exception as e:
        print("WARN far shore X12", e)
    jw = wood("x12_jetty", dict(early=srgb(128, 112, 92), late=srgb(98, 86, 72), knot=srgb(74, 64, 54), end_early=srgb(120, 106, 88), end_late=srgb(94, 82, 70), heart=srgb(255, 255, 255)),
              seed=0.52, rough_side=0.85, heart_r=0.0, checks=True, end_dust=False)
    jx, y0, y1 = 7.0, 14.6, 23.0
    for k in range(int((y1 - y0) / 0.16)):
        beam(f"x12_jp{k}", 1.4, (jx, y0 + 0.08 + 0.16 * k, 0.30), jw, rot=(0, math.radians(90), 0), w=0.14, h=0.032, r=0.003)
    for k in range(6):
        for sx in (-0.62, 0.62):
            beam(f"x12_jpost{k}{sx}", 1.2, (jx + sx, y0 + 0.5 + 1.75 * k, -0.30), jw, rot=(0, 0, 0), w=0.12, h=0.12, r=0.01)
        beam(f"x12_jbear{k}", 1.4, (jx, y0 + 0.5 + 1.75 * k, 0.22), jw, rot=(0, math.radians(90), 0), w=0.10, h=0.12, r=0.004)


def x12_cottage():
    """Small summer cottage of dark-stained vertical boards, white window frames, black tin roof (left, behind)."""
    bw = wood("x12_cot", dict(early=srgb(70, 54, 42), late=srgb(52, 40, 32), knot=srgb(40, 30, 24), end_early=srgb(66, 50, 40), end_late=srgb(50, 38, 30), heart=srgb(255, 255, 255)),
              seed=0.81, rough_side=0.7, heart_r=0.0, checks=False, end_dust=False)
    cx, cy, W, D, H = 17.5, 9.0, 6.4, 5.0, 2.7
    n = int(W / 0.14)
    for i in range(n):
        beam(f"x12_cf{i}", H, (cx - W / 2 + 0.07 + 0.14 * i, cy - D / 2, H / 2), bw, rot=(0, 0, 0), w=0.13, h=0.025, r=0.002)
    for side in (-1, 1):
        for i in range(int(D / 0.14)):
            beam(f"x12_cs{side}{i}", H, (cx + side * W / 2, cy - D / 2 + 0.07 + 0.14 * i, H / 2), bw, rot=(0, 0, 0), w=0.025, h=0.13, r=0.002)
    rbox("x12_ccore", (W - 0.1, D - 0.1, H), (cx, cy, H / 2), plain("x12_cdark", srgb(30, 26, 22), rough=0.9), bevel=0)
    wf = plain("x12_wframe", srgb(232, 230, 224), rough=0.5); gl = window_glass_mat()
    for k, x in enumerate((cx - 1.7, cx + 1.7)):
        for nm, sz, c in (("l", (0.07, 0.05, 1.2), (x - 0.55, cy - D / 2 - 0.03, 1.5)), ("r", (0.07, 0.05, 1.2), (x + 0.55, cy - D / 2 - 0.03, 1.5)),
                          ("b", (1.17, 0.05, 0.07), (x, cy - D / 2 - 0.03, 0.935)), ("t", (1.17, 0.05, 0.07), (x, cy - D / 2 - 0.03, 2.065)), ("m", (0.05, 0.05, 1.2), (x, cy - D / 2 - 0.03, 1.5))):
            rbox(f"x12_w{k}{nm}", sz, c, wf, bevel=0.004)
        g = rbox(f"x12_g{k}", (1.04, 0.01, 1.08), (x, cy - D / 2 - 0.015, 1.5), gl, bevel=0); g.visible_shadow = False
    door = plain("x12_door", srgb(176, 150, 112), rough=0.6)
    rbox("x12_door", (0.95, 0.05, 2.05), (cx, cy - D / 2 - 0.02, 1.03), door, bevel=0.005)
    roof = plain("x12_roof", srgb(34, 35, 37), rough=0.55, noise_bump=0.15, noise_scale=40)
    a = math.radians(32.0); half = W / 2 + 0.45
    for s in (-1, 1):
        L = half / math.cos(a)
        rbox(f"x12_roof{s}", (L, D + 0.8, 0.05), (cx + s * half / 2, cy, H + half * math.tan(a) / 2 + 0.03), roof, bevel=0.01, rot=(0, -s * a, 0))
    gab = plain("x12_gable", srgb(56, 44, 36), rough=0.8)
    hh = half * math.tan(a)
    me = bpy.data.meshes.new("x12_gable"); me.from_pydata([(cx - W / 2, cy - D / 2 - 0.02, H), (cx + W / 2, cy - D / 2 - 0.02, H), (cx, cy - D / 2 - 0.02, H + hh - 0.3)], [], [[0, 1, 2]]); me.update(); me.materials.append(gab)
    FL.link(bpy.data.objects.new("x12_gable", me), COL)
    deck = wood("x12_deck", dict(early=srgb(150, 124, 96), late=srgb(120, 98, 76), knot=srgb(92, 74, 58), end_early=srgb(140, 116, 90), end_late=srgb(112, 92, 72), heart=srgb(255, 255, 255)),
                seed=0.6, rough_side=0.7, heart_r=0.0, checks=False, end_dust=False)
    for i in range(10):
        beam(f"x12_cd{i}", W, (cx, cy - D / 2 - 0.12 - 0.13 * i, 0.12), deck, rot=(0, math.radians(90), 0), w=0.12, h=0.028, r=0.002)
    rbox("x12_step", (1.2, 0.30, 0.07), (cx, cy - D / 2 - 1.45, 0.035), deck, bevel=0.004)


def shot_X12():
    sn = day_sun(5.4, 19.0, 162.0, sky_strength=0.12, col=(255, 222, 186), hdri=1.0, clamp=2.0)      # golden late afternoon from the left-behind
    lm = varied_lawn("lawn_x12", (90.0, 90.4, -90.4, -90.0), dry=0.55); tame_bounce(lm)
    rbox("lawn", (600, 300, 0.02), (0, -136.0, -0.07), lm, bevel=0)           # ends at the shore (y 14)
    styled_pergola(0.43); pcm = powder_coat_macro()
    for o in bpy.data.collections["PERGOLA"].all_objects:
        if o.type == "MESH" and not o.name.startswith("SCREW"):
            for i in range(len(o.data.materials)):
                if o.data.materials[i] and "powder" in o.data.materials[i].name.lower(): o.data.materials[i] = pcm
    con = pbr("footing_x12", "concrete_floor_worn_001", scale=0.6, tint=srgb(214, 210, 202), val=2.6, sat=0.45, bump=0.8)
    for k, (x, y) in enumerate(((-1.70, -2.95), (1.70, -2.95), (1.70, 2.95), (-1.70, 2.95))):
        rbox(f"x12_foot{k}", (0.42, 0.42, 0.30), (x, y, -0.150), con, bevel=0.012)
    x12_lake()
    try:
        fir = import_ph_model("fir_sapling_medium", loc=(0, 0, -200))
        for k, (x, y, sc, r) in enumerate(((-14.0, 12.5, 1.25, 0.3), (-18.0, 4.0, 1.4, 2.1), (22.5, 13.5, 1.2, 4.0), (21.0, 3.5, 1.35, 1.1), (-22.0, -6.0, 1.5, 5.2), (21.0, -8.0, 1.45, 3.3))):
            instance(fir, (x, y, -0.10), rot=(0, 0, r), scale=sc)
    except Exception as e:
        print("WARN firs X12", e)
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -150))
        for k, (x, y, sc) in enumerate(((9.5, 13.4, 1.0), (-9.5, 13.0, 1.05))):
            instance(tr, (x, y, -0.12), rot=(0, 0, 1.3 + 2.1 * k), scale=sc)
    except Exception as e:
        print("WARN trees X12", e)
    sprig_hedge("x12_bg_l", (-26.0, -24.0), (-26.0, 13.5), height=3.4, depth=1.4, density=70, seed=1201)
    sprig_hedge("x12_bg_r", (24.0, -24.0), (24.0, 13.5), height=3.4, depth=1.4, density=70, seed=1202)
    T_ = (90.0, 90.4, -90.4, -90.0)
    lawn_blades_v(-9.5, 4.5, -11.0, -3.6, 3200.0, 1211, T_, daisies=1.2)
    lawn_blades_v(-9.5, 5.5, -3.6, 4.5, 2400.0, 1212, T_)
    lawn_blades_v(-9.5, 8.5, 4.5, 13.8, 900.0, 1213, T_)
    lawn_blades_v(4.5, 10.0, -6.0, 4.5, 800.0, 1214, T_)
    for k, (x, y, r) in enumerate(((2.6, -3.6, 0.34), (3.0, -3.1, 0.26))):       # low shrubs in the foreground (logo zone stays calm lawn)
        sprig_ball(f"x12_shrub{k}", (x, y, r * 0.55), r, density=380, flowers=None, seed=1230 + k, squash=0.7)
    S.frame_start, S.frame_end = 1, X12_END
    a_ = max(1, A.start - 2); b_ = min(X12_END, A.end + 2)
    names, kit = x12_animate(a_, b_); XLIN.update(names)
    x12_kit_props(kit)
    gf = area("x12_fill", (-8.0, -10.0, 4.0), (-2.0, 0.0, 1.0), 40, 4.0, srgb(236, 236, 240)); gf.visible_glossy = False      # P0-3: weaker, neutral fill (board was blue in shade)
    path = smooth_path(flight_path(X12_WP, X12_END, floor=0.25, sigma=14.0, ease_out=46, mono=True), 8.0)
    path, shifts = x12_shift_path(path)
    cam = baked_camera(path, fstop=7.1)
    for f, sh in enumerate(shifts, start=1):                                 # pre-final r2 P0-1: lens shift keeps the horizon, verticals straight
        cam.data.shift_y = sh; cam.data.keyframe_insert("shift_y", frame=f)
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.35


X12_SHIFT = dict(f0=300, tgt=(1.45, 0.40, 3.54), lens=22.0)


def x12_shift_path(path):
    """From f300 the aim point blends to a near-level target (tilt -27 -> -6 deg) and shift_y moves the frame so that the
    horizon line stays exactly where the tilted r4 camera had it: s = (y_h_r4 - y_h_new) / 1920, y_h = 960 + f_px * tan(pitch)."""
    out, sh = [], []
    T1 = Vector(X12_SHIFT["tgt"]); f0 = X12_SHIFT["f0"]
    def yh(loc, tgt, lens):
        d = tgt - loc; pitch = math.atan2(d.z, math.hypot(d.x, d.y))
        return 960.0 + (lens / 36.0 * 1920.0) * math.tan(pitch)
    for f, (loc, tgt, lens) in enumerate(path, start=1):
        if f <= f0:
            out.append((loc, tgt, lens)); sh.append(0.0); continue
        u = (f - f0) / float(X12_END - f0); w = u * u * (3 - 2 * u)
        t2 = tgt.lerp(T1, w); l2 = lens + (X12_SHIFT["lens"] - lens) * w
        out.append((loc, t2, l2)); sh.append((yh(loc, tgt, lens) - yh(loc, t2, l2)) / 1920.0)
    return out, sh


XSHOTS["X12"] = shot_X12; XEXPO["X12"] = 0.15; XBAKED.add("X12")


def x12_collisions(path_out):
    """QA tool (--tags OUT.json): every part during its flight (kit -> start pose) vs every other RIVON part / timber,
    exact triangle BVH overlap on every half frame (AABB prefilter). Insertions after the flight are the validated X06 moves."""
    import json as _j
    from mathutils.bvhtree import BVHTree
    L = FL.load_json("layout.json"); ids = [p["id"] for p in L["parts"]] + [t["id"] for t in L["timber"]]
    obj = {k: (bpy.data.objects.get(f"INST_{k}") or bpy.data.objects[k]) for k in ids}
    mesh = {k: ([c for c in o.children if c.type == "MESH"] if o.type == "EMPTY" else [o]) for k, o in obj.items()}
    dg = bpy.context.evaluated_depsgraph_get(); hits = []; checked = 0
    def tris(k):
        V, F = [], []
        for c in mesh[k]:
            e = c.evaluated_get(dg); me = e.to_mesh(); M = c.matrix_world; o0 = len(V)
            V += [M @ v.co for v in me.vertices]; me.calc_loop_triangles(); F += [[o0 + i for i in t.vertices] for t in me.loop_triangles]; e.to_mesh_clear()
        return V, F
    for f in [x / 2.0 for x in range(2, 2 * X12_END + 1)]:                  # every half frame (motion-blur subframes too)
        S.frame_set(int(f), subframe=f - int(f)); bpy.context.view_layer.update()
        fly = [k for k in ids if x12_flight_window(k)[0] < f < x12_flight_window(k)[1]]
        if not fly:
            continue
        geo = {}; box = {}
        for k in ids:
            V, F = tris(k); geo[k] = (V, F); P = np.array([list(v) for v in V]); box[k] = (P.min(0), P.max(0))
        for k in fly:
            for j in ids:
                if j == k or (j in fly and j < k):
                    continue
                (a0, a1), (b0, b1) = box[k], box[j]
                if np.any(a1 < b0 - 0.002) or np.any(b1 < a0 - 0.002):
                    continue
                checked += 1
                t1 = BVHTree.FromPolygons(*geo[k]); t2 = BVHTree.FromPolygons(*geo[j])
                ov = t1.overlap(t2)
                if ov:
                    hits.append({"frame": f, "a": k, "b": j, "tri_pairs": len(ov)})
        lowest = {k: box[k][0][2] for k in fly}
        for k, z in lowest.items():
            if z < -0.005 and not k.startswith("STOPA"):
                hits.append({"frame": f, "a": k, "b": "GROUND", "z": round(float(z), 3)})
    Path(path_out).write_text(_j.dumps({"checked_pairs": checked, "hits": hits}, indent=1))
    print("X12 collisions:", len(hits), "hits,", checked, "pairs checked")


XTAGS["X12"] = x12_collisions


# ======================================================================================================================
# X62 = RVN-0062 «Krokiew równo z belką» (Detail, voice): frosty winter morning. Macro inside the frame on the inner face of
# BEAM_LONG_L: rafter 5 comes down from above into Mocowanie belek 2 (MOCOW_L_5, exact STEP, screwed on the INNER face -
# owner rule) and seats; crane up over the top of the frame (rafters flush with the beams); pull back to the whole pergola.
# Every other part stays exactly per layout.json (0 collisions); rafter 5 drops vertically as in X06/X16 (validated).
# Set (new for the series): ground frost on the lawn, low sun through haze, thuja hedges, bare trees, larch fence.
X62_END = 480
X62_DROP = 0.55                     # rafter 5 start height above its seat
X62_SEAT = (-30.0, 95.0, 106.0)     # main fall u over (a, b) with (1-u)^2 (moving on f1, no velocity at the end); 3 mm settle to f106
X62_WP = [                          # hermite_path: arrival frames are exact (flight_path's speed floor raced through the macro)
    (1,   (-0.99, -0.43, 2.355), (-1.60, 0.00, 2.56), 50.0),     # hook: macro of the hanger, rafter end already falling into frame
    (75,  (-1.04, -0.40, 2.38), (-1.60, 0.00, 2.557), 51.5),
    (150, (-1.09, -0.37, 2.43), (-1.61, 0.02, 2.565), 54.0),    # slow push (lens) while v1 reads (seat f95); preview r1: y stays in -0.42..-0.28,
    (215, (-1.14, -0.28, 2.95), (-1.62, 0.45, 2.58), 40.0),     # pre-final r1 P1-2 (b): L5 stays in frame longer    # between rafter 4 (edge y -0.4575) and rafter 5 (-0.0225): f168 was inside rafter 4
    (320, (-1.30, -1.15, 2.98), (-1.64, 1.30, 2.60), 35.0),     # along the beam top: the row of hangers on the inner face
    (390, (-2.50, -6.60, 3.32), (0.35, 0.20, 0.70), 25.0),      # rising pull-back to the front-left (sun from the right/back)
    (445, (-2.96, -8.85, 3.40), (0.45, 0.20, 0.27), 24.0),      # r5 boards: f420 still cropped at the right -> land by ~f440 (logo f420 fades in)
    (480, (-3.00, -9.00, 3.40), (0.45, 0.20, 0.25), 24.0),      # proj: pergola x ~190-960, footings y 1190 (logo zone = frosty lawn)
]
XCYC["X62"] = dict(transparent_max_bounces=8)


def x62_level_shift(path):
    """pre-final r1 P0-2 / P1-1: f175-200 shift_y 0 -> -0.07 (captions 3-4 below the hangers); from f330 the aim blends to a
    near-level pitch (-5 deg: posts vertical) and shift_y moves the frame so the lowest footing edge lands at y 1190 by f420
    (logo zone y 1346-1490 stays lawn). Pinhole maths as AUTOMATION/tools/proj.py (sensor 36 mm = frame height)."""
    feet = [Vector((sx * 1.87, sy, -0.07)) for sx in (-1, 1) for sy in (-3.12, 2.78)]
    def y_of(loc, tgt, lens, p):
        fw = (tgt - loc).normalized(); r = fw.cross(Vector((0, 0, 1))).normalized(); u = r.cross(fw); d = p - loc
        return 960.0 - 960.0 * (d.dot(u) / d.dot(fw)) * lens / 18.0
    out, sh = [], []
    for f, (loc, tgt, lens) in enumerate(path, start=1):
        sB = -0.07 * _x16_e(f, (175, 200)) - 0.07 * _x16_e(f, (215, 245))      # r5: hangers of the row above the captions (<= y 1230)
        if f <= 330:
            out.append((loc, tgt, lens)); sh.append(sB); continue
        w = _x16_e(f, (330, 420))
        hz = math.hypot(tgt.x - loc.x, tgt.y - loc.y)
        lvl = Vector((tgt.x, tgt.y, loc.z + math.tan(math.radians(-5.0)) * hz))
        t2 = tgt.lerp(lvl, w)
        need = (1190.0 - max(y_of(loc, t2, lens, p) for p in feet)) / 1920.0
        out.append((loc, t2, lens)); sh.append(sB + (need - sB) * w)
    # final QA r1 P0: f337-371 the front footings are behind/level with the camera (depth <= 0) -> need explodes
    # (shift -0.14 -> -4.5). Replace that window by a smooth cubic from the f336 value to the f372 value.
    # final QA r2: cubic Hermite with the neighbours' slopes at both ends (no velocity kink at f372/373)
    a, b = 336, 372; s0, s1 = sh[a - 1], sh[b - 1]; m0 = sh[a - 1] - sh[a - 2]; m1 = sh[b] - sh[b - 1]; L_ = float(b - a)
    for f in range(a + 1, b):
        u = (f - a) / L_
        sh[f - 1] = (2 * u ** 3 - 3 * u * u + 1) * s0 + (u ** 3 - 2 * u * u + u) * L_ * m0 + (-2 * u ** 3 + 3 * u * u) * s1 + (u ** 3 - u * u) * L_ * m1
    return out, sh


def x62_rafter_dz(f):
    a, b, c = X62_SEAT
    u = max(0.0, min(1.0, (f - a) / (b - a)))
    return 0.003 * (1 - _x16_e(f, (b, c))) + (X62_DROP - 0.003) * (1 - u) ** 1.6       # pre-final r1 P2-3: ~2 mm/frame at the seat (a knock, not a soft set-down)


def x62_frost(m, amt=0.7, zlo=None, zhi=None, scale=40.0, col=(222, 228, 232), rough=0.55):
    """Hoar frost overlay: base colour -> pale blue-white by noise (and optionally by world height: frosted blade tips)."""
    T = NT(m); b = T.b
    bc = b.inputs["Base Color"]
    src = bc.links[0].from_socket if bc.links else tuple(bc.default_value)
    geo = T.n("ShaderNodeNewGeometry"); P = geo.outputs["Position"]
    nz = T.noise(P, scale, 3.0, 0.6)
    fac = T.maprange(nz.outputs["Fac"], 0.30, 0.62, amt * 0.55, amt)
    if zlo is not None:
        sp = T.n("ShaderNodeSeparateXYZ"); T.l(P, sp.inputs[0])
        fac = T.math("MULTIPLY", fac, T.maprange(sp.outputs[2], zlo, zhi, 0.25, 1.0))
    T.l(T.mix(fac, src, srgb(*col)), bc)
    if not b.inputs["Roughness"].links:
        b.inputs["Roughness"].default_value = rough
    return m


def x62_haze(name, y, w, h, z0, dens, col=(232, 222, 210), strength=1.0):
    """Morning haze card (vertical plane facing -Y): emission + transparency, denser near the ground."""
    m, T = new_mat(name); N = T.N; out = N["Material Output"]
    tc = T.n("ShaderNodeTexCoord"); sp = T.n("ShaderNodeSeparateXYZ"); T.l(tc.outputs["Generated"], sp.inputs[0])
    nz = T.noise(tc.outputs["Object"], 0.08, 2.0, 0.5)
    a = T.math("MULTIPLY", T.maprange(sp.outputs[2], 0.0, 1.0, dens, 0.0, "SMOOTHSTEP"), T.maprange(nz.outputs["Fac"], 0.3, 0.7, 0.7, 1.15))
    em = T.n("ShaderNodeEmission"); em.inputs["Color"].default_value = srgb(*col) + (1,); em.inputs["Strength"].default_value = strength
    tr = T.n("ShaderNodeBsdfTransparent"); mx = T.n("ShaderNodeMixShader")
    T.l(a, mx.inputs[0]); T.l(tr.outputs[0], mx.inputs[1]); T.l(em.outputs[0], mx.inputs[2]); T.l(mx.outputs[0], out.inputs["Surface"])
    for n_ in list(N):
        if n_.type == "BSDF_PRINCIPLED": N.remove(n_)
    o = rbox(name, (w, 0.001, h), (0.0, y, z0 + h / 2), m, bevel=0)
    o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    return o


def x62_frost_sprigs():
    """Thuja-like dark conifer hedge colour + rime on the sprigs (shared sprig material)."""
    coll = sprig_lib(); m = coll.objects[0].data.materials[0]; T = NT(m); b = T.b
    src = b.inputs["Base Color"].links[0].from_socket
    dk = T.mix(1.0, src, srgb(120, 150, 128), "MULTIPLY")
    geo = T.n("ShaderNodeNewGeometry"); sp = T.n("ShaderNodeSeparateXYZ"); T.l(geo.outputs["Normal"], sp.inputs[0])
    nz = T.noise(geo.outputs["Position"], 30.0, 3.0, 0.6)
    fac = T.math("MULTIPLY", T.maprange(sp.outputs[2], 0.1, 0.8, 0.0, 0.55), T.maprange(nz.outputs["Fac"], 0.35, 0.65, 0.4, 1.0))
    T.l(T.mix(fac, dk, srgb(206, 214, 218)), b.inputs["Base Color"])


def x62_animate(f0, f1):
    L = FL.load_json("layout.json")
    o = bpy.data.objects["RAFTER_5"]; M0 = o.matrix_world.copy()
    for i, fd in enumerate(L["fasteners"]):                       # the rafter is just placed: its two up-screws are not in yet
        if fd["part"] in ("MOCOW_L_5", "MOCOW_R_5") and fd["axis_to_timber"][2] > 0.5:
            s = bpy.data.objects.get(f"SCREW_{i:03d}")
            if s: s.hide_render = True; s.hide_viewport = True
    for f in range(f0, f1 + 1):
        o.matrix_world = Matrix.Translation(Vector((0.0, 0.0, x62_rafter_dz(f)))) @ M0
        o.keyframe_insert("location", frame=f)
    return [o]


def shot_X62():
    day_sun(5.8, 12.0, 8.0, sky_strength=0.10, col=(255, 210, 168), hdri=1.0, clamp=2.0)      # low winter sun from the right (open side: no hedge there)
    lm = varied_lawn("lawn_x62", (90.0, 90.4, -90.4, -90.0), dry=0.25); tame_bounce(lm); x62_frost(lm, 0.60, scale=6.0, col=(226, 230, 228))
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), lm, bevel=0)
    styled_pergola(0.52)
    x16_footings()
    for o in bpy.data.objects:
        if o.name.startswith("x16_foot"):
            for ms in o.material_slots: x62_frost(ms.material.copy() if False else ms.material, 0.25, scale=30.0)
            break
    T_ = (90.0, 90.4, -90.4, -90.0)
    for k, (a0, a1, b0, b1, d) in enumerate(((-6.0, 7.0, -12.0, -3.4, 2600.0), (-6.0, 7.0, -3.4, 4.0, 4500.0), (-7.0, 8.0, 4.0, 9.0, 700.0))):
        ob = lawn_blades_v(a0, a1, b0, b1, d, 6200 + k, T_)
        for m in ob.data.materials: x62_frost(m, 0.85, zlo=-0.06, zhi=-0.01, scale=60.0, col=(230, 234, 232))
    x62_frost_sprigs()
    sprig_hedge("x62_thuja_b", (-10.0, 9.5), (12.0, 9.5), height=2.6, depth=0.9, density=130, seed=6201)
    sprig_hedge("x62_thuja_l", (-9.0, -12.0), (-9.0, 9.0), height=2.4, depth=0.9, density=130, seed=6202)
    plank_fence("x62_fence_b", (-8.0, 8.6), (6.0, 8.6), h=1.4, seed=62)
    bp = wood("x62_bench", PINE, seed=0.29, rough_side=0.6, checks=True, end_dust=False); x62_frost(bp, 0.18, scale=80.0)
    beam("x62_bench_top", 1.6, (0.9, 1.4, 0.45), bp, rot=(math.radians(90), 0, 0), w=0.36, h=0.08, r=0.006)
    for sy in (-1, 1):
        beam(f"x62_bench_leg{sy}", 0.42, (0.9, 1.4 + sy * 0.55, 0.20), bp, rot=(0, 0, 0), w=0.28, h=0.10, r=0.005)
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -150))
        x02_bare_trees(tr, [(-11.0, 4.0, 1.3, 0.4), (-12.5, 14.0, 1.6, 1.9), (-4.0, 15.0, 2.2, 3.1), (3.5, 16.5, 2.6, 0.8), (10.5, 14.5, 2.2, 2.4),
                            (14.0, 3.0, 1.6, 4.0), (16.0, -7.0, 1.5, 5.2), (-14.0, -8.0, 1.4, 2.2), (0.0, 26.0, 2.4, 1.1), (-9.0, 27.0, 2.6, 3.9), (12.0, 27.0, 2.5, 0.2),
                            (-16.0, 20.0, 2.3, 4.6), (-21.0, 8.0, 2.0, 1.4), (-19.0, -4.0, 1.8, 2.9), (6.0, 32.0, 2.8, 5.5), (-4.0, 36.0, 3.0, 0.9), (18.0, 22.0, 2.4, 3.3)])
        rr = np.random.default_rng(6262); ring = []                  # boards r4: empty frosty field beyond the hedges -> two rings of bare trees
        for k in range(46):
            a_ = 2 * math.pi * (k + rr.uniform(-0.35, 0.35)) / 46; r_ = rr.uniform(24.0, 34.0) if k % 2 else rr.uniform(36.0, 48.0)
            ring.append((r_ * math.cos(a_), r_ * math.sin(a_), rr.uniform(1.2, 3.0), rr.uniform(0, 6.28)))
        x02_bare_trees(tr, [q for k, q in enumerate(ring) if k % 2 or k % 4 == 0])            # P2-1: fewer clones, wider scale range
        fir = import_ph_model("fir_sapling_medium", loc=(0, 0, -200))
        for k, (x, y, sc) in enumerate(((-20.0, 24.0, 1.1), (-6.0, 30.0, 1.25), (9.0, 29.0, 1.15), (24.0, 18.0, 1.2), (-27.0, 9.0, 1.1), (20.0, -14.0, 1.05), (-24.0, -12.0, 1.15))):
            instance(fir, (x, y, -0.12), rot=(0, 0, 1.3 * k), scale=sc)
        for k in range(34):                                          # preview r1: pale flat field between the trees -> far fir belt (52-70 m)
            a_ = 2 * math.pi * (k + rr.uniform(-0.3, 0.3)) / 34; r_ = rr.uniform(52.0, 70.0)
            instance(fir, (r_ * math.cos(a_), r_ * math.sin(a_), -0.12), rot=(0, 0, rr.uniform(0, 6.28)), scale=rr.uniform(1.3, 1.8))
    except Exception as e:
        print("WARN trees X62", e)
    gl = area("x62_mocow_glint", (-1.10, -0.95, 3.05), (-1.60, 0.0, 2.56), 6.0, 0.6, srgb(236, 240, 250), size_y=0.4)
    rc = bpy.data.collections.new("x62_glint_receivers")
    for c in bpy.data.objects["INST_MOCOW_L_5"].children_recursive:
        if c.type == "MESH": rc.objects.link(c)
    gl.light_linking.receiver_collection = rc
    gf = area("x62_fill", (-4.0, -9.0, 4.0), (0.0, 0.0, 1.5), 35, 4.0, srgb(226, 228, 232)); gf.visible_glossy = False      # P0-3: warmer, weaker
    gi = area("x62_mocow_in", (-1.05, -0.50, 2.30), (-1.58, 0.0, 2.55), 2.5, 0.35, srgb(236, 238, 244))      # P2-4: inside of the hanger channel not a black hole
    gi.light_linking.receiver_collection = rc
    for k, (y, d, st) in enumerate(((26.0, 0.30, 1.0), (44.0, 0.60, 1.05))):                                   # P0-1: haze hides the flat field between the trees
        x62_haze(f"x62_haze{k}", y, 140.0, 16.0, -0.2, d, col=(226, 224, 220), strength=st)
    S.frame_start, S.frame_end = 1, X62_END
    a_ = max(1, A.start - 2); b_ = min(X62_END, A.end + 2)
    XLIN.update(o.name for o in x62_animate(a_, b_))
    path, shifts = x62_level_shift(smooth_path(hermite_path(X62_WP, X62_END), 6.0))
    baked_camera(path, fstop=4.0)
    cam = S.camera
    for f, sv in enumerate(shifts, start=1):
        cam.data.shift_y = sv; cam.data.keyframe_insert("shift_y", frame=f)
    for f, fs in ((1, 4.0), (150, 4.5), (160, 8.0), (200, 8.0), (215, 5.6), (320, 6.3), (400, 7.0), (480, 7.0)):     # P1-2: f/8 while rafter 5 passes the lens
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.35


XSHOTS["X62"] = shot_X62; XEXPO["X62"] = 0.15; XBAKED.add("X62")


# ======================================================================================================================
# X63 = RVN-0063 «Cała belka, razem z końcami» (Akademia, voice): a covered timber yard, an open galvanised dip bath.
# A planed beam hangs on two textile slings (they leave the top of the frame), goes down into the preservative - the end
# grain goes under too - stays submerged, comes back up wet: macro of the wet end grain (gloss soaks in faster than on the
# side faces), drops fall back into the bath; pull back to the yard. No RIVON steel in this film (nothing black).
# Every moving thing is keyed on each integer frame in A.start-2..A.end+2 (farm: one process per frame).
X63_END = 510
X63_SURF = 0.54                     # liquid surface z (pre-final r1 P1-3: the bath reads full in the end shot)
X63_HALF = 1.50                     # beam 3.0 m along x, ends at +-1.5
X63_W = 0.094
X63_WP = [
    (1,   (2.50, -0.78, 1.22), (1.28, 0.00, 0.50), 30.0),     # hook: above the bath end looking down at the surface, beam already going down
    (110, (2.32, -0.64, 1.08), (1.36, 0.00, 0.47), 34.0),     #   push in while the end goes under the surface
    (160, (2.26, -0.60, 1.04), (1.40, 0.00, 0.48), 35.0),
    (255, (1.98, -0.36, 0.95), (1.50, 0.00, 0.92), 55.0),     # beam comes up (target follows the beam, x63_follow): macro of the wet end grain
    (305, (1.94, -0.31, 0.95), (1.50, 0.00, 0.925), 59.0),    #   slow push, drops off the lower arris (no overshoot: evenly spaced keys)
    (355, (1.92, -0.29, 0.955), (1.50, 0.00, 0.925), 62.0),
    (390, (2.15, -0.75, 1.05), (1.25, 0.05, 0.90), 48.0),     # pull back to the yard
    (440, (2.85, -2.75, 2.05), (0.30, 0.15, 0.50), 29.0),     # 26.12 pm: crane up - the liquid in the bath must read in the end shot (P1-3)
    (510, (3.00, -3.40, 2.70), (0.20, 0.20, 0.30), 28.0),      #   high 3/4: liquid band >= 55 px, bath bottom >= 100 px above the logo
]


def x63_beam_z(f):
    """beam centre z: down into the bath (moving on f1), submerged, up, hangs dripping."""
    u = max(0.0, min(1.0, (f + 19.0) / 185.0)); down = 0.20 + 0.88 * (1 - u) ** 1.7       # end face goes under ~f56-75 ("razem z końcami")
    up = _x16_e(f, (156.0, 224.0))      # P1-2: comes up earlier (end face out on «Czoło»)
    return down + (0.93 - 0.20) * up + 0.002 * math.sin(f * 0.11) * _x16_e(f, (224.0, 274.0))


def x63_emerge():
    """first frame the beam bottom is above the surface (end face fully out)"""
    for f10 in range(1560, 3000):
        f = f10 / 10.0
        if x63_beam_z(f) - X63_W / 2 > X63_SURF + 0.002: return f
    return 300.0


def x63_wet_mat(m):
    """Wet overlay on the hero beam: darker + glossier; end grain (object |N.z|) and side faces have their own
    wetness/gloss values (Value nodes 'wet_end', 'wet_side', 'gl_end', 'gl_side', keyed per frame)."""
    T = NT(m); b = T.b
    vals = {}
    for k in ("wet_end", "wet_side", "gl_end", "gl_side", "wline"):
        v = T.n("ShaderNodeValue"); v.name = v.label = k; v.outputs[0].default_value = 0.0; vals[k] = v
    geo = T.n("ShaderNodeNewGeometry"); sn = T.n("ShaderNodeSeparateXYZ"); T.l(geo.outputs["Normal"], sn.inputs[0])
    isend = T.math("MINIMUM", T.math("MAXIMUM", T.maprange(T.math("ABSOLUTE", sn.outputs[0]), 0.6, 0.9, 0.0, 1.0), 0.0), 1.0)       # hero beam lies along world X: end faces = |N.x|
    wet = T.math("ADD", T.math("MULTIPLY", isend, vals["wet_end"].outputs[0]), T.math("MULTIPLY", T.math("SUBTRACT", 1.0, isend), vals["wet_side"].outputs[0]))
    pz0 = T.n("ShaderNodeSeparateXYZ"); T.l(T.n("ShaderNodeNewGeometry").outputs["Position"], pz0.inputs[0])
    oz0 = T.n("ShaderNodeSeparateXYZ"); T.l(T.n("ShaderNodeObjectInfo").outputs["Location"], oz0.inputs[0])
    hloc = T.math("SUBTRACT", pz0.outputs[2], oz0.outputs[2])                                 # height above the beam axis
    wmask = T.maprange(T.math("SUBTRACT", vals["wline"].outputs[0], hloc), -0.002, 0.004, 0.0, 1.0)   # QA r1 P0-1: wet only below the deepest waterline so far
    wet = T.math("MULTIPLY", wet, wmask)
    below = T.maprange(T.math("SUBTRACT", X63_SURF, pz0.outputs[2]), 0.06, 0.20, 0.0, 1.0, "SMOOTHSTEP")   # QA r2 P0-1: by depth, no step at the surface
    gl = T.math("ADD", T.math("MULTIPLY", isend, vals["gl_end"].outputs[0]), T.math("MULTIPLY", T.math("SUBTRACT", 1.0, isend), vals["gl_side"].outputs[0]))
    bc = b.inputs["Base Color"]; src = bc.links[0].from_socket
    dk = T.mix(T.math("MULTIPLY", T.math("MULTIPLY", wet, T.math("SUBTRACT", 0.97, T.math("MULTIPLY", isend, 0.29))), T.math("SUBTRACT", 1.0, T.math("MULTIPLY", below, 0.85))), src, srgb(58, 42, 30), "MULTIPLY")   # QA r1: sides darker above, lighter under the liquid (P1-1/P1-2)   # 26.12 pm: end grain dark but rings still read       # wet = darker, not more orange (P0-1: darker sides)
    if b.inputs["Normal"].links:                                                          # P0-1: fine pores on the end grain (|N.x| mask)
        nb = b.inputs["Normal"].links[0].from_socket; pz = T.noise(T.n("ShaderNodeNewGeometry").outputs["Position"], 2600.0, 2.0, 0.5)
        bp2 = T.n("ShaderNodeBump"); bp2.inputs["Distance"].default_value = 0.0002; T.l(pz.outputs["Fac"], bp2.inputs["Height"])
        T.l(T.math("MULTIPLY", isend, 0.35), bp2.inputs["Strength"]); T.l(nb, bp2.inputs["Normal"]); T.l(bp2.outputs[0], b.inputs["Normal"])
    T.l(dk, bc)
    T.l(T.math("MULTIPLY", 0.45, T.math("SUBTRACT", 1.0, T.math("MULTIPLY", wet, 0.85))), b.inputs["Specular IOR Level"])   # QA r1 P1-2: the wet film takes over (sharp coat), no broad grazing sheen
    b.inputs["Coat IOR"].default_value = 1.40; b.inputs["Coat Roughness"].default_value = 0.10      # softer sheen (f250: hard white rectangle)
    fz = T.noise(T.n("ShaderNodeNewGeometry").outputs["Position"], 9.0, 3.0, 0.6)          # 26.12 pm: uneven wet film, not varnish
    film = T.maprange(fz.outputs["Fac"], 0.35, 0.65, 0.55, 1.0)
    pzs = T.n("ShaderNodeSeparateXYZ"); T.l(T.n("ShaderNodeNewGeometry").outputs["Position"], pzs.inputs[0])
    above = T.math("GREATER_THAN", pzs.outputs[2], X63_SURF + 0.001)                       # under the liquid the film is the liquid itself: no coat (grey ghost f91-193)
    T.l(T.math("MULTIPLY", T.math("MULTIPLY", T.math("MULTIPLY", gl, film), 0.78), above), b.inputs["Coat Weight"])
    return vals


def x63_liquid_mat():
    m, T = new_mat("x63_liquid"); b = T.b; N = T.N; out = N["Material Output"]
    b.inputs["Base Color"].default_value = (1, 1, 1, 1); b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.02; b.inputs["IOR"].default_value = 1.36
    va = T.n("ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value = srgb(228, 200, 150) + (1,); va.inputs["Density"].default_value = 1.6      # QA r2 P1-1 (3.0: beam under the liquid black); P1-1: light amber (full-res: 222,180,118 x5 read as red-brown "tea" = a colour claim)
    T.l(va.outputs[0], out.inputs["Volume"])
    geo = T.n("ShaderNodeNewGeometry"); amp = T.n("ShaderNodeValue"); amp.name = amp.label = "ripple"; amp.outputs[0].default_value = 0.15
    ph = T.n("ShaderNodeValue"); ph.name = ph.label = "phase"
    nz = T.noise(geo.outputs["Position"], 16.0, 3.0, 0.55, dim="4D"); T.l(ph.outputs[0], nz.inputs["W"])
    bp = T.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.002; T.l(nz.outputs["Fac"], bp.inputs["Height"]); T.l(amp.outputs[0], bp.inputs["Strength"])
    T.l(bp.outputs[0], b.inputs["Normal"])
    lp = T.n("ShaderNodeLightPath"); tr = T.n("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = srgb(250, 236, 206) + (1,)
    ms = T.n("ShaderNodeMixShader"); T.l(lp.outputs["Is Shadow Ray"], ms.inputs[0]); T.l(b.outputs[0], ms.inputs[1]); T.l(tr.outputs[0], ms.inputs[2])
    T.l(ms.outputs[0], out.inputs["Surface"])      # 26.12 pm: caustics off -> beam under the surface was unlit (grey ghost f91-193)
    return m, amp, ph


def x63_galv():
    m = plain("x63_galv", srgb(176, 181, 184), rough=0.36, metal=0.95, noise_bump=0.04, noise_scale=90.0, col_var=0.0)      # full-res f1: no dark "leopard" dots
    T = NT(m); b = T.b; P = T.n("ShaderNodeNewGeometry").outputs["Position"]
    vo = T.n("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 55.0; T.l(P, vo.inputs["Vector"])        # hot-dip spangle (subtle)
    T.l(T.maprange(vo.outputs["Distance"], 0.0, 0.6, 0.345, 0.365), b.inputs["Roughness"])      # full-res: spangle spots read as dark dots -> almost uniform
    return m


def x63_bath():
    g = x63_galv(); L, W, H, t = 4.0, 0.64, 0.56, 0.003
    zb = 0.06
    rbox("x63_bath_bot", (L, W, t), (0, 0, zb), g, bevel=0)
    for sy in (-1, 1): rbox(f"x63_bath_y{sy}", (L, t, H), (0, sy * W / 2, zb + H / 2), g, bevel=0)
    for sx in (-1, 1): rbox(f"x63_bath_x{sx}", (t, W, H), (sx * L / 2, 0, zb + H / 2), g, bevel=0)
    for sy in (-1, 1): beam(f"x63_rim_y{sy}", L + 0.04, (0, sy * (W / 2 + 0.012), zb + H), g, rot=(0, math.radians(90), 0), w=0.025, h=0.025, r=0.010)
    for sx in (-1, 1): beam(f"x63_rim_x{sx}", W + 0.05, (sx * (L / 2 + 0.012), 0, zb + H), g, rot=(math.radians(90), 0, 0), w=0.025, h=0.025, r=0.010)
    sl = wood("x63_sleeper", PINE, seed=0.71, rough_side=0.8, checks=True, end_dust=False)
    for x in (-1.5, -0.5, 0.5, 1.5): beam(f"x63_sleeper{x}", 0.90, (x, 0, 0.03), sl, rot=(math.radians(90), 0, 0), w=0.10, h=0.06, r=0.004)
    lm, amp, ph = x63_liquid_mat()
    rbox("x63_liquid", (L - 2 * t - 0.001, W - 2 * t - 0.001, X63_SURF - zb - t), (0, 0, zb + t / 2 + (X63_SURF - zb - t) / 2), lm, bevel=0)
    return amp, ph


def x63_slings():
    """Two green textile round slings: a U under the beam (moves with it) + two strands up out of frame (scaled per frame)."""
    sm = plain("x63_sling", srgb(58, 104, 62), rough=0.8, noise_bump=0.5, noise_scale=1400.0, col_var=0.12)
    parts = []
    hw = X63_W / 2 + 0.004
    for sx in (-0.92, 0.92):
        u = bpy.data.objects.new(f"x63_slU{sx}", None); FL.link(u, COL)
        rbox(f"x63_slB{sx}", (0.05, 2 * hw, 0.006), (sx, 0, -hw), sm, bevel=0.002).parent = u
        for sy in (-1, 1):
            st = rbox(f"x63_slS{sx}{sy}", (0.05, 0.006, 1.0), (sx, sy * hw, 0.5), sm, bevel=0.002); parts.append((st, sx, sy))
        parts.append((u, sx, 0))
    return parts


def x63_yard():
    con = pbr("x63_floor", "concrete_floor_worn_001", scale=1.2, tint=srgb(214, 210, 204), val=1.5, sat=0.5, bump=0.6)
    rbox("x63_floor", (14.0, 9.0, 0.10), (-1.0, 1.0, -0.05), con, bevel=0)
    bd = wood("x63_clad", dict(early=srgb(150, 118, 86), late=srgb(118, 90, 64), knot=srgb(80, 60, 42), end_early=srgb(140, 110, 80), end_late=srgb(112, 86, 60), heart=srgb(255, 255, 255)), seed=0.33, rough_side=0.75, heart_r=0.0, checks=False, end_dust=False)
    nb = int(14.0 / 0.14)
    for i in range(nb):                                                    # back wall: vertical boards with shadow gaps
        beam(f"x63_wb{i}", 3.3, (-8.0 + 0.14 * (i + 0.5), 4.2, 1.65), bd, rot=(0, 0, 0), w=0.132, h=0.022, r=0.002)
    for i in range(int(8.0 / 0.14)):                                       # right wall
        beam(f"x63_wr{i}", 3.3, (6.0, -3.6 + 0.14 * (i + 0.5), 1.65), bd, rot=(0, 0, math.radians(90)), w=0.132, h=0.022, r=0.002)
    post = wood("x63_post", PINE, seed=0.27, rough_side=0.6, checks=True, end_dust=False)
    for x in (-7.6, -3.8, 0.0, 3.8):                                       # open front/left side: timber posts of the shed
        beam(f"x63_post{x}", 3.3, (x, -3.4, 1.65), post, rot=(0, 0, 0), w=0.14, h=0.14, r=0.004)
    roof = plain("x63_roof", srgb(64, 56, 48), rough=0.85, noise_bump=0.6, noise_scale=40.0, col_var=0.25)
    rbox("x63_roof", (15.0, 9.4, 0.06), (-1.0, 0.6, 3.33), roof, bevel=0)
    for y in (-3.4, -1.2, 1.0, 3.2): beam(f"x63_purlin{y}", 14.6, (-1.0, y, 3.24), post, rot=(0, math.radians(90), 0), w=0.16, h=0.10, r=0.004)
    # timber stacks on stickers along the back wall (no steel)
    pine = wood("x63_stackpine", seed=0.52, checks=True); st = wood("x63_stick", PINE, seed=0.17, rough_side=0.8, checks=False)
    rr = np.random.default_rng(63)
    for s_, (cx, cy) in enumerate(((-2.6, 3.2), (1.2, 3.2), (4.4, 1.4))):
        rotz = 0.0 if s_ < 2 else math.radians(90)
        R = Matrix.Rotation(rotz, 3, "Z")
        if s_ == 1: continue                                            # 26.12 pm: no stack behind the hanging beam (same-colour silhouette)
        for lay in range(4):                          # P1-3: stack 1 low, the hanging beam does not sit on it
            z = 0.10 + lay * (0.094 + 0.025)
            for yy in (-1.2, 0.0, 1.2):
                v = R @ Vector((yy, 0, 0)); beam(f"x63_st{s_}_{lay}_{yy}", 1.0, (cx + v.x, cy + v.y, z - 0.0595), st, rot=(math.radians(90), 0, rotz), w=0.025, h=0.025, r=0.002)
            for i in range(8 - lay % 2):
                v = R @ Vector((rr.normal(0, 0.01), -0.42 + 0.12 * i, 0)); Lb = 3.0 + rr.uniform(-0.02, 0.02)
                beam(f"x63_b{s_}_{lay}_{i}", Lb, (cx + v.x, cy + v.y, z), pine, rot=(0, math.radians(90), rotz), w=0.094, h=0.094, r=0.002)
        for yy in (-1.2, 0.0, 1.2):
            v = R @ Vector((yy, 0, 0)); beam(f"x63_base{s_}{yy}", 1.0, (cx + v.x, cy + v.y, 0.03), st, rot=(math.radians(90), 0, rotz), w=0.10, h=0.06, r=0.003)
    try:                                                                   # yard props (wood only): crates, broom
        cr = import_ph_model("wooden_crate_01", loc=(0, 0, -50))
        for k, (x, y, rz) in enumerate(((3.2, 2.9, 0.3), (3.45, 2.35, 1.4), (-4.6, 3.3, 0.8))): instance(cr, (x, y, 0.0), rot=(0, 0, rz), scale=1.0)
        br = import_ph_model("wooden_broom", loc=(0, 0, -60)); instance(br, (5.7, 2.6, 0.0), rot=(0.0, -0.18, 1.6), scale=1.0)
    except Exception as e:
        print("WARN props X63", e)
    # outside (left, through the open side): lawn, hedge, trees
    lm = varied_lawn("lawn_x63", (90.0, 90.4, -90.4, -90.0), dry=0.35); tame_bounce(lm)
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.06), lm, bevel=0)
    sprig_hedge("x63_hedge", (-16.0, -12.0), (-16.0, 10.0), height=2.2, depth=0.9, density=110, seed=6301)
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -150))
        for k, (x, y, sc) in enumerate(((-20.0, -6.0, 1.6), (-22.0, 4.0, 1.9), (-19.0, 12.0, 1.5), (-12.0, -14.0, 1.4), (-26.0, -14.0, 2.0))):
            instance(tr, (x, y, -0.06), rot=(0, 0, 1.1 * k), scale=sc)
    except Exception as e:
        print("WARN trees X63", e)


def x63_animate(f0, f1, hero, vals, amp, ph, slings, drops):
    em = x63_emerge()
    H0 = hero.matrix_world.copy()
    for f in range(f0, f1 + 1):
        z = x63_beam_z(f)
        hero.location.z = z; hero.keyframe_insert("location", frame=f)
        for o, sx, sy in slings:
            if sy == 0:
                o.location.z = z; o.keyframe_insert("location", frame=f)
            else:
                top = 2.83; bot = z - X63_W / 2 - 0.004          # full-res f1: strand must reach the U under the beam
                o.location.z = (top + bot) / 2 - 0.5 * (top - bot) + 0.5 * (top - bot); o.location.z = (top + bot) / 2
                o.scale.z = (top - bot); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
        zmin = min(x63_beam_z(ff) for ff in range(1, f + 1))     # deepest the beam has been so far
        wl = X63_SURF - zmin + 0.003                              # waterline in beam-local height (meniscus 3 mm)
        vals["wline"].outputs[0].default_value = max(-0.2, min(0.2, wl))
        t = max(0.0, f - em)
        we = 1.0 if wl > -X63_W / 2 else 0.0
        vals["wet_end"].outputs[0].default_value = we
        vals["wet_side"].outputs[0].default_value = we * (1.0 - 0.10 * min(1.0, t / 300.0))
        vals["gl_end"].outputs[0].default_value = we * (1.0 - 0.85 * _x16_e(f, (262.0, 284.0)))   # pre-final P0-1: the end grain drinks its film on «chłonie»
        vals["gl_side"].outputs[0].default_value = we * (0.50 - 0.15 * _x16_e(f, (380.0, 470.0)))   # QA r1 P1-2  #   while the side faces stay glossy
        for v in vals.values(): v.outputs[0].keyframe_insert("default_value", frame=f)
        moving = abs(x63_beam_z(f + 1) - x63_beam_z(f - 1)) / 2.0
        near = abs(z - X63_W / 2 - X63_SURF) < 0.10 or (z + X63_W / 2 > X63_SURF - 0.02 and z - X63_W / 2 < X63_SURF)
        amp.outputs[0].default_value = 0.22 + (0.60 if near else 0.0) * min(1.0, moving / 0.004) + 0.10 * math.exp(-max(0.0, f - em) / 40.0) * (f > em)
        ph.outputs[0].default_value = f * 0.045
        amp.outputs[0].keyframe_insert("default_value", frame=f); ph.outputs[0].keyframe_insert("default_value", frame=f)
        for (o, x0, y0, t0) in drops:
            dt = f - t0
            if dt < -10 or f < em:
                o.hide_render = True
            else:
                zb = z - X63_W / 2
                if dt < 0:                       # drop grows on the lower arris of the end face
                    s = 0.35 + 0.65 * (1 + dt / 10.0); zz = zb - 0.0025 * s
                else:
                    s = 1.0; zz = zb - 0.0025 - 0.5 * 9.81 * (dt / 30.0) ** 2
                o.hide_render = zz < X63_SURF
                o.location = (x0, y0, zz); o.scale = (s, s, s * (1.0 + (0.6 if dt >= 0 else 0.2)))
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f); o.keyframe_insert("hide_render", frame=f)
    return em


def shot_X63():
    day_sun(5.5, 22.0, 235.0, sky_strength=0.12, col=(255, 230, 204), hdri=1.0, clamp=2.0)     # late-morning sun through the open front (from -x,-y)
    sk = area("x63_opening", (0.5, -4.6, 2.3), (0.8, 0.0, 0.5), 420, 6.0, srgb(226, 234, 248), size_y=2.4); sk.visible_glossy = True   # sky through the open front of the shed
    x63_yard()
    amp, ph = x63_bath()
    hero_m = wood("x63_hero", seed=0.44, checks=True, end_dust=False); vals = x63_wet_mat(hero_m)
    hero = beam("x63_hero", 2 * X63_HALF, (0.0, 0.0, 1.0), hero_m, rot=(0, math.radians(90), 0), w=X63_W, h=X63_W, r=0.002)
    slings = x63_slings()
    gv = x63_galv(); gr = plain("x63_trolley", srgb(92, 96, 98), rough=0.45, metal=0.8)      # full-res f510: slings hang from a crane rail, not from the roof
    for nm, sz, zc in (("tf", (8.0, 0.12, 0.012), 3.174), ("w", (8.0, 0.008, 0.16), 3.088), ("bf", (8.0, 0.12, 0.012), 3.002)):
        rbox(f"x63_rail_{nm}", sz, (0.0, 0.0, zc), gv, bevel=0.001)
    for sx in (-0.92, 0.92):
        rbox(f"x63_trol{sx}", (0.18, 0.16, 0.09), (sx, 0.0, 2.95), gr, bevel=0.006)
        rbox(f"x63_hook{sx}", (0.07, 0.05, 0.09), (sx, 0.0, 2.865), gr, bevel=0.006)
    dm = x63_liquid_mat()[0].copy(); dm.name = "x63_drop"
    for n_ in dm.node_tree.nodes:
        if n_.type == "VOLUME_ABSORPTION": n_.inputs["Density"].default_value = 420.0; n_.inputs["Color"].default_value = srgb(214, 150, 70) + (1,)   # P0-1: amber bead, not chrome
    rr = np.random.default_rng(631); drops = []
    em = x63_emerge()
    for k in range(16):
        side = k % 4
        x0 = X63_HALF - 0.004 - (0.0 if side else rr.uniform(0.0, 0.003)); y0 = rr.uniform(-0.035, 0.035)
        if side == 3: x0 = rr.uniform(0.9, 1.45)                           # some drops off the bottom face too
        t0 = em + 4 + 9 * k + rr.uniform(-3, 3)
        o = FL.sphere(f"x63_drop{k}", 0.0036, (x0, y0, 0.0), dm, COL, seg=12); drops.append((o, x0, y0, t0))
    S.frame_start, S.frame_end = 1, X63_END
    a_ = max(1, A.start - 2); b_ = min(X63_END, A.end + 2)
    x63_animate(a_, b_, hero, vals, amp, ph, slings, drops)
    XLIN.update(["x63_hero"] + [o.name for o, _, _ in slings] + [o.name for o, *_ in drops])
    gf = area("x63_fill", (-5.0, -2.0, 2.5), (0.5, 0.0, 0.6), 60, 4.0, srgb(232, 236, 244)); gf.visible_glossy = False
    sl_ = area("x63_skylight", (-0.2, 0.7, 3.1), (0.6, 0.2, 0.48), 240, 2.2, srgb(240, 244, 250), size_y=4.5); sl_.visible_glossy = False   # roof light strip (lighting only)
    sr_ = area("x63_sky_refl", (-5.38, 4.09, 3.1), (1.0, 0.17, 0.54), 100, 3.0, srgb(240, 244, 250), size_y=1.4)    # 26.12 pm: smaller glossy-only reflector:
    sr_.visible_diffuse = False; sr_.visible_transmission = False; sr_.visible_glossy = True                     #   liquid reads, the submerged beam is not hidden under a grey sheen
    ge = area("x63_end_glint", (2.30, 0.60, 0.88), (1.50, 0.0, 0.93), 2.5, 0.45, srgb(250, 246, 240), size_y=0.30)     # full-res f270: 70 W / 0.7 m washed the beam out white
    sgl = area("x63_side_glint", (0.15, -0.55, 0.95), (1.20, 0.0, 0.93), 2.0, 0.40, srgb(250, 246, 240), size_y=0.20)    # P0-1: wet sheen on the side face (mirror rule)
    for g_, e_ in ((ge, 2.2), (sgl, 2.0)):                     # 26.12 pm: reflection-only glints (diffuse/transmission off) -> can be bright without washing the wood
        g_.data.size, g_.data.size_y = g_.data.size * 0.6, g_.data.size_y * 0.6
        g_.data.energy = e_ * AREA_SCALE; g_.visible_diffuse = False; g_.visible_transmission = False; g_.visible_volume_scatter = False; g_.visible_glossy = True
    hrc = bpy.data.collections.new("x63_hero_recv"); hrc.objects.link(hero)
    hx = bpy.data.collections.new("x63_hero_excl"); hx.objects.link(hero)          # QA r1 P1-2: the bright open front mirrored in the wet sides made them read light/dry
    sk.light_linking.receiver_collection = hx
    try:
        hx.collection_objects[0].light_linking.link_state = "EXCLUDE"
    except Exception as e:
        print("WARN light link exclude", e)
    ge.light_linking.receiver_collection = hrc; sgl.light_linking.receiver_collection = hrc   # camera ray reflected on the end face (normal +x): the wet film reads as a glint
    path = smooth_path(hermite_path(X63_WP, X63_END), 6.0)
    for i, (l_, t_, ln) in enumerate(path):                      # x63_follow: aim height follows the rising beam f172-300
        f = i + 1; w = _x16_e(f, (156.0, 184.0)) * (1 - _x16_e(f, (300.0, 330.0)))
        t_.z = t_.z + (x63_beam_z(f) - t_.z) * w
    baked_camera(path, fstop=4.0)
    cam = S.camera
    for f in range(1, X63_END + 1):                                  # P1-4: >= 80 px between the bath/sleepers and the logo
        cam.data.shift_y = -0.025 * _x16_e(f, (430.0, 465.0)); cam.data.keyframe_insert("shift_y", frame=f)
    for f, fs in ((1, 4.5), (175, 5.0), (250, 4.0), (360, 4.0), (430, 6.3), (510, 6.3)):
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    S.render.use_motion_blur = False


XSHOTS["X63"] = shot_X63; XEXPO["X63"] = 0.55; XBAKED.add("X63")
XCYC["X63"] = dict(transparent_max_bounces=12, transmission_bounces=8, max_bounces=10, volume_bounces=1)


# ======================================================================================================================
# X64 = RVN-0064 «Pierwszy śnieg na pergoli» (Motion, no voice): the pergola after the first snowfall, low warm morning sun,
# blue shadows, light snow falling. Snow caps on every beam/rafter top and on the Trojak 3D top plates (built in numpy,
# deterministic), snow ground with soft drifts, snowy firs, bare birches, a house with a snowy roof and warm windows.
# Snowflakes: positions are a pure function of the frame (farm: one process per frame) -> built for F = A.start only.
X64_END = 450
X64_WP = [
    (1,   (-2.02, -3.58, 2.78), (-1.66, -2.97, 2.60), 50.0),    # macro: C1 Trojak (logo face) under its snow cap, flakes in the bokeh
    (60,  (-1.86, -3.62, 2.80), (-1.58, -2.96, 2.61), 50.0),    #   slow slide to the right along end beam A
    (120, (-1.62, -3.70, 2.86), (-1.40, -2.95, 2.62), 46.0),
    (200, (-1.10, -4.60, 3.35), (-1.00, -2.40, 2.45), 34.0),    # crane up/back: the white lines of the rafters
    (290, (-2.30, -5.60, 3.65), (-0.25, -0.50, 1.80), 26.0),
    (380, (-0.86, -7.25, 3.95), (0.45, 0.45, 1.20), 24.0),     # boards r3: frontal, slightly from the left: posts at the frame edges,
    (450, (-0.65, -7.47, 3.90), (0.50, 0.50, 1.15), 24.0),     #   house centred, logo zone = clean snow between C1 and C2    # boards r1: closer wide 3/4 - pergola fills the frame, less empty snow
]
X64_SNOW_Z = 0.022                    # snow ground level (2 cm over the footings)


def x64_snow_mat(name="x64_snow", sparkle=1.0):
    m, T = new_mat(name); b = T.b
    b.inputs["Base Color"].default_value = srgb(236, 240, 246) + (1,)
    b.inputs["Roughness"].default_value = 0.52
    try:
        b.inputs["Subsurface Weight"].default_value = 0.35; b.inputs["Subsurface Radius"].default_value = (0.9, 1.0, 1.15); b.inputs["Subsurface Scale"].default_value = 0.012
    except Exception:
        pass
    P = T.n("ShaderNodeNewGeometry").outputs["Position"]
    n0 = T.noise(P, 0.9, 3.0, 0.5); n1 = T.noise(P, 18.0, 4.0, 0.6); n2 = T.noise(P, 220.0, 2.0, 0.5)
    h = T.math("ADD", T.math("ADD", T.math("MULTIPLY", n0.outputs["Fac"], 6.0), T.math("MULTIPLY", n1.outputs["Fac"], 0.7)), T.math("MULTIPLY", n2.outputs["Fac"], 0.3))   # + wind ripples / soft drifts
    bp = T.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.004; bp.inputs["Strength"].default_value = 0.35
    T.l(h, bp.inputs["Height"]); T.l(bp.outputs[0], b.inputs["Normal"])
    if sparkle:                                                        # sparse crystal glints: tiny facets with low roughness
        vo = T.n("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 900.0; T.l(P, vo.inputs["Vector"])
        sp = T.maprange(vo.outputs["Distance"], 0.0, 0.06, 1.0, 0.0)
        sel = T.math("GREATER_THAN", T.noise(P, 1400.0, 1.0, 0.5).outputs["Fac"], 0.66)
        g = T.math("MULTIPLY", sp, sel)
        T.l(T.mixf(T.math("MULTIPLY", g, sparkle), 0.52, 0.05), b.inputs["Roughness"])
        b.inputs["Specular IOR Level"].default_value = 0.6
    return m


def x64_cap(name, x0, x1, y0, y1, z0, H, mat, axis="x", seed=0, ov=0.008, end_taper=(True, True)):
    """Snow cap on a horizontal top face [x0,x1]x[y0,y1] at z0: rounded cross-section (superellipse), slight overhang,
    height varies softly along the length, ends rounded. axis = the long direction."""
    rr = np.random.default_rng(seed)
    if axis == "x":
        L0, L1, W0, W1 = x0, x1, y0, y1
    else:
        L0, L1, W0, W1 = y0, y1, x0, x1
    W0 -= ov; W1 += ov; Wc = (W0 + W1) / 2; Wh = (W1 - W0) / 2
    nL = max(8, int((L1 - L0) / 0.012)); nW = 18
    s = np.linspace(0.0, 1.0, nL + 1); u = np.linspace(-1.0, 1.0, nW + 1)
    # soft variation along the length (sum of sines with random phases), 0.75..1.15
    var = 0.97 + sum(a * np.sin(2 * np.pi * (k * s * (L1 - L0) / 2.4 + rr.uniform(0, 1))) for k, a in ((1, 0.06), (2.3, 0.03), (11.0, 0.008)))   # boards r1: no regular humps
    lat = 0.10 * Wh * np.sin(2 * np.pi * (s * (L1 - L0) / 0.55 + rr.uniform(0, 1)))      # the crest wanders a little across
    tl = (L1 - L0)
    taper = np.ones_like(s)
    d0 = s * tl; d1 = (1 - s) * tl
    if end_taper[0]: taper = np.minimum(taper, np.clip(d0 / 0.035, 0, 1) ** 0.5)
    if end_taper[1]: taper = np.minimum(taper, np.clip(d1 / 0.035, 0, 1) ** 0.5)
    V = []; F = []
    for i, si in enumerate(s):
        Lp = L0 + si * tl
        for j, uj in enumerate(u):
            uu = np.clip(uj - lat[i] / Wh, -1, 1)
            prof = (1 - np.abs(uu) ** 2.6) ** (1 / 2.2)
            hz = H * var[i] * taper[i] * prof
            w = Wc + uj * Wh
            V.append((Lp, w, z0 + max(hz, 0.0)) if axis == "x" else (w, Lp, z0 + max(hz, 0.0)))
    nr = nW + 1
    for i in range(nL):
        for j in range(nW):
            a = i * nr + j; q = [a, a + 1, a + nr + 1, a + nr]
            F.append(q if axis == "x" else q[::-1])
    base = len(V)                                                    # flat bottom (closed solid)
    for i, si in enumerate(s):
        Lp = L0 + si * tl
        for w in (W0, W1):
            V.append((Lp, w, z0 - 0.0005) if axis == "x" else (w, Lp, z0 - 0.0005))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], F); me.update()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me); FL.link(o, COL)
    return o


def x64_snowify(m, amt=0.9, lo=0.25, hi=0.75, scale=14.0, col=(232, 236, 242)):
    """Snow on the upward faces of a material (normal.z mask x noise): firs, bark, fence, hedge."""
    T = NT(m); b = T.b
    bc = b.inputs["Base Color"]
    src = bc.links[0].from_socket if bc.links else tuple(bc.default_value)
    geo = T.n("ShaderNodeNewGeometry"); sp = T.n("ShaderNodeSeparateXYZ"); T.l(geo.outputs["Normal"], sp.inputs[0])
    nz = T.noise(geo.outputs["Position"], scale, 3.0, 0.6)
    fac = T.math("MULTIPLY", T.maprange(sp.outputs[2], lo, hi, 0.0, amt), T.maprange(nz.outputs["Fac"], 0.35, 0.6, 0.45, 1.0))
    T.l(T.mix(fac, src, srgb(*col)), bc)
    if not b.inputs["Roughness"].links:
        T.l(T.mixf(fac, b.inputs["Roughness"].default_value, 0.55), b.inputs["Roughness"])
    return m


def x64_pergola_snow():
    """One continuous snow blanket over every timber top and the Trojak 3D top plates: a 5 mm heightfield over the union of
    the top faces (no cut lines at the joints), rounded edges (distance to the edge), ~7 mm overhang that droops over the
    arris, soft lengthwise variation + fine grain. Deterministic (numpy, fixed seed)."""
    sm = x64_snow_mat("x64_snow_cap", sparkle=0.8)
    L = FL.load_json("layout.json"); c = 0.005
    X0, X1, Y0, Y1 = -1.80, 1.80, -3.05, 3.05
    nx, ny = int((X1 - X0) / c) + 1, int((Y1 - Y0) / c) + 1
    xs = X0 + c * np.arange(nx); ys = Y0 + c * np.arange(ny)
    XX, YY = np.meshgrid(xs, ys, indexing="ij")
    top = np.zeros((nx, ny), bool); base = np.full((nx, ny), 2.597); Hm = np.zeros((nx, ny))
    def rect(x0, x1, y0, y1):
        return (XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1)
    RECTS = []                                                             # QA r1 P0: exact outline from the union of the top-face rectangles
    PLATES = []
    for t in L["timber"]:
        if t["kind"] == "post": continue
        cc = [v / 1000.0 for v in t["centre_mm"]]; sz = [v / 1000.0 for v in t["size_mm"]]
        r = rect(cc[0] - sz[0] / 2, cc[0] + sz[0] / 2, cc[1] - sz[1] / 2, cc[1] + sz[1] / 2)
        top |= r; Hm[r] = np.maximum(Hm[r], 0.034 if t["kind"] == "rafter" else 0.046)
        RECTS.append((cc[0] - sz[0] / 2, cc[0] + sz[0] / 2, cc[1] - sz[1] / 2, cc[1] + sz[1] / 2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * 1.75, sy * 3.0
            for (ax, ay) in ((0.30, 0.10), (0.10, 0.30)):                # mask flush with the beam faces (the 3 mm plate walls would make a 1-cell step)
                x_a, x_b = cx - sx * (0.003 if ax < 0.2 else 0.0), cx - sx * (0.097 if ax < 0.2 else ax)
                y_a, y_b = cy - sy * (0.003 if ay < 0.2 else 0.0), cy - sy * (0.097 if ay < 0.2 else ay)
                r = rect(min(x_a, x_b), max(x_a, x_b), min(y_a, y_b), max(y_a, y_b))
                top |= r; base[r] = 2.600; Hm[r] = 0.0445                 # r2: ~same total height as the beam cap (no crease at the plate end)
                RECTS.append((max(min(x_a, x_b), -1.747), min(max(x_a, x_b), 1.747), max(min(y_a, y_b), -2.997), min(max(y_a, y_b), 2.997)))   # r3: clamp to the timber union (y +-3.000 made a 3 mm jog = crease)
                PLATES.append(RECTS[-1])
    def dil(m):
        o = m.copy(); o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]; return o
    def ero(m):
        o = m.copy(); o[1:] &= m[:-1]; o[:-1] &= m[1:]; o[:, 1:] &= m[:, :-1]; o[:, :-1] &= m[:, 1:]; o[0] = o[-1] = False; o[:, 0] = o[:, -1] = False; return o
    def dil8(m):
        o = dil(m); o[1:, 1:] |= m[:-1, :-1]; o[:-1, :-1] |= m[1:, 1:]; o[1:, :-1] |= m[:-1, 1:]; o[:-1, 1:] |= m[1:, :-1]; return o
    RA = np.array(RECTS)
    def sdf(px, py, rr_=0.006):                                            # signed distance to the union of (slightly rounded) rectangles (min of box SDFs)
        out_ = np.full(px.shape, 1e9)
        for (a0, a1, b0, b1) in RA:
            rho = min(rr_, (a1 - a0) / 2 - 0.003, (b1 - b0) / 2 - 0.003)          # r3: outline rho 6 mm (steel corner stays covered), profile rho 18 mm (no mitre crease)
            qx = np.abs(px - (a0 + a1) / 2) - ((a1 - a0) / 2 - rho); qy = np.abs(py - (b0 + b1) / 2) - ((b1 - b0) / 2 - rho)
            dd = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rho
            out_ = np.minimum(out_, dd)
        return out_
    OV = 0.008                                                             # overhang past the arris (exact offset curve, round at convex corners)
    SD = sdf(XX, YY)
    top = SD <= 0.0
    snow = SD < OV + 0.5 * c                                               # one cell band; its outer vertices are projected onto SD = OV below
    over = snow & ~top
    Hd = Hm.copy()                                                         # height reference spread into the overhang
    for _ in range(3):
        sh = np.maximum.reduce([np.roll(Hd, 1, 0), np.roll(Hd, -1, 0), np.roll(Hd, 1, 1), np.roll(Hd, -1, 1)]); Hd = np.where(Hd > 0, Hd, sh)
        bs = np.maximum.reduce([np.roll(base, 1, 0), np.roll(base, -1, 0), np.roll(base, 1, 1), np.roll(base, -1, 1)]); base = np.where(top, base, np.maximum(base, bs))
    def nblur(f, msk, r=6):                                                # normalised box blur inside the snow (no step at the Trojak/beam joint)
        w = msk.astype(float); a_ = f * w
        for ax in (0, 1):
            ca = np.cumsum(np.pad(a_, [(r + 1, r) if k == ax else (0, 0) for k in (0, 1)]), axis=ax)
            cw = np.cumsum(np.pad(w, [(r + 1, r) if k == ax else (0, 0) for k in (0, 1)]), axis=ax)
            sl_hi = [slice(None)] * 2; sl_lo = [slice(None)] * 2; sl_hi[ax] = slice(2 * r + 1, None); sl_lo[ax] = slice(0, -2 * r - 1)
            a_ = ca[tuple(sl_hi)] - ca[tuple(sl_lo)]; w = cw[tuple(sl_hi)] - cw[tuple(sl_lo)]
        return np.where(w > 0, a_ / np.maximum(w, 1e-9), f)
    base = nblur(base, snow, 18); Hd = nblur(Hd, snow, 18)               # r2: 3 mm plate step spread over ~180 mm (r=6 left a visible crease)
    PX, PY = XX.copy(), YY.copy()                                          # outline vertices -> exactly onto the offset curve SD = OV (no grid steps)
    band = snow & (SD > OV - 0.5 * c)
    for _ in range(3):
        bx, by = PX[band], PY[band]; e_ = 1e-4
        gx = (sdf(bx + e_, by) - sdf(bx - e_, by)) / (2 * e_); gy = (sdf(bx, by + e_) - sdf(bx, by - e_)) / (2 * e_)
        gn = np.maximum(np.hypot(gx, gy), 1e-6); dv = sdf(bx, by) - OV
        PX[band] = bx - dv * gx / gn ** 2; PY[band] = by - dv * gy / gn ** 2
    SDp = sdf(PX, PY)
    d = np.clip((OV - sdf(PX, PY, 0.018)) / c, 0, 8)                       # analytic depth from a rounder outline, in cells (soft corners)
    d = np.where(band, 0.0, d)
    R = 4.5                                                                # rounding radius in cells (~22 mm)
    u = np.clip(d / R, 0, 1); prof = np.sqrt(1 - (1 - u) ** 2)
    rr = np.random.default_rng(6404)
    def fbm(scale, oct_=3):
        acc = np.zeros((nx, ny)); amp = 1.0; tot = 0
        for o_ in range(oct_):
            kx, ky = rr.uniform(0.6, 1.4, 2) * scale * 2 ** o_; ph = rr.uniform(0, 6.28, 2)
            acc += amp * np.sin(XX * kx + ph[0]) * np.cos(YY * ky + ph[1]); tot += amp; amp *= 0.5
        return acc / tot
    var = 1.0 + 0.18 * fbm(1.6) + 0.07 * fbm(7.0)                            # QA r2 P2: less 'pipe insulation' - thickness varies +-20 %
    Z = base + Hd * prof * var + 0.0004 * fbm(110.0, 2)
    Z = Z - 0.005 * np.clip(SDp / OV, 0, 1)                                 # the overhang droops over the arris (smooth, by the exact distance)
    inpl = np.zeros_like(SDp, bool)                                        # r2: the thin edge must stay above the steel (plate top 2.600 + 3 mm sleeve walls)
    for (a0, a1, b0, b1) in PLATES:
        inpl |= (PX > a0 - 0.009) & (PX < a1 + 0.009) & (PY > b0 - 0.009) & (PY < b1 + 0.009)
    ip_ = inpl.copy()
    for _ in range(10): ip_ = dil(ip_)
    TB = 2.597 + 0.003 * np.clip(nblur(ip_.astype(float), snow, 10), 0, 1)   # smooth plate/beam floor (>= 2.600 over the whole plate, no step at its end)
    s_ = np.clip((SDp - 0.0072) / 0.004, 0, 1); s_ = s_ * s_ * (3 - 2 * s_)   # pre-final r1 P1-2: the whole lip stays above the steel (dark dot / notch at the C1 corner)
    Z = np.maximum(Z, TB + 0.0025 - 0.008 * s_)
    Z = np.where(snow, Z, base - 0.002)
    idx = -np.ones((nx, ny), int); vid = np.argwhere(snow); idx[snow] = np.arange(len(vid))
    V = np.stack([PX[snow], PY[snow], Z[snow]], 1)
    A_, B_, C_, D_ = snow[:-1, :-1], snow[1:, :-1], snow[1:, 1:], snow[:-1, 1:]
    q = A_ & B_ & C_ & D_
    ii, jj = np.nonzero(q)
    F = np.stack([idx[ii, jj], idx[ii + 1, jj], idx[ii + 1, jj + 1], idx[ii, jj + 1]], 1)
    cnt = A_.astype(int) + B_ + C_ + D_                                    # r3: staircase cells with 3 corners -> triangles (no holes after projecting the outline)
    TR = []
    for k_miss in range(4):
        m_ = [A_, B_, C_, D_]; sel = (cnt == 3) & ~m_[k_miss]
        ti, tj = np.nonzero(sel); cs = [(ti, tj), (ti + 1, tj), (ti + 1, tj + 1), (ti, tj + 1)]
        TR.append(np.stack([idx[a, b] for k, (a, b) in enumerate(cs) if k != k_miss], 1))
    TR = np.concatenate(TR, 0)
    me = bpy.data.meshes.new("x64_snow_top")
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    loops = np.concatenate([F.ravel(), TR.ravel()]).astype(np.int32); tot = np.concatenate([np.full(len(F), 4), np.full(len(TR), 3)]).astype(np.int32)
    me.loops.add(len(loops)); me.loops.foreach_set("vertex_index", loops)
    me.polygons.add(len(tot)); me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(tot)[:-1]]).astype(np.int32)); me.polygons.foreach_set("loop_total", tot)
    me.update(); me.validate()
    F = tot
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.materials.append(sm)
    o = bpy.data.objects.new("x64_snow_top", me); FL.link(o, COL)
    print("X64 snow top: verts", len(V), "faces", len(F))
    return o


def x64_ground_hf(mat):
    """QA r1 P1-1: real snow relief instead of a flat plane - a 4 cm heightfield (x -9..9, y -14..15.5): soft undulation,
    drifts against the hedge / back fence / house wall / shrubs, thinner snow under the pergola (shelter of the beams)
    and a softened line of footprints from the terrace door to the pergola. Edges fall to X64_SNOW_Z (outer plane)."""
    c = 0.04; X0, X1, Y0, Y1 = -9.0, 9.0, -14.0, 15.5
    nx, ny = int(round((X1 - X0) / c)) + 1, int(round((Y1 - Y0) / c)) + 1
    xs = X0 + c * np.arange(nx); ys = Y0 + c * np.arange(ny)
    XX, YY = np.meshgrid(xs, ys, indexing="ij")
    rr = np.random.default_rng(6420)
    def fbm(scale, oct_=3):
        acc = np.zeros_like(XX); amp = 1.0; tot = 0
        for o_ in range(oct_):
            kx, ky = rr.uniform(0.6, 1.4, 2) * scale * 2 ** o_; ph = rr.uniform(0, 6.28, 2); a_ = rr.uniform(0, 3.14)
            u_ = XX * math.cos(a_) + YY * math.sin(a_); v_ = -XX * math.sin(a_) + YY * math.cos(a_)
            acc += amp * np.sin(u_ * kx + ph[0]) * np.cos(v_ * ky + ph[1]); tot += amp; amp *= 0.5
        return acc / tot
    sm = lambda e0, e1, v: np.clip((v - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((v - e0) / (e1 - e0), 0, 1))
    h = 0.050 + 0.025 * fbm(0.35) + 0.028 * fbm(0.9) + 0.022 * np.abs(fbm(2.2, 2)) + 0.004 * fbm(6.0, 2)   # r3: 1-12 cm, wind ripples 0.5-1.5 m that the 12 deg sun rakes
    h = np.maximum(h, 0.012)
    h += 0.20 * np.exp(-np.maximum(XX + 8.0, 0) / 0.55) * (0.8 + 0.3 * fbm(0.9))       # drift along the left hedge
    h += 0.16 * np.exp(-np.maximum(15.2 - YY, 0) / 0.50) * (0.8 + 0.3 * fbm(0.8))      # back fence
    h += 0.07 * np.exp(-np.abs(YY - 5.55) / 0.30) * sm(-5.6, -4.6, XX) * sm(6.6, 5.6, XX)   # drip line under the eaves
    for (x, y, r) in ((2.9, 3.6, 0.5), (-3.1, 4.2, 0.55), (-4.4, -1.2, 0.6), (4.6, -2.8, 0.5), (-2.6, -5.6, 0.45), (3.4, 6.4, 0.6)):
        dd = np.hypot(XX - x, YY - y); h += 0.09 * np.exp(-((dd - r * 0.9) / 0.22) ** 2)
    pin = sm(2.35, 1.75, np.abs(XX)) * sm(3.65, 3.05, np.abs(YY))                    # under the pergola: thinner, beam shelter lines
    h = h * (1 - 0.55 * pin)
    for yb in (-2.95, 2.95):
        h -= 0.010 * pin * np.exp(-((YY - yb) / 0.12) ** 2)
    for (px, py) in ((-1.70, -2.95), (1.70, -2.95), (1.70, 2.95), (-1.70, 2.95)):     # nothing new buries the Stopa: flat to the base level near each post
        dd = np.maximum(np.abs(XX - px), np.abs(YY - py)); h *= sm(0.26, 0.55, dd)
    fp = np.zeros_like(XX)                                                             # footprints door -> pergola, softened by fresh snow
    def _trail_x(t):                                                       # r4: from the door straight to the left bay, along x ~ -1.25 under the pergola (clear of the logo zone), out to the left
        u = min(max(t / 0.15, 0.0), 1.0); u = u * u * (3 - 2 * u)
        return -1.25 + 1.5 * (1 - u) - 3.0 * max(0.0, t - 0.62) ** 1.3 + 0.06 * math.sin(9.0 * t)
    pts = [(_trail_x(t), 5.30 - t * 13.8) for t in np.linspace(0, 1, 22)]   # P1-3: foreground prints veer left, off the logo zone   # r3: door -> under the pergola -> out into the wide-shot foreground
    pts2 = [(-6.2 + 4.0 * t + 0.5 * math.sin(t * 2.6), -10.8 + 7.2 * t) for t in np.linspace(0, 1, 13)]   # second trail across the wide-shot foreground to C1
    for i, (x, y) in enumerate(pts + pts2):
        if i == len(pts): continue
        P_ = pts + pts2; nxt = P_[min(i + 1, len(P_) - 1)]; prv = P_[max(i - 1, 0)]
        tx, ty = nxt[0] - prv[0], nxt[1] - prv[1]; tl = math.hypot(tx, ty) or 1.0; tx, ty = tx / tl, ty / tl
        sd = 0.11 * (1 if i % 2 else -1); cx, cy = x - ty * sd, y + tx * sd
        u_ = (XX - cx) * tx + (YY - cy) * ty; v_ = -(XX - cx) * ty + (YY - cy) * tx
        fp = np.maximum(fp, np.exp(-(u_ / 0.13) ** 4 - (v_ / 0.055) ** 4))
    fp *= (1 - 0.4 * pin)
    h = h - 0.042 * fp                                                     # prints ~5 cm deep (fresh snow softened their walls)
    edge = sm(0.0, 1.2, np.minimum(np.minimum(XX - X0, X1 - XX), np.minimum(YY - Y0, Y1 - YY)))
    Z = X64_SNOW_Z - 0.031 + (h + 0.031) * edge                            # border meets the outer plane (top at SNOW_Z - 0.031)
    V = np.stack([XX.ravel(), YY.ravel(), Z.ravel()], 1)
    ii, jj = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij"); ii = ii.ravel(); jj = jj.ravel()
    idx = lambda i, j: i * ny + j
    F = np.stack([idx(ii, jj), idx(ii + 1, jj), idx(ii + 1, jj + 1), idx(ii, jj + 1)], 1)
    me = bpy.data.meshes.new("x64_ground_hf")
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(len(F) * 4); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", (np.arange(len(F)) * 4).astype(np.int32)); me.polygons.foreach_set("loop_total", np.full(len(F), 4, np.int32))
    me.update(); me.validate(); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.materials.append(mat)
    o = bpy.data.objects.new("x64_ground_hf", me); FL.link(o, COL)
    return o


def x64_gust(F):
    """Pre-final r1 P1-7 (event): a gust lifts powder snow off the front roof slope near the ridge and carries it to the
    right against the sky, f292-384 (gone before the logo at f390). Pure function of F (seeded): ~2500 soft emissive
    puffs, camera-facing, growing and thinning with age; no shadows."""
    if not (290 <= F <= 392):
        return None
    pm, T = new_mat("x64_powder"); b = T.b
    b.inputs["Base Color"].default_value = srgb(244, 246, 250) + (1,); b.inputs["Roughness"].default_value = 0.9
    fa = T.n("ShaderNodeAttribute"); fa.attribute_name = "fade"                 # soft puffs: alpha 1 at the centre -> 0 at the rim (no hard 'bubble' discs)
    T.l(T.math("MULTIPLY", T.math("POWER", fa.outputs["Fac"], 1.6), 0.30), b.inputs["Alpha"])
    b.inputs["Emission Color"].default_value = srgb(248, 250, 255) + (1,); b.inputs["Emission Strength"].default_value = 1.1
    rr = np.random.default_rng(6490); N = 3200
    t0 = 292 + 38 * rr.beta(2.0, 3.0, N)                                    # burst (overwritten below: the gust travels along the eave)
    L = rr.uniform(1.0, 1.75, N) * 30.0                                     # life in frames
    sl = 6.35 - 1.1 * rr.beta(1.2, 2.5, N); xs = rr.uniform(-4.6, 5.8, N)            # QA r2 R1: off the eave (visible edge), falls in front of the facade (below the UI zone)
    xs = -4.6 + 10.4 * rr.beta(1.6, 1.2, N)                                 # denser toward the right, ragged
    t0 = 290 + 22.0 * (xs + 4.6) / 10.4 + 26.0 * rr.beta(2.0, 3.0, N)       # gust runs left -> right along the eave
    gz = rr.uniform(0.25, 1.1, N)                                           # per-puff settling: a falling veil, not a stripe
    ca, sa = math.cos(math.radians(40)), math.sin(math.radians(40))
    p0 = np.stack([xs, 9.8 - sl * ca, 9.42 - sl * sa + 0.04], 1)           # on the snow of the front slope
    v0 = np.stack([rr.normal(1.0, 0.5, N), rr.normal(-1.0, 0.5, N), rr.normal(0.3, 0.45, N)], 1)
    ph = rr.uniform(0, 6.283, (N, 3)); fq = rr.uniform(0.6, 1.6, N)
    cl = smooth_path(hermite_path(X64_WP, X64_END), 6.0)[min(max(F, 1), X64_END) - 1][0]
    V, Fc = [], []
    for i in range(N):
        a = (F - t0[i]); 
        if a < 0 or a > L[i]: continue
        ts = a / 30.0; k = 1.6
        p = p0[i] + v0[i] * (1 - math.exp(-k * ts)) / k + np.array([0.7, -0.35, -0.15]) * ts + np.array([0, 0, -gz[i]]) * ts * ts   # drifts off the eave and settles down the facade
        p = p + 0.18 * ts * np.sin(ph[i] + 2 * np.pi * fq[i] * ts)
        u = a / L[i]; r = (0.05 + 0.16 * u) * min(1.0, (L[i] - a) / 12.0) * min(1.0, a / 4.0 + 0.2)
        if r < 0.004: continue
        nv = np.array([cl.x, cl.y, cl.z]) - p; nv /= np.linalg.norm(nv)
        e1 = np.cross(nv, [0.0, 0.0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(nv, e1)
        base = len(V); V.append(tuple(p))
        for kk in range(7):
            a6 = 2 * np.pi * kk / 7; V.append(tuple(p + r * (math.cos(a6) * e1 + math.sin(a6) * e2)))
        Fc += [(base, base + 1 + kk, base + 1 + (kk + 1) % 7) for kk in range(7)]
    if not Fc:
        return None
    me = bpy.data.meshes.new("x64_powder"); me.from_pydata(V, [], Fc); me.update(); me.materials.append(pm)
    at = me.attributes.new("fade", "FLOAT", "POINT"); fv = np.zeros(len(V), np.float32); fv[0::8] = 1.0; at.data.foreach_set("value", fv)
    o = bpy.data.objects.new("x64_powder", me); FL.link(o, COL); o.visible_shadow = False
    print("X64 gust puffs", len(Fc) // 7)
    return o


def x64_flakes(F):
    """Falling snow at frame F: pure function of F (seeded), small octahedra stretched along the fall (fake 1/60 s blur)."""
    fm, T = new_mat("x64_flake"); b = T.b
    b.inputs["Base Color"].default_value = srgb(246, 248, 252) + (1,); b.inputs["Roughness"].default_value = 0.6
    try:
        b.inputs["Subsurface Weight"].default_value = 0.6; b.inputs["Subsurface Scale"].default_value = 0.002
    except Exception:
        pass
    b.inputs["Alpha"].default_value = 0.85
    b.inputs["Emission Color"].default_value = srgb(246, 248, 252) + (1,); b.inputs["Emission Strength"].default_value = 0.9   # QA r1 P1: flakes read dark grey ("ash") against the bright facade
    rr = np.random.default_rng(6464)
    doms = [((-7.0, 5.0), (-12.0, 6.0), (0.0, 6.5), 4600), ((-2.6, -1.0), (-4.2, -2.6), (2.2, 3.4), 650),   # garden + the macro corner (dense)
            ((-3.2, 3.0), (-6.8, -2.0), (0.3, 5.2), 3900)]                                                    # QA r1 P1-3: 2-4 m in front of the wide-shot camera (pre-final r1 P1-5: x1.5, bigger)
    cl = smooth_path(hermite_path(X64_WP, X64_END), 6.0)[min(max(F, 1), X64_END) - 1][0]                 # camera at this frame: no flake closer than 0.30 m
    tops = []
    for t in FL.load_json("layout.json")["timber"]:
        if t["kind"] == "post": continue
        cc = [v / 1000.0 for v in t["centre_mm"]]; sz = [v / 1000.0 for v in t["size_mm"]]
        tops.append((cc[0] - sz[0] / 2 - 0.01, cc[0] + sz[0] / 2 + 0.01, cc[1] - sz[1] / 2 - 0.01, cc[1] + sz[1] / 2 + 0.01))
    V, Fc = [], []
    t = F / 30.0
    for di, (xa, ya, za, n) in enumerate(doms):
        x0 = rr.uniform(*xa, n); y0 = rr.uniform(*ya, n); z0 = rr.uniform(*za, n)
        vz = rr.uniform(0.55, 0.95, n) * (0.6 if di == 1 else 1.0); ph = rr.uniform(0, 6.283, n); fr = rr.uniform(0.25, 0.6, n); am = rr.uniform(0.04, 0.14, n)
        r = rr.uniform(0.0016, 0.0034, n) if di < 2 else rr.uniform(0.004, 0.007, n)
        H = za[1] - za[0]
        z = za[0] + np.mod(z0 - za[0] - vz * t, H)
        x = x0 + am * np.sin(ph + 2 * np.pi * fr * t) + 0.10 * t
        y = y0 + am * np.cos(ph * 1.3 + 2 * np.pi * fr * 0.8 * t)
        st = 1.0 + vz / 30.0 / 2 / r * 0.5                                # stretch along z ~ half the frame's travel
        nrm = rr.normal(0, 1, (n, 3)); nrm[:, 2] += 1.2; nrm /= np.linalg.norm(nrm, axis=1)[:, None]       # flat plates, tumbling
        for i in range(n):
            if z[i] < X64_SNOW_Z + 0.06: continue
            if (x[i] - cl.x) ** 2 + (y[i] - cl.y) ** 2 + (z[i] - cl.z) ** 2 < (0.36 if F < 200 else 0.64): continue   # pre-final r1 P1-4: macro none closer than 0.5 m (1-2 frame discs); wide shot 0.8 m
            if z[i] < 2.66 and any(a0 < x[i] < a1 and b0 < y[i] < b1 for (a0, a1, b0, b1) in tops): continue   # no flake falling through a beam
            nv = nrm[i]; e1 = np.cross(nv, [0.3, 0.7, 0.1]); e1 /= np.linalg.norm(e1); e2 = np.cross(nv, e1)
            base = len(V); V.append((x[i], y[i], z[i]))
            for kk in range(7):
                a6 = 2 * np.pi * kk / 7; rk = r[i] * (0.75 + 0.25 * ((kk * 37 + i) % 3) / 2)
                p_ = np.array([x[i], y[i], z[i]]) + rk * (np.cos(a6) * e1 + np.sin(a6) * e2)
                p_[2] = z[i] + (p_[2] - z[i]) * min(st[i], 3.0) + (0.5 * rk * (st[i] - 1) * np.sin(a6) if st[i] > 1.2 else 0.0)   # P1-4: fake 1/60 s blur along the fall
                V.append(tuple(p_))
            Fc += [(base, base + 1 + kk, base + 1 + (kk + 1) % 7) for kk in range(7)]
    me = bpy.data.meshes.new("x64_flakes"); me.from_pydata(V, [], Fc); me.update(); me.materials.append(fm)
    o = bpy.data.objects.new("x64_flakes", me); FL.link(o, COL); o.visible_shadow = False
    return o


def shot_X64():
    day_sun(5.4, 15.0, 342.0, sky_strength=0.12, col=(255, 208, 164), hdri=1.0, clamp=2.0)     # pre-final r1 P1-3: 12/330 -> 15/342 (post shadow off the logo); low warm sun from the right/front (+x,-y): snow caps rim-lit, long blue shadows toward camera-left
    sg = x64_snow_mat("x64_snow_ground", sparkle=1.0)
    rbox("x64_ground", (600, 600, 0.02), (0, 0, X64_SNOW_Z - 0.041), sg, bevel=0)
    x64_ground_hf(sg)
    rr = np.random.default_rng(6401)
    for k, (x, y, r) in enumerate(((2.9, 3.6, 0.5), (-3.1, 4.2, 0.55), (-4.4, -1.2, 0.6), (4.6, -2.8, 0.5), (-2.6, -5.6, 0.45), (3.4, 6.4, 0.6))):
        sprig_ball(f"x64_shrub_{k}", (x, y, X64_SNOW_Z), r, density=160, flowers=None, seed=6430 + k)     # snowy shrubs (shared sprig material is snowified below)
    # QA r1 P1-2: bench removed (read as cheap 3D, snow «pillow»)
    styled_pergola(0.47)
    x16_footings()
    x64_pergola_snow()
    pine = bpy.data.materials.get("pine_x")
    if pine: x64_snowify(pine, amt=0.85, lo=0.92, hi=0.99, scale=30.0)       # only true tops (screw heads, rafter ends) get a dusting
    polish_house("x64_house", 0.6, 9.8, 0.0, W=11.0, D=8.6, H=5.6, pitch=40.0,
                 openings=[(-3.6, 0.9, 1.4, 1.45), (3.7, 0.95, 1.0, 1.35), (-2.7, 3.35, 1.3, 1.4), (0.0, 3.35, 1.0, 1.4), (2.7, 3.35, 1.3, 1.4)],
                 door=(0.2, 0.02, 2.6, 2.3), furnish=True, tint=(236, 232, 224), lit=0.9, downpipes=(5.2,), plinth_z=-0.16)
    snow_roof = x64_snow_mat("x64_snow_roof", sparkle=0.6)
    for o in bpy.data.objects:
        if o.name.startswith("x64_house_roof") and o.type == "MESH":
            o.data.materials.clear(); o.data.materials.append(snow_roof)
    x62_frost_sprigs()
    coll = sprig_lib(); x64_snowify(coll.objects[0].data.materials[0], amt=0.95, lo=0.15, hi=0.6, scale=40.0)
    sprig_hedge("x64_hedge_l", (-8.0, -14.0), (-8.0, 5.2), height=2.0, depth=0.9, density=110, seed=6411)
    plank_fence("x64_fence_b", (-8.0, 15.2), (9.0, 15.2), h=1.5, seed=64)
    for o in bpy.data.objects:
        if o.name.startswith("x64_fence") and o.type == "MESH":
            for ms in o.material_slots:
                if ms.material and not ms.material.name.endswith("_x64s"):
                    m2 = ms.material.copy(); m2.name = ms.material.name + "_x64s"; x64_snowify(m2, 0.95, 0.6, 0.9); ms.material = m2
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -150))
        bare = x02_bare_trees(tr, [(-11.0, -9.0, 1.5, 2.0), (-13.5, -3.0, 1.6, 4.4), (-10.0, -15.0, 1.4, 0.9),      # left of the set: long blue branch shadows over the foreground snow
                                    (-11.5, 6.0, 1.3, 0.4), (11.8, 8.0, 1.4, 2.2), (-13.0, -6.0, 1.2, 4.1),      # QA r1 P2-4: no bare crowns over the ridge
                                    (-16.0, 16.0, 1.9, 5.0), (17.0, 18.0, 2.0, 2.7)])
        done = set()
        for r_ in bare:
            for c in r_.children_recursive:
                if c.type == "MESH":
                    for ms in c.material_slots:
                        if ms.material and ms.material.name not in done:
                            x64_snowify(ms.material, 0.8, 0.3, 0.8, 22.0); done.add(ms.material.name)
        fir = import_ph_model("fir_sapling_medium", loc=(0, 0, -200))
        for c in fir.children_recursive:
            if c.type == "MESH":
                for ms in c.material_slots:
                    if ms.material and ms.material.name not in done:
                        x64_snowify(ms.material, 0.95, 0.1, 0.55, 26.0); done.add(ms.material.name)
        for k, (x, y, sc) in enumerate(((-6.6, 7.5, 1.0), (7.4, 6.8, 1.1), (-10.5, 13.0, 1.2), (10.0, 13.5, 1.15), (-12.0, -1.0, 1.05), (14.5, 9.5, 1.1),
                                        (-3.0, 24.0, 1.3), (4.0, 26.0, 1.35), (-20.0, 8.0, 1.2), (20.0, 10.0, 1.25))):
            instance(fir, (x, y, X64_SNOW_Z - 0.05), rot=(0, 0, 1.7 * k), scale=sc)
        from mathutils import Vector as _V
        bpy.context.view_layer.update()
        for o_ in bpy.data.objects:                                         # pre-final r1 P1-6: a sapling variant of the multi-tree model poked through the roof
            if o_.type == "MESH" and o_.name.startswith("fir_sapling") and o_.visible_get() is not None:
                bb_ = [o_.matrix_world @ _V(c_) for c_ in o_.bound_box]
                cxb = sum(v.x for v in bb_) / 8; cyb = sum(v.y for v in bb_) / 8
                if -5.6 < cxb < 6.8 and 4.8 < cyb < 15.0:
                    o_.hide_render = True; print("X64 hide fir part inside the house", o_.name, round(cxb, 2), round(cyb, 2))
    except Exception as e:
        print("WARN trees X64", e)
    neighbourhood(fences=[], trees=[], houses=[(-22.0, 12.0, -90.0), (23.0, 8.0, 90.0)])
    for o in bpy.data.objects:
        if "roof" in o.name and o.type == "MESH" and not o.name.startswith("x64_"):
            o.data.materials.clear(); o.data.materials.append(snow_roof)
    for k, (y, d) in enumerate(((30.0, 0.35), (46.0, 0.6))):
        x62_haze(f"x64_haze{k}", y, 160.0, 18.0, -0.2, d, col=(222, 228, 238), strength=1.0)
    gf = area("x64_fill", (-3.0, -10.0, 4.0), (0.0, 0.0, 1.5), 40, 5.0, srgb(214, 226, 248)); gf.visible_glossy = False     # blue sky fill (shadows on snow go blue)
    tk = area("x64_troj_key", (-2.30, -3.95, 2.70), (-1.70, -3.02, 2.52), 6, 0.6, srgb(255, 244, 230))           # logo face: mirror rule for f1-120
    rc = bpy.data.collections.new("x64_key_receivers")
    for c in bpy.data.objects["INST_TROJAK_C1"].children_recursive:
        if c.type == "MESH": rc.objects.link(c)
    tk.light_linking.receiver_collection = rc
    pcm = powder_coat_macro()
    for c in bpy.data.objects["INST_TROJAK_C1"].children_recursive:
        if c.type == "MESH":
            for ms in c.material_slots: ms.material = pcm
    x64_flakes(A.start)
    x64_gust(A.start)
    S.frame_start, S.frame_end = 1, X64_END
    path = smooth_path(hermite_path(X64_WP, X64_END), 6.0)
    def y_of(loc, tgt, lens, p_):
        fw = (tgt - loc).normalized(); r_ = fw.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(fw); d_ = p_ - loc
        return 960.0 - 960.0 * (d_.dot(u_) / d_.dot(fw)) * lens / 18.0
    out, sh = [], []
    for f, (loc, tgt, lens) in enumerate(path, start=1):          # QA r1 P1: 24 mm looking down splayed the posts 6-8 deg -> near-level aim + shift_y
        w = _x16_e(f, (250.0, 330.0))
        hz = math.hypot(tgt.x - loc.x, tgt.y - loc.y)
        lvl = Vector((tgt.x, tgt.y, loc.z + math.tan(math.radians(0.0)) * hz))       # QA r2 R2: level aim (verticals 0 deg), framing kept by shift_y
        t2 = tgt.lerp(lvl, w)
        out.append((loc, t2, lens)); sh.append(((960.0 - y_of(loc, t2, lens, tgt)) / 1920.0) * (1.0 if w > 0 else 0.0))
    baked_camera(out, fstop=3.2)
    cam = S.camera
    for f, sv in enumerate(sh, start=1):
        cam.data.shift_y = sv; cam.data.keyframe_insert("shift_y", frame=f)
    for f, fs in ((1, 2.8), (120, 3.2), (200, 5.6), (290, 7.0), (450, 7.0)):
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    S.render.use_motion_blur = False


XSHOTS["X64"] = shot_X64; XEXPO["X64"] = -0.12; XBAKED.add("X64")
XCYC["X64"] = dict(transparent_max_bounces=32)    # gust puffs overlap


# ======================================================================================================================
# X20 = RVN-0020 «Wąski ogród, pełna pergola» (Projects, voice): the narrow garden of a Polish row house (szeregowiec):
# high neighbours' plank fences on both sides, three identical house segments in a row, a slab terrace with the RIVON
# pergola (same layout, stands free 1 m from the facade), a bistro table for two with two cups, herbs in pots, gravel path,
# lawn to a back hedge. Morning sun from the side. Camera: high along the plot -> corner C1 (Trojak 3D logo, Mocowanie
# belek 2 on the inner faces) -> under the pergola to the table.
X20_END = 480
X20_FENCE = 3.60                      # plot half-width (fences)
X20_TERR = (-2.55, 2.55, -3.75, 4.00)
X20_WP = [                                                    # r4 after final QA r1 (D1/D2): one even glide C1 -> under the end beam (sim: peak 5.7 px/f @270, Mocowanie unoccluded from f194)
    (1,   (0.30, -16.8, 6.30), (0.00, -4.0, 0.50), 24.0),     # hook: high over the back of the plot, lawn >= 55 % of the frame
    (80,  (0.00, -10.5, 4.20), (-0.60, -2.8, 1.60), 26.0),
    (140, (-2.50, -4.70, 3.05), (-1.70, -2.98, 2.50), 36.0),  # corner C1 from above the node: Trojak 3D reads as a 3D sleeve («Belki trzyma Trojak 3D,» f136-186)
    (170, (-2.00, -4.40, 2.72), (-1.66, -2.80, 2.52), 38.0),
    (207, (-1.30, -4.00, 2.30), (-1.66, -2.50, 2.51), 35.0),  # dipping under the end beam: Mocowanie belek 2 in view from f194 («a krokwie Mocowanie belek 2.» f194-246)
    (242, (-0.95, -3.75, 2.18), (-1.66, -2.40, 2.50), 34.0),  # inner face of the long beam, rafters 0-2 in Mocowanie belek 2
    (290, (-0.78, -3.05, 2.00), (-1.05, -1.20, 2.05), 31.0),
    (335, (-0.88, -2.55, 1.85), (-0.15, -0.35, 1.40), 29.0),
    (395, (-0.95, -2.10, 1.75), (0.30, 0.20, 1.05), 28.0),    # under the pergola
    (480, (-1.15, -1.70, 1.70), (0.35, 0.70, 0.95), 26.0),    #   soft stop on the table for two (logo zone = slabs)
]


def x20_furniture():
    pal = dict(early=srgb(170, 132, 92), late=srgb(136, 100, 66), knot=srgb(104, 72, 48), end_early=srgb(170, 132, 92), end_late=srgb(136, 100, 66), heart=srgb(255, 255, 255))
    oak = wood("x20_oak", pal, seed=0.63, rough_side=0.6, heart_r=0.0, checks=False, end_dust=False)
    cx, cy, h = 0.55, 1.55, 0.75                                        # bistro table 0.8 x 0.8 under the pergola (pre-final r1 P0-1: deeper, logo zone = slabs)
    for i in range(4):
        beam(f"x20_top{i}", 0.80, (cx - 0.30 + 0.20 * i, cy, h - 0.02), oak, rot=(math.radians(90), 0, 0), w=0.196, h=0.04, r=0.003)
    for sx in (-1, 1):
        for sy in (-1, 1):
            beam(f"x20_leg{sx}{sy}", h - 0.04, (cx + sx * 0.33, cy + sy * 0.33, (h - 0.04) / 2), oak, rot=(0, 0, 0), w=0.05, r=0.003)
        beam(f"x20_apr{sx}", 0.62, (cx + sx * 0.33, cy, h - 0.08), oak, rot=(math.radians(90), 0, 0), w=0.03, h=0.07, r=0.002)
    x04_chair("x20_ch0", cx - 0.62, cy - 0.05, math.pi / 2 - math.radians(6), oak)     # pre-final r1 P0-2: chairs face each other across the table
    x04_chair("x20_ch1", cx + 0.62, cy + 0.05, -math.pi / 2 + math.radians(6), oak)
    cer = plain("x20_ceramic", srgb(234, 231, 224), rough=0.25, spec=0.5, coat=0.4)
    cup = [(0.0, 0.0), (0.030, 0.0), (0.034, 0.004), (0.040, 0.060), (0.042, 0.080), (0.039, 0.080), (0.037, 0.064), (0.031, 0.009), (0.0, 0.009)]
    sau = [(0.0, 0.0), (0.050, 0.0), (0.066, 0.007), (0.070, 0.011), (0.066, 0.012), (0.050, 0.006), (0.0, 0.006)]
    for j, (px, py) in enumerate(((-0.12, -0.16), (0.16, 0.10))):
        lathe(f"x20_saucer{j}", sau, (cx + px, cy + py, h + 0.001), cer, seg=40)
        lathe(f"x20_cup{j}", cup, (cx + px, cy + py, h + 0.008), cer, seg=36)
        rbox(f"x20_handle{j}", (0.010, 0.026, 0.040), (cx + px + 0.046, cy + py, h + 0.05), cer, bevel=0.004)
    clay = plain("x20_pot", srgb(176, 120, 86), rough=0.75, noise_bump=0.4, noise_scale=80, col_var=0.12)
    soil = plain("x20_soil", srgb(52, 40, 30), rough=0.95, noise_bump=0.6, noise_scale=300)
    pot = [(0.0, 0.0), (0.20, 0.0), (0.24, 0.05), (0.29, 0.52), (0.31, 0.56), (0.28, 0.56), (0.26, 0.53), (0.21, 0.06), (0.0, 0.06)]
    for j, (px, py, sc) in enumerate(((2.30, 3.40, 0.75), (2.30, 2.70, 0.55), (-2.25, 3.50, 0.65), (2.25, -3.30, 0.8))):
        lathe(f"x20_pot{j}", [(r * sc, z * sc) for r, z in pot], (px, py, 0.0), clay, seg=40)
        lathe(f"x20_soil{j}", [(0.0, 0.50 * sc), (0.27 * sc, 0.50 * sc)], (px, py, 0.0), soil, seg=32)
        sprig_ball(f"x20_green{j}", (px, py, 0.50 * sc + 0.30 * sc), 0.40 * sc, density=170, flowers=None, seed=2040 + j)


def shot_X20():
    day_sun(5.8, 34.0, 320.0, sky_strength=0.12, col=(255, 236, 210), hdri=1.0, clamp=2.0)    # boards r1: sun from the front-right (+x,-y): facade and terrace lit, rafter shadows across the slabs
    F_ = X20_FENCE
    lm = varied_lawn("lawn_x20", X20_TERR, dry=0.30); tame_bounce(lm)
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), lm, bevel=0)
    x0, x1, y0, y1 = X20_TERR
    rbox("x20_terrace", (x1 - x0, y1 - y0, 0.08), ((x0 + x1) / 2, (y0 + y1) / 2, -0.0405),
         pbr("tiles_x20", "large_floor_tiles_02", scale=1.4, tint=srgb(232, 226, 216), val=1.45, sat=0.35, bump=0.4), bevel=0.004)
    rbox("x20_kerb", (x1 - x0 + 0.12, y1 - y0 + 0.06, 0.06), ((x0 + x1) / 2, (y0 + y1) / 2 - 0.03, -0.05),
         pbr("kerb_x20", "concrete_floor_worn_001", scale=0.7, tint=srgb(206, 200, 190), val=1.0, sat=0.5, bump=0.5), bevel=0.012)
    rbox("x20_path", (0.80, 12.0, 0.03), (1.6, -9.8, -0.045), pbr("gravel_x20", "gravel_floor_02", scale=1.2, tint=srgb(214, 206, 194), val=1.1, sat=0.5, bump=0.6), bevel=0.01)
    styled_pergola(0.55)
    x16_footings()
    ops = []                                                               # pre-final r1 P1-3: ONE row-house body + one roof (3 segments; no overlapping gable eaves), tiled roof
    for cx in (-7.2, 0.0, 7.2):
        ops += [(cx - 2.1, 0.9, 1.2, 1.4), (cx - 1.6, 3.35, 1.1, 1.35), (cx + 1.6, 3.35, 1.1, 1.35)]
        if cx != 0.0: ops.append((cx + 1.0, 0.9, 1.6, 1.4))
    polish_house("x20_house", 0.0, 4.0 + 4.25, 0.0, W=21.6, D=8.5, H=5.8, pitch=40.0, openings=ops,
                 door=(1.0, 0.02, 2.3, 2.25), furnish=True, tint=(236, 229, 216), lit=0.0, downpipes=(-3.62, 3.62), plinth_z=-0.16)
    x04_house_details(0.0, 4.0, W=21.6, D=8.5, H=5.8, pitch=40.0, clad=False)
    shm = bpy.data.materials.get("x20_house_shade")                       # QA r1 D3: the floor-lamp shade glowed in the HS door on a sunny morning -> off
    if shm: shm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0
    for sx in (-1, 1):                                                     # neighbours' high plank fences along the plot
        plank_fence(f"x20_fence{sx}", (sx * F_, 4.0), (sx * F_, -17.0), h=1.85, seed=20 + sx)
    sprig_hedge("x20_hedge_back", (-F_, -17.4), (F_, -17.4), height=2.2, depth=0.9, density=110, seed=2001)
    T_ = X20_TERR
    lawn_blades_v(-F_ + 0.1, F_ - 0.1, -17.0, -9.5, 4600.0, 2011, T_, daisies=0.5, tall=1.15)   # hook seen from 4 m: denser, taller, daisies (no carpet)
    lawn_blades_v(-F_ + 0.1, F_ - 0.1, -9.5, -3.8, 3800.0, 2014, T_, daisies=0.3)
    lawn_blades_v(-F_ + 0.1, -2.6, -3.8, 4.0, 2600.0, 2012, T_)
    lawn_blades_v(2.6, F_ - 0.1, -3.8, 4.0, 2600.0, 2013, T_)
    for k, (x, y, r) in enumerate(((-3.0, -7.0, 0.55), (3.0, -11.5, 0.6), (-2.9, -14.5, 0.7), (2.9, -5.2, 0.45))):
        sprig_ball(f"x20_shrub{k}", (x, y, 0.06), r, density=170, flowers=None, seed=2020 + k)
    try:                                                                   # neighbours' gardens: trees above the fences
        tr = import_ph_model("island_tree_02", loc=(0, 0, -150))
        for k, (x, y, sc) in enumerate(((-6.5, -9.0, 1.2), (7.0, -12.0, 1.3), (-7.5, -16.0, 1.4), (6.0, -4.5, 1.0), (-1.5, -24.0, 1.6), (3.5, -26.0, 1.7), (-10.0, -2.0, 1.1), (11.0, -20.0, 1.5))):
            instance(tr, (x, y, -0.06), rot=(0, 0, 1.3 * k), scale=sc)
    except Exception as e:
        print("WARN trees X20", e)
    neighbourhood(fences=[((-11.0, 4.0), (-11.0, -18.0)), ((11.0, 4.0), (11.0, -18.0))], trees=[], houses=[(0.0, -32.0, 180.0)])
    x20_furniture()
    gf = area("x20_fill", (-2.0, -9.0, 4.0), (0.0, 0.0, 1.2), 55, 4.0, srgb(226, 232, 246)); gf.visible_glossy = False
    tk = area("x20_troj_key", (-2.70, -4.60, 3.10), (-1.72, -3.02, 2.48), 10, 0.9, srgb(255, 246, 234))   # mirror rule for the C1 logo face (r3: +0.3 m with the higher camera)
    rc = bpy.data.collections.new("x20_key_receivers")
    for c in bpy.data.objects["INST_TROJAK_C1"].children_recursive:
        if c.type == "MESH": rc.objects.link(c)
    tk.light_linking.receiver_collection = rc
    S.frame_start, S.frame_end = 1, X20_END
    baked_camera(smooth_path(hermite_path(X20_WP, X20_END), 6.0), fstop=5.6)
    cam = S.camera
    for f, fs in ((1, 8.0), (140, 5.6), (230, 5.6), (300, 5.6), (380, 5.6), (480, 5.6)):     # r2: f/5.6 inside (rafters 1.5-2.4 m apart in depth)
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.35


XSHOTS["X20"] = shot_X20; XEXPO["X20"] = 0.05; XBAKED.add("X20")


# ======================================================================================================================
# X65 = RVN-0065 «Cały rok pod pergolą» (Motion, no voice): ONE garden behind a red-brick house, ONE continuous camera
# arc, and the season changes on hard cuts at f101 / f201 / f301 (winter -> spring -> summer -> autumn). The season is a
# pure function of the frame (farm: one process per frame) -> the whole set is built for F = A.start.
# Pergola = the verified layout (exact STEP parts) on footings in the lawn, no roof. Feature tree on the left = season clock.
X65_END = 450
X65_CUTS = (101, 201, 301)
X65_WP = [                                                    # final QA r1: C2 + Stopa left of the UI column (x <= 920) on f101-300; end camera 3.35 m (pergola roof reads, not edge-on)
    (1,   (-2.20, -3.85, 2.85), (-1.68, -2.98, 2.55), 40.0),   # hook: C1 Trojak 3D (logo face) under its snow cap, pulling back at once
    (70,  (-3.60, -6.30, 3.25), (0.50, -0.60, 1.70), 23.0),
    (150, (-3.25, -7.25, 3.15), (1.00, 0.40, 1.35), 19.5),
    (200, (-2.70, -7.50, 3.10), (0.90, 0.45, 1.32), 19.5),
    (250, (-2.00, -7.70, 3.15), (0.75, 0.50, 1.30), 19.5),
    (300, (-1.25, -7.85, 3.20), (0.45, 0.55, 1.30), 19.5),
    (350, (-0.50, -7.95, 3.30), (0.15, 0.60, 1.30), 19.5),
    (450, (0.30, -7.90, 3.35), (0.05, 0.60, 1.25), 19.5),     # soft stop: frontal from the right, posts near the frame edges, logo zone = ground under the pergola
]
X65_HOUSE = dict(cx=1.6, cy=7.4 + 4.25, W=12.0, D=8.5, H=5.6, pitch=42.0)
X65_DOOR_X = 0.6                                  # terrace door (house local x = world x - cx)
X65_TREE = (-3.8, 5.2, 1.45, 0.8)                 # full-res r1: closer, so the season clock stays in frame on the whole arc                 # feature tree (x, y, scale, rot)
X65_TREES = [(-12.5, 9.0, 1.3, 2.1), (11.5, 14.0, 1.4, 4.0), (-14.0, -4.0, 1.2, 1.1), (13.0, -2.0, 1.25, 3.3),
             (-6.0, 22.0, 1.6, 0.5), (7.0, 24.0, 1.7, 5.2), (-19.0, 14.0, 1.5, 2.7), (19.0, 8.0, 1.5, 1.9)]
X65_SHRUBS = [(-4.6, -1.8, 0.55), (4.4, -3.6, 0.5), (-4.2, 6.4, 0.6), (5.6, 6.6, 0.55), (-5.4, -6.4, 0.5)]
X65_SEASON = ("winter", "spring", "summer", "autumn")


def x65_season(f):
    return 0 if f < X65_CUTS[0] else 1 if f < X65_CUTS[1] else 2 if f < X65_CUTS[2] else 3


def x65_house():
    h = X65_HOUSE; cx, cy, W, D, H, pitch = h["cx"], h["cy"], h["W"], h["D"], h["H"], h["pitch"]
    ops = [(-4.0, 0.9, 1.3, 1.45), (-1.6, 0.9, 1.0, 1.45), (3.9, 0.9, 1.3, 1.45), (-4.0, 3.35, 1.1, 1.35), (-1.0, 3.35, 1.1, 1.35), (2.4, 3.35, 1.1, 1.35), (4.4, 3.35, 0.8, 1.2)]
    polish_house("x65_house", cx, cy, 0.0, W=W, D=D, H=H, pitch=pitch, openings=ops, door=(X65_DOOR_X - cx + 1.6, 0.02, 2.4, 2.3),
                 furnish=True, tint=(150, 90, 70), lit=0.0, downpipes=(-5.9, 5.9), plinth_z=-0.16)
    brick = x61_brick_mat()
    for o in bpy.data.objects:
        if o.name.startswith("x65_house") and o.type == "MESH":
            for i, m in enumerate(o.data.materials):
                if m and m.name == "x65_house_render":
                    o.data.materials[i] = brick
    shm = bpy.data.materials.get("x65_house_shade")
    if shm: shm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0


def x65_recolor_leaves(mats, season):
    """Season colour of the scanned island_tree_02 leaves (alpha kept): blossom / deep summer green / autumn orange."""
    for m in mats:
        T = NT(m); b = T.b; bc = b.inputs["Base Color"]
        src = bc.links[0].from_socket if bc.links else tuple(bc.default_value)
        P = T.n("ShaderNodeNewGeometry").outputs["Position"]
        n1 = T.noise(P, 0.9, 3.0, 0.6); n2 = T.noise(P, 6.0, 2.0, 0.5)
        if season == 1:                                      # spring: white-pink blossom over fresh light green
            bl = T.mix(T.maprange(n2.outputs["Fac"], 0.35, 0.65, 0.0, 1.0), srgb(252, 244, 246), srgb(244, 192, 214))     # pre-final P2: blossom read grey-beige
            lum = T.n("ShaderNodeRGBToBW"); T.l(src, lum.inputs[0])
            fresh = T.mix(1.0, src, srgb(190, 230, 140), "MULTIPLY")
            c = T.mix(T.maprange(n1.outputs["Fac"], 0.30, 0.58, 0.55, 0.92), fresh, T.mix(1.0, bl, T.maprange(lum.outputs[0], 0.0, 0.25, 0.92, 1.12), "MULTIPLY"))
        elif season == 2:                                    # summer: deep, slightly darker green
            hs = T.n("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.05; hs.inputs["Value"].default_value = 0.85; T.l(src, hs.inputs["Color"])
            c = hs.outputs[0]
        else:                                                # autumn: orange / yellow / rust patches, a little green left
            lum = T.n("ShaderNodeRGBToBW"); T.l(src, lum.inputs[0])
            au = T.mix(T.maprange(n1.outputs["Fac"], 0.35, 0.65, 0.0, 1.0), srgb(222, 150, 40), srgb(196, 84, 30))
            au = T.mix(T.maprange(n2.outputs["Fac"], 0.55, 0.75, 0.0, 0.7), au, srgb(232, 192, 60))
            au = T.mix(1.0, au, T.maprange(lum.outputs[0], 0.0, 0.3, 0.45, 1.25), "MULTIPLY")
            c = T.mix(T.maprange(n1.outputs["Fac"], 0.18, 0.30, 0.25, 0.0), au, src)
        T.l(c, bc)


def x65_trees(season):
    tr = import_ph_model("island_tree_02", loc=(0, 0, -150))
    spots = [X65_TREE] + X65_TREES
    if season == 0:
        out = x02_bare_trees(tr, spots); done = set()
        for r_ in out:
            for c in r_.children_recursive:
                if c.type == "MESH":
                    for ms in c.material_slots:
                        if ms.material and ms.material.name not in done:
                            x64_snowify(ms.material, 0.8, 0.3, 0.8, 22.0); done.add(ms.material.name)
        return out
    leaves = set()
    for c in tr.children_recursive:
        if c.type == "MESH":
            for m in c.data.materials:
                if m and "leaves" in m.name.lower(): leaves.add(m)
    x65_recolor_leaves(leaves, season)
    return [instance(tr, (x, y, -0.06), rot=(0, 0, rz), scale=sc) for (x, y, sc, rz) in spots]


def x65_snow_ground(mat):
    """Snow relief (x64_ground_hf adapted to this garden): drifts along the left hedge / right fence / house wall / shrubs,
    thinner under the pergola, Stopa kept clear, one softened line of footprints from the terrace door under the pergola."""
    c = 0.04; X0, X1, Y0, Y1 = -8.0, 8.0, -12.0, 7.6
    nx, ny = int(round((X1 - X0) / c)) + 1, int(round((Y1 - Y0) / c)) + 1
    xs = X0 + c * np.arange(nx); ys = Y0 + c * np.arange(ny)
    XX, YY = np.meshgrid(xs, ys, indexing="ij")
    rr = np.random.default_rng(6520)
    def fbm(scale, oct_=3):
        acc = np.zeros_like(XX); amp = 1.0; tot = 0
        for o_ in range(oct_):
            kx, ky = rr.uniform(0.6, 1.4, 2) * scale * 2 ** o_; ph = rr.uniform(0, 6.28, 2); a_ = rr.uniform(0, 3.14)
            u_ = XX * math.cos(a_) + YY * math.sin(a_); v_ = -XX * math.sin(a_) + YY * math.cos(a_)
            acc += amp * np.sin(u_ * kx + ph[0]) * np.cos(v_ * ky + ph[1]); tot += amp; amp *= 0.5
        return acc / tot
    sm = lambda e0, e1, v: np.clip((v - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((v - e0) / (e1 - e0), 0, 1))
    h = 0.050 + 0.025 * fbm(0.35) + 0.028 * fbm(0.9) + 0.022 * np.abs(fbm(2.2, 2)) + 0.004 * fbm(6.0, 2)
    h = np.maximum(h, 0.012)
    h += 0.20 * np.exp(-np.maximum(XX + 7.5, 0) / 0.55) * (0.8 + 0.3 * fbm(0.9))       # left hedge
    h += 0.14 * np.exp(-np.maximum(7.5 - XX, 0) / 0.50) * (0.8 + 0.3 * fbm(0.8))       # right fence
    h += 0.07 * np.exp(-np.abs(YY - 7.05) / 0.30)                                       # drip line under the eaves
    for (x, y, r) in X65_SHRUBS:
        dd = np.hypot(XX - x, YY - y); h += 0.09 * np.exp(-((dd - r * 0.9) / 0.22) ** 2)
    pin = sm(2.35, 1.75, np.abs(XX)) * sm(3.65, 3.05, np.abs(YY))
    h = h * (1 - 0.55 * pin)
    for (px, py) in ((-1.70, -2.95), (1.70, -2.95), (1.70, 2.95), (-1.70, 2.95)):
        dd = np.maximum(np.abs(XX - px), np.abs(YY - py)); h *= sm(0.26, 0.55, dd)
    tdx, tdy = X65_TREE[0], X65_TREE[1]; h *= sm(0.25, 0.6, np.hypot(XX - tdx, YY - tdy))   # trunk base
    fp = np.zeros_like(XX)
    ctrl = np.array([(X65_DOOR_X, 7.15), (0.0, 0.0), (-0.4, -2.95), (-2.0, -5.6), (-3.2, -7.8)])     # pre-final r1 P0-1: door -> under the pergola -> past C1 -> out through the empty foreground snow
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(ctrl, axis=0).T))]; nstep = int(seg[-1] / 0.34)
    pts = []
    for d_ in np.linspace(0, seg[-1], nstep):
        k_ = min(len(seg) - 2, int(np.searchsorted(seg, d_, side="right") - 1)); u_ = (d_ - seg[k_]) / (seg[k_ + 1] - seg[k_])
        q_ = ctrl[k_] * (1 - u_) + ctrl[k_ + 1] * u_; pts.append((q_[0] + 0.04 * math.sin(d_ * 1.7), q_[1]))
    for i, (x, y) in enumerate(pts):
        nxt = pts[min(i + 1, len(pts) - 1)]; prv = pts[max(i - 1, 0)]
        tx, ty = nxt[0] - prv[0], nxt[1] - prv[1]; tl = math.hypot(tx, ty) or 1.0; tx, ty = tx / tl, ty / tl
        sd = 0.11 * (1 if i % 2 else -1); cx, cy = x - ty * sd, y + tx * sd
        u_ = (XX - cx) * tx + (YY - cy) * ty; v_ = -(XX - cx) * ty + (YY - cy) * tx
        fp = np.maximum(fp, np.exp(-(u_ / 0.13) ** 4 - (v_ / 0.055) ** 4))
        rim = np.exp(-((np.sqrt((u_ / 0.17) ** 2 + (v_ / 0.085) ** 2) - 1.0) / 0.25) ** 2) * (1 - np.exp(-(u_ / 0.13) ** 4 - (v_ / 0.055) ** 4))
        h += 0.008 * rim * (1 - fp)                                       # pushed-up rim around each print
    h = h - 0.065 * fp                                                   # 6-7 cm deep, no softening under the pergola
    edge = sm(0.0, 1.2, np.minimum(np.minimum(XX - X0, X1 - XX), np.minimum(YY - Y0, Y1 - YY)))
    Z = X64_SNOW_Z - 0.031 + (h + 0.031) * edge
    V = np.stack([XX.ravel(), YY.ravel(), Z.ravel()], 1)
    ii, jj = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij"); ii = ii.ravel(); jj = jj.ravel()
    idx = lambda i, j: i * ny + j
    F = np.stack([idx(ii, jj), idx(ii + 1, jj), idx(ii + 1, jj + 1), idx(ii, jj + 1)], 1)
    me = bpy.data.meshes.new("x65_snow_hf")
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(len(F) * 4); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", (np.arange(len(F)) * 4).astype(np.int32)); me.polygons.foreach_set("loop_total", np.full(len(F), 4, np.int32))
    me.update(); me.validate(); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.materials.append(mat)
    o = bpy.data.objects.new("x65_snow_hf", me); FL.link(o, COL)
    return o


def x65_lawn(season):
    rect = (90.0, 90.4, -90.4, -90.0)                         # no terrace: worn band off-screen
    lm = varied_lawn(f"lawn_x65_{season}", rect, dry=(0.15, 0.25, 0.95)[season - 1]); tame_bounce(lm)
    T = NT(lm); b = T.b; src = b.inputs["Base Color"].links[0].from_socket
    if season == 1:
        hs = T.n("ShaderNodeHueSaturation"); hs.inputs["Hue"].default_value = 0.475; hs.inputs["Saturation"].default_value = 0.82; hs.inputs["Value"].default_value = 1.18; T.l(src, hs.inputs["Color"]); T.l(hs.outputs[0], b.inputs["Base Color"])
    elif season == 2:
        hs = T.n("ShaderNodeHueSaturation"); hs.inputs["Hue"].default_value = 0.505; hs.inputs["Saturation"].default_value = 0.88; hs.inputs["Value"].default_value = 0.86; T.l(src, hs.inputs["Color"]); T.l(hs.outputs[0], b.inputs["Base Color"])
    elif season == 3:
        hs = T.n("ShaderNodeHueSaturation"); hs.inputs["Hue"].default_value = 0.465; hs.inputs["Saturation"].default_value = 0.70; T.l(src, hs.inputs["Color"]); T.l(hs.outputs[0], b.inputs["Base Color"])
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), lm, bevel=0)
    dens = (0, 4200.0, 4600.0, 3600.0)[season]; tall = (0, 0.95, 1.2, 1.05)[season]; dz = (0, 2.2, 0.15, 0.0)[season]          # boards r2: spring = daisies you can see
    seeds = []
    for k, (x0, x1, y0, y1, dm) in enumerate(((-7.4, 7.4, -11.5, -4.2, 1.0), (-7.4, 7.4, -4.2, 7.0, 0.7))):
        lawn_blades_v(x0, x1, y0, y1, dens * dm, 6510 + 10 * season + k, rect, daisies=dz * (1.0 if k == 0 else 0.6), tall=tall); seeds.append(6510 + 10 * season + k)
    tint = {1: (1.12, 1.14, 0.86), 2: (0.90, 0.94, 0.92), 3: (1.22, 1.02, 0.66)}[season]
    for s_ in seeds:
        for k in range(5):
            m = bpy.data.materials.get(f"bladev_{s_}_{k}")
            if m:
                bb = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]; c = bb.default_value
                bb.default_value = (min(1, c[0] * tint[0]), min(1, c[1] * tint[1]), min(1, c[2] * tint[2]), 1.0)


def x65_leaf_mats():
    out = []
    for nm, c in (("x65_leaf_o", srgb(176, 98, 36)), ("x65_leaf_y", srgb(190, 148, 56)), ("x65_leaf_r", srgb(140, 60, 30)), ("x65_leaf_b", srgb(112, 80, 48)), ("x65_leaf_d", srgb(92, 66, 42))):
        m = bpy.data.materials.get(nm) or plain(nm, c, rough=0.62, spec=0.35, col_var=0.18, noise_scale=60)
        out.append(m)
    return out


def x65_leaf_mesh(name, x, y, z, rnd, size=(0.05, 0.08), curl=0.005):
    """Ovate leaves lying on a surface: 12-point outline (pointed tip, round base) + centre fan, edges/tip curled up a few
    mm, random yaw / slight tilt, 5 muted autumn materials (full-res r1: 4-point diamonds read as confetti)."""
    n = len(x); K = 12; t = np.linspace(0, 2 * np.pi, K, endpoint=False)
    ox = 0.5 * np.cos(t); oy = 0.5 * np.sin(t) * (0.55 + 0.25 * np.cos(t)) * (1 - 0.25 * np.abs(np.sin(t)) * (np.cos(t) > 0.7))
    ox = ox + 0.08 * (np.cos(t) > 0.9)                                   # pointed tip at +x
    L = rnd.uniform(size[0], size[1], n); Wf = rnd.uniform(0.75, 1.15, n); yaw = rnd.uniform(0, 2 * np.pi, n)
    cu = rnd.uniform(0.3, 1.0, n) * curl; tilt = rnd.normal(0, 0.12, (n, 2))
    lx = ox[None, :] * L[:, None]; ly = oy[None, :] * L[:, None] * Wf[:, None]
    lz = cu[:, None] * ((2 * ly / (L[:, None] * 0.6)) ** 2 + 0.6 * (2 * lx / L[:, None]) ** 2)
    lz = lz + tilt[:, :1] * lx + tilt[:, 1:] * ly
    c, s_ = np.cos(yaw)[:, None], np.sin(yaw)[:, None]
    Vx = x[:, None] + c * lx - s_ * ly; Vy = y[:, None] + s_ * lx + c * ly; Vz = z[:, None] + lz
    V = np.concatenate([np.stack([x, y, z + cu * 0.2], 1)[:, None, :], np.stack([Vx, Vy, Vz], 2)], 1).reshape(-1, 3)
    base = (np.arange(n) * (K + 1))[:, None]
    j = np.arange(K)[None, :]
    Fc = np.stack([np.broadcast_to(base, (n, K)), base + 1 + j, base + 1 + (j + 1) % K], 2).reshape(-1, 3)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(len(Fc) * 3); me.loops.foreach_set("vertex_index", Fc.astype(np.int32).ravel())
    me.polygons.add(len(Fc)); me.polygons.foreach_set("loop_start", (np.arange(len(Fc)) * 3).astype(np.int32)); me.polygons.foreach_set("loop_total", np.full(len(Fc), 3, np.int32))
    me.update(); me.validate()
    mats = x65_leaf_mats()
    for m in mats: me.materials.append(m)
    mi = np.repeat(rnd.choice(len(mats), n, p=[0.26, 0.2, 0.16, 0.22, 0.16]), K).astype(np.int32)
    me.polygons.foreach_set("material_index", mi)
    o = bpy.data.objects.new(name, me); FL.link(o, COL)
    return o


def x65_fallen_leaves():
    """Autumn: leaves on the lawn (dense under the tree crown, thinning out), a few on the timber tops (deterministic)."""
    rnd = np.random.default_rng(6555); tx, ty = X65_TREE[0], X65_TREE[1]
    n = 110000                                                            # boards r1: sparse bright leaves read as confetti -> dense, small, muted, in drifts
    x = rnd.uniform(-7.4, 7.4, n); y = rnd.uniform(-11.5, 7.0, n)
    d = np.hypot(x - tx, y - ty); p = 0.04 + 0.95 * np.exp(-(d / 4.6) ** 2) + 0.25 * np.clip(np.sin(x * 0.9 + 0.4) * np.sin(y * 0.7 + 1.0), 0, 1) * np.clip((y + 6.0) / 4.0, 0.15, 1.0)   # full-res r1: fewer big leaves in the foreground
    p += 0.6 * np.exp(-np.maximum(x + 7.3, 0) / 0.6) + 0.4 * np.exp(-np.maximum(7.3 - x, 0) / 0.5)     # wind drifts at the hedge / fence
    keep = rnd.uniform(0, 1, n) < p
    for (px, py) in ((-1.70, -2.95), (1.70, -2.95), (1.70, 2.95), (-1.70, 2.95)):
        keep &= np.maximum(np.abs(x - px), np.abs(y - py)) > 0.20
    x, y = x[keep], y[keep]
    z = -0.012 + rnd.uniform(0, 0.012, len(x))
    x65_leaf_mesh("x65_leaves_lawn", x, y, z, rnd, size=(0.045, 0.085), curl=0.006)
    tp = []
    for (x0, x1, y0, y1) in ((-1.70, -1.70, -2.95, 2.95), (1.70, 1.70, -2.95, 2.95), (-1.70, 1.70, -2.95, -2.95), (-1.70, 1.70, 2.95, 2.95)):
        for _ in range(14):
            u = rnd.uniform(0.15, 0.85)
            tp.append((x0 + (x1 - x0) * u + rnd.uniform(-0.02, 0.02), y0 + (y1 - y0) * u + rnd.uniform(-0.02, 0.02), 2.599 + 0.003))
    tp = np.array(tp); x65_leaf_mesh("x65_leaves_beams", tp[:, 0], tp[:, 1], tp[:, 2], rnd, size=(0.05, 0.075), curl=0.004)


def x65_falling_leaves(F):
    """A few leaves drifting down past the pergola: position/rotation = pure function of the frame (no hanging leaf at
    any frame: each leaf lives from z 6 m to the lawn and is re-spawned with a new phase)."""
    if F < X65_CUTS[2]:
        return
    rnd = np.random.default_rng(6560); n = 34; t = (F - 1) / 30.0
    mats = x65_leaf_mats(); V, Fc, MI = [], [], []
    for i in range(n):
        x0 = rnd.uniform(-6.6, -2.5); y0 = rnd.uniform(2.0, 7.2); vz = rnd.uniform(0.55, 0.85); per = 4.6 / vz     # pre-final P1-3: from the tree crown only, never through the pergola volume
        ph = rnd.uniform(0, per); sw = rnd.uniform(0.15, 0.35); om = rnd.uniform(1.4, 2.4); wx = rnd.uniform(-0.25, 0.08)
        tt = (t + ph) % per; z = 4.6 - vz * tt          # boards r2: from 6.2 m they were dark specks against the sky
        if z < 0.0: continue
        x = x0 + wx * tt + sw * math.sin(om * tt + i); y = y0 + 0.6 * sw * math.cos(om * tt * 0.8 + 2 * i)
        a = om * tt * 1.7 + i; b_ = 0.6 * math.sin(om * tt + i)
        tv = np.array([math.cos(a), math.sin(a), 0.35 * math.sin(b_)]); tv /= np.linalg.norm(tv)
        nv = np.array([0.4 * math.sin(a + 1.0), 0.4 * math.cos(a), 1.0]); nv /= np.linalg.norm(nv)
        bv = np.cross(nv, tv); s = rnd.uniform(0.06, 0.085); c = np.array([x, y, z])
        tt_ = np.linspace(0, 2 * np.pi, 12, endpoint=False)                 # ovate outline (same as the lying leaves), slightly cupped
        ox = 0.5 * np.cos(tt_) + 0.08 * (np.cos(tt_) > 0.9); oy = 0.5 * np.sin(tt_) * (0.55 + 0.25 * np.cos(tt_))
        b0 = len(V); V.append(tuple(c + nv * s * 0.06))
        for j in range(12):
            V.append(tuple(c + tv * s * ox[j] + bv * s * oy[j]))
        for j in range(12):
            Fc.append([b0, b0 + 1 + j, b0 + 1 + (j + 1) % 12]); MI.append(i % len(mats))
    rn = np.random.default_rng(6561)                     # pre-final P1-3 / final QA r1: 12 leaves close to the camera, centred in frame, bigger; each lands
    for i in range(7):                                   # final QA r1 (r2): 1.3-1.9 m in front of the lens (big, soft, they read against the lawn), ~3-4 in frame
        x0 = rn.uniform(-0.9, -0.35) if i % 2 == 0 else rn.uniform(0.85, 1.15)     # left / right of the logo column (logo x 280-800 px at the end camera)
        y0 = rn.uniform(-6.6, -6.0); Lf = 380 + 260 * (i + rn.uniform(0.1, 0.9)) / 7; vz = rn.uniform(0.62, 0.78)
        sw = rn.uniform(0.10, 0.22); om = rn.uniform(1.2, 2.0); ph = rn.uniform(0, 6.28); s = rn.uniform(0.12, 0.145)     # real maple/oak leaf size, close to the lens
        tt = max(0.0, (Lf - F) / 30.0); z = 0.004 + vz * tt
        if z > 7.5: continue
        x = x0 + sw * math.sin(om * tt + ph); y = y0 + 0.5 * sw * math.cos(om * tt * 0.8 + ph)
        if tt > 0:
            a = om * tt * 1.7 + ph; b_ = 0.6 * math.sin(om * tt + ph)
            tv = np.array([math.cos(a), math.sin(a), 0.35 * math.sin(b_)]); tv /= np.linalg.norm(tv)
            nv = np.array([0.4 * math.sin(a + 1.0), 0.4 * math.cos(a), 1.0]); nv /= np.linalg.norm(nv)
        else:
            tv = np.array([math.cos(ph), math.sin(ph), 0.0]); nv = np.array([0.0, 0.0, 1.0])
        bv = np.cross(nv, tv); c = np.array([x, y, z])
        tt_ = np.linspace(0, 2 * np.pi, 12, endpoint=False)
        ox = 0.5 * np.cos(tt_) + 0.08 * (np.cos(tt_) > 0.9); oy = 0.5 * np.sin(tt_) * (0.55 + 0.25 * np.cos(tt_))
        b0 = len(V); V.append(tuple(c + nv * s * 0.06))
        for j in range(12):
            V.append(tuple(c + tv * s * ox[j] + bv * s * oy[j]))
        for j in range(12):
            Fc.append([b0, b0 + 1 + j, b0 + 1 + (j + 1) % 12]); MI.append((0, 1, 1, 0, 1, 0, 1)[i])      # orange / yellow: brightest of the set
    if not V: return
    me = bpy.data.meshes.new("x65_falling"); me.from_pydata(V, [], Fc); me.update()
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set("material_index", np.array(MI, np.int32))
    FL.link(bpy.data.objects.new("x65_falling", me), COL)


def x65_summer_props():
    pal = dict(early=srgb(170, 132, 92), late=srgb(136, 100, 66), knot=srgb(104, 72, 48), end_early=srgb(170, 132, 92), end_late=srgb(136, 100, 66), heart=srgb(255, 255, 255))
    oak = wood("x65_oak", pal, seed=0.71, rough_side=0.6, heart_r=0.0, checks=False, end_dust=False)
    cx, cy, L, W, h = 0.05, 0.6, 1.70, 0.92, 0.76
    ns = 4; sw = W / ns
    for i in range(ns):
        beam(f"x65_top_{i}", L, (cx - W / 2 + sw * (i + 0.5), cy, h - 0.0225), oak, rot=(math.radians(90), 0, 0), w=sw - 0.004, h=0.045, r=0.003)
    for sy in (-1, 1):
        beam(f"x65_apron_{sy}", W - 0.12, (cx, cy + sy * (L / 2 - 0.12), h - 0.09), oak, rot=(0, math.radians(90), 0), w=0.05, h=0.09, r=0.003)
        for sx in (-1, 1):
            beam(f"x65_leg_{sx}{sy}", h - 0.045 + 0.05, (cx + sx * (W / 2 - 0.07), cy + sy * (L / 2 - 0.12), (h - 0.045 - 0.05) / 2), oak, rot=(0, 0, 0), w=0.07, r=0.003)   # legs 5 cm into the turf
    for sx in (-1, 1):
        beam(f"x65_rail_{sx}", L - 0.3, (cx + sx * (W / 2 - 0.07), cy, h - 0.09), oak, rot=(math.radians(90), 0, 0), w=0.04, h=0.09, r=0.003)
    k = 0
    for sx in (-1, 1):
        for oy in (-0.42, 0.42):
            x04_chair(f"x65_ch{k}", cx + sx * 0.66, cy + oy + 0.02 * sx, (math.pi / 2 if sx < 0 else -math.pi / 2) + math.radians(4 * sx * (1 if oy > 0 else -1)), oak)
            k += 1
    cer = plain("x65_ceramic", srgb(236, 233, 226), rough=0.25, spec=0.5, coat=0.4)
    jug = [(0.0, 0.0), (0.055, 0.0), (0.062, 0.010), (0.066, 0.090), (0.056, 0.160), (0.046, 0.190), (0.050, 0.205), (0.046, 0.207), (0.042, 0.192), (0.052, 0.160), (0.062, 0.090), (0.058, 0.012), (0.0, 0.012)]
    lathe("x65_jug", jug, (cx + 0.10, cy - 0.05, h + 0.001), cer, seg=40)
    bowl = [(0.0, 0.0), (0.06, 0.0), (0.11, 0.04), (0.14, 0.07), (0.135, 0.072), (0.105, 0.045), (0.055, 0.008), (0.0, 0.008)]
    lathe("x65_bowl", bowl, (cx - 0.15, cy + 0.35, h + 0.001), cer, seg=40)
    clay = plain("x65_pot", srgb(176, 120, 86), rough=0.75, noise_bump=0.4, noise_scale=80, col_var=0.12)
    soil = plain("x65_soil", srgb(52, 40, 30), rough=0.95, noise_bump=0.6, noise_scale=300)
    pot = [(0.0, 0.0), (0.20, 0.0), (0.24, 0.05), (0.29, 0.52), (0.31, 0.56), (0.28, 0.56), (0.26, 0.53), (0.21, 0.06), (0.0, 0.06)]
    for j, (px, py, sc) in enumerate(((1.95, 2.55, 0.7), (-1.95, 2.60, 0.6))):
        lathe(f"x65_pot{j}", [(r * sc, z * sc) for r, z in pot], (px, py, -0.04), clay, seg=40)
        lathe(f"x65_soil{j}", [(0.0, 0.50 * sc), (0.27 * sc, 0.50 * sc)], (px, py, -0.04), soil, seg=32)
        sprig_ball(f"x65_green{j}", (px, py, 0.50 * sc + 0.30 * sc - 0.04), 0.40 * sc, density=170, flowers=None, seed=6540 + j)


def shot_X65():
    F = A.start; s = x65_season(F)
    if s == 0:
        day_sun(5.4, 14.0, 330.0, sky_strength=0.12, col=(255, 210, 168), hdri=1.0, clamp=2.0)
    elif s == 1:
        day_sun(5.6, 36.0, 305.0, sky_strength=0.13, col=(255, 240, 222), hdri=1.0, clamp=2.0)
    elif s == 2:
        day_sun(6.2, 55.0, 290.0, sky_strength=0.14, col=(255, 244, 228), hdri=1.0, clamp=2.0)
    else:
        day_sun(5.6, 22.0, 268.0, sky_strength=0.12, col=(255, 214, 170), hdri=1.0, clamp=2.0)     # pre-final r1 P1-1: side sun, post shadows run across the frame (not through the logo)
    XEXPO["X65"] = (-0.12, 0.0, -0.05, 0.12)[s]          # pre-final P2: autumn was the darkest season
    styled_pergola(0.43)
    con = pbr("footing_x65", "concrete_floor_worn_001", scale=0.6, tint=srgb(206, 202, 194), val=2.0, sat=0.5, bump=0.8)
    for k, (x, y) in enumerate(((-1.70, -2.95), (1.70, -2.95), (1.70, 2.95), (-1.70, 2.95))):
        rbox(f"x65_foot{k}", (0.26, 0.26, 0.30), (x, y, -0.148), con, bevel=0.01)      # boards r1: 0.46 m pads read as big grey slabs on the lawn
    x65_house()
    if s == 0:
        sg = x64_snow_mat("x64_snow_ground", sparkle=1.0)
        rbox("x65_ground", (600, 600, 0.02), (0, 0, X64_SNOW_Z - 0.041), sg, bevel=0)
        x65_snow_ground(sg)
        x64_pergola_snow()
        pine = bpy.data.materials.get("pine_x")
        if pine: x64_snowify(pine, amt=0.85, lo=0.92, hi=0.99, scale=30.0)
        snow_roof = x64_snow_mat("x64_snow_roof", sparkle=0.6)
        for o in bpy.data.objects:
            if o.name.startswith("x65_house_roof") and o.type == "MESH":
                o.data.materials.clear(); o.data.materials.append(snow_roof)
    else:
        x65_lawn(s)
        x04_house_details(X65_HOUSE["cx"], X65_HOUSE["cy"] - X65_HOUSE["D"] / 2, X65_HOUSE["W"], X65_HOUSE["D"], X65_HOUSE["H"], X65_HOUSE["pitch"], clad=False)
    coll = sprig_lib(); spm = coll.objects[0].data.materials[0]
    if s == 0:
        x62_frost_sprigs(); x64_snowify(spm, amt=0.95, lo=0.15, hi=0.6, scale=40.0)
    elif s == 1:
        T = NT(spm); b = T.b; src = b.inputs["Base Color"].links[0].from_socket; T.l(T.mix(1.0, src, srgb(220, 255, 200), "MULTIPLY"), b.inputs["Base Color"])
    elif s == 3:
        T = NT(spm); b = T.b; src = b.inputs["Base Color"].links[0].from_socket; T.l(T.mix(1.0, src, srgb(255, 236, 190), "MULTIPLY"), b.inputs["Base Color"])
    zb = X64_SNOW_Z if s == 0 else 0.0
    flw = [plain("x65_fl_a", srgb(236, 196, 40), rough=0.7), plain("x65_fl_b", srgb(226, 190, 210), rough=0.7)] if s == 1 else None    # spring: forsythia yellow / pink
    shrubs = X65_SHRUBS + ([(3.4, 6.3, 0.75), (-1.0, 6.5, 0.6), (-6.4, 6.1, 0.85)] if s == 1 else [])      # forsythia in frame, in front of the house
    for k, (x, y, r) in enumerate(shrubs):
        sprig_ball(f"x65_shrub_{k}", (x, y, zb + 0.05), r, density=160, flowers=[flw[k % 2 if k < len(X65_SHRUBS) else 0]] if flw else None, seed=6530 + k, n_fl=90 if flw else 30)
    sprig_hedge("x65_hedge_l", (-7.6, -12.0), (-7.6, 7.2), height=2.0, depth=0.9, density=110, seed=6511)
    sprig_hedge("x65_hedge_b", (-14.0, 7.8), (-4.6, 7.8), height=2.4, depth=1.0, density=110, seed=6512)     # boards r1: open field behind the tree (empty horizon)
    sprig_hedge("x65_hedge_r", (8.5, -12.0), (8.5, 8.2), height=2.7, depth=1.0, density=100, seed=6513)        # boards r2: open field right of the house, above the fence
    sprig_hedge("x65_hedge_br", (8.0, 8.4), (16.0, 8.4), height=2.7, depth=1.0, density=100, seed=6514)
    try:
        fir = import_ph_model("fir_sapling_medium", loc=(0, 0, -200))
        if s == 0:
            done = set()
            for c in fir.children_recursive:
                if c.type == "MESH":
                    for ms in c.material_slots:
                        if ms.material and ms.material.name not in done:
                            x64_snowify(ms.material, 0.95, 0.1, 0.55, 26.0); done.add(ms.material.name)
        for k, (x, y, sc) in enumerate(((-9.0, 10.0, 1.0), (-12.5, 9.0, 1.15), (-7.0, 13.5, 1.2), (-15.5, 12.0, 1.1), (10.5, 10.5, 1.1), (12.5, 4.0, 1.0))):
            instance(fir, (x, y, -0.05), rot=(0, 0, 1.9 * k), scale=sc)
        from mathutils import Vector as _V
        bpy.context.view_layer.update()
        for o_ in bpy.data.objects:                  # boards r2: the multi-sapling model put a fir in front of the house -> keep only the outer belts
            if o_.type == "MESH" and o_.name.startswith("fir_sapling"):
                bb_ = [o_.matrix_world @ _V(c_) for c_ in o_.bound_box]
                cxb = sum(v.x for v in bb_) / 8; cyb = sum(v.y for v in bb_) / 8
                if -6.0 < cxb < 9.0 and -13.0 < cyb < 17.5:
                    o_.hide_render = True
    except Exception as e:
        print("WARN firs X65", e)
    plank_fence("x65_fence_r", (7.6, -12.0), (7.6, 7.2), h=1.6, seed=65)
    if s == 0:
        for o in bpy.data.objects:
            if o.name.startswith("x65_fence") and o.type == "MESH":
                for ms in o.material_slots:
                    if ms.material and not ms.material.name.endswith("_x65s"):
                        m2 = ms.material.copy(); m2.name = ms.material.name + "_x65s"; x64_snowify(m2, 0.95, 0.6, 0.9); ms.material = m2
    try:
        x65_trees(s)
    except Exception as e:
        print("WARN trees X65", e)
    neighbourhood(fences=[], trees=[], houses=[])                       # boards r1: the white neighbour box read as cheap 3D
    if s == 0:
        snow_roof = bpy.data.materials["x64_snow_roof"]
        for o in bpy.data.objects:
            if "roof" in o.name and o.type == "MESH" and not o.name.startswith("x65_"):
                o.data.materials.clear(); o.data.materials.append(snow_roof)
    if s == 2:
        x65_summer_props()
    if s == 3:
        x65_fallen_leaves(); x65_falling_leaves(F)
    hz = ((222, 228, 238), (232, 236, 236), (236, 234, 226), (236, 222, 200))[s]
    for k, (y, d) in enumerate(((30.0, 0.35), (46.0, 0.6))):
        x62_haze(f"x65_haze{k}", y, 160.0, 18.0, -0.2, d, col=hz, strength=1.0)
    fc = ((214, 226, 248), (226, 232, 246), (226, 232, 246), (232, 228, 240))[s]
    gf = area("x65_fill", (-3.0, -10.0, 4.0), (0.0, 0.0, 1.5), 45, 5.0, srgb(*fc)); gf.visible_glossy = False
    tk = area("x65_troj_key", (-2.70, -4.70, 3.15), (-1.70, -3.02, 2.52), 8, 0.7, srgb(255, 244, 230))     # mirror rule for the C1 logo face (hook)
    rc = bpy.data.collections.new("x65_key_receivers")
    for c in bpy.data.objects["INST_TROJAK_C1"].children_recursive:
        if c.type == "MESH": rc.objects.link(c)
    tk.light_linking.receiver_collection = rc
    pcm = powder_coat_macro()
    for c in bpy.data.objects["INST_TROJAK_C1"].children_recursive:
        if c.type == "MESH":
            for ms in c.material_slots: ms.material = pcm
    S.frame_start, S.frame_end = 1, X65_END
    path = smooth_path(hermite_path(X65_WP, X65_END), 6.0)
    def y_of(loc, tgt, lens, p_):
        fw = (tgt - loc).normalized(); r_ = fw.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(fw); d_ = p_ - loc
        return 960.0 - 960.0 * (d_.dot(u_) / d_.dot(fw)) * lens / 18.0
    out, sh = [], []
    for f, (loc, tgt, lens) in enumerate(path, start=1):          # level aim (verticals 0 deg) on the wide part, framing kept by shift_y
        w = _x16_e(f, (40.0, 110.0))
        hz_ = math.hypot(tgt.x - loc.x, tgt.y - loc.y)
        lvl = Vector((tgt.x, tgt.y, loc.z))
        t2 = tgt.lerp(lvl, w)
        out.append((loc, t2, lens)); sh.append(((960.0 - y_of(loc, t2, lens, tgt)) / 1920.0) * (1.0 if w > 0 else 0.0))
    baked_camera(out, fstop=5.6)
    cam = S.camera
    for f, sv in enumerate(sh, start=1):
        cam.data.shift_y = sv; cam.data.keyframe_insert("shift_y", frame=f)
    for f, fs in ((1, 3.2), (60, 5.6), (120, 8.0), (450, 8.0)):
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.3


XSHOTS["X65"] = shot_X65; XEXPO["X65"] = 0.0; XBAKED.add("X65")
