# Xmas series shots (PLAN_XMAS.md, 22.12.2026 - 04.01.2027). Executed inside wood_scenes.py (shares all its helpers):
#   blender -b -P wood_scenes.py -- --shot X13 --start 1 --end 495 --w 1080 --h 1920 --spp 48 --out DIR
# Every shot registers itself in XSHOTS; per-frame label anchors (1080x1920 px, y from top) in XTAGS (--tags out.json).
# RIVON geometry: only FL.build_pergola (exact STEP meshes from videos/rivon_film/cad, layout.json - 0 collisions).

XSHOTS, XTAGS, XEXPO, XBAKED = {}, {}, {}, set()


def day_sun(energy=4.4, elev=36.0, az=235.0, sky_strength=0.14, col=(255, 236, 214)):
    """Bright late-morning sun (warm-neutral, ~5000 K), Nishita sky for camera rays, HDRI for soft fill."""
    world("brick_factory_01", 0.55, rot_deg=60, sky=dict(sky_type="NISHITA", sun_elevation=math.radians(elev), sun_rotation=math.radians(az - 90),
                                                          altitude=200.0, air_density=1.0, dust_density=1.2, _strength=sky_strength, sun_disc=False))
    return sun(energy, elev, az, color=srgb(*col), angle=1.4)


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


def baked_camera(path, fstop=5.6, sensor=36):
    """One key per frame (LINEAR) from hermite_path; rotation via track quat with euler continuity."""
    cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); FL.link(cam, COL); S.camera = cam
    cam.data.sensor_width = sensor; cam.data.clip_start = 0.01
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop; cam.data.dof.aperture_blades = 7
    foc = bpy.data.objects.new("FOCUS", None); FL.link(foc, COL); cam.data.dof.focus_object = foc
    prev = None
    for f, (loc, tgt, lens) in enumerate(path, start=1):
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
    oak = wood("oak_tbl", OAK, seed=0.21, rough_side=0.55) if "OAK" in globals() else plain("oak_tbl", srgb(150, 112, 74), 0.55)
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
X13_END = 495
X13_WP = [  # frame, camera, target, lens
    (1,   (3.30, -7.60, 1.95), (-0.60, -1.60, 1.25), 26.0),   # hook: already gliding in toward the front-left corner
    (70,  (0.10, -5.40, 0.95), (-1.45, -2.80, 0.55), 30.0),
    (112, (-1.02, -4.12, 0.40), (-1.70, -2.99, 0.13), 40.0),  # Stopa C1, low on the lawn edge
    (158, (-1.12, -4.05, 0.52), (-1.70, -2.99, 0.20), 40.0),  #   slow drift while the label reads
    (214, (-0.98, -4.10, 2.12), (-1.70, -2.99, 2.42), 40.0),  # crane up the post to Trojak 3D C1 (logo face -Y)
    (262, (-0.86, -4.02, 2.24), (-1.70, -2.99, 2.47), 40.0),  #   slow drift while the label reads
    (318, (-0.75, -2.10, 2.02), (-1.66, -0.96, 2.52), 34.0),  # under the end beam (bottom 2.50) into the frame: Mocowanie belek 2
    (366, (-0.70, -1.80, 2.04), (-1.66, -0.80, 2.53), 34.0),  #   slow drift along the long beam
    (440, (0.45, -7.60, 1.30), (0.00, 0.20, 1.50), 24.0),     # pull back out of the front opening to the hero view
    (495, (0.47, -7.90, 1.30), (0.00, 0.20, 1.50), 24.0),     # near-hold drift under the logo
]


def shot_X13():
    day_sun(4.6, 36.0, 228.0)
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), mown_lawn("mown_lawn_x13"), bevel=0)
    styled_pergola(0.37)
    # terrace: slabs around the pergola, kerb, table set
    rbox("x_terrace", (4.4, 7.0, 0.08), (0.0, 0.0, -0.0405), pbr("slabs_x13", "large_floor_tiles_02", scale=1.6, tint=srgb(250, 244, 236), val=1.6, sat=0.5, bump=0.35), bevel=0.004)
    rbox("x_edge", (4.56, 7.16, 0.06), (0.0, 0.0, -0.052), plain("x_edge_m", srgb(140, 138, 134), 0.8, noise_bump=0.4), bevel=0.003)
    oak_table(0.15, 0.4)
    # house set back on the left, at an angle; neighbours close the horizon
    polish_house("x_house", 5.4, 12.8, 18.0, W=11.0, D=9.0,
                 openings=[(-3.6, 0.9, 1.4, 1.5), (3.8, 0.9, 1.6, 1.5), (-3.4, 3.35, 1.5, 1.45), (0.2, 3.35, 2.0, 1.45), (3.6, 3.35, 1.5, 1.45)],
                 door=(0.2, 0.02, 3.2, 2.3), furnish=True)
    neighbourhood(fences=[((-11.0, -18.0), (-11.0, 22.0)), ((11.5, 22.0), (11.5, -18.0)), ((-11.0, 22.5), (11.5, 22.5))],
                  trees=[(-13.5, -8.0, 1.2), (-14.0, 4.0, 1.3), (-13.0, 14.0, 1.1), (14.0, -9.0, 1.2), (14.5, 3.0, 1.1), (13.5, 13.0, 1.3),
                         (4.0, 25.0, 1.2), (9.0, 26.0, 1.1), (-2.0, 27.0, 1.3), (16.5, -16.0, 1.2)],
                  houses=[(-22.0, 6.0, -90.0), (-6.0, 34.0, 180.0)])
    sprig_hedge("x_hedge_r", (-8.6, -12.0), (-8.6, 20.0), height=1.8, depth=0.85, density=120, seed=71)
    sprig_hedge("x_hedge_b", (1.0, 20.5), (-8.6, 20.5), height=1.8, depth=0.85, density=120, seed=72)
    flw = [plain("x_fl_a", srgb(236, 232, 222), rough=0.7), plain("x_fl_b", srgb(196, 206, 232), rough=0.7)]
    for k, (x, y) in enumerate(((-4.4, -2.6), (-4.6, -0.4), (-4.4, 1.8), (4.3, 3.6))):
        sprig_ball(f"x_hydr_{k}", (x, y, 0.1), 0.48, density=150, flowers=[flw[k % 2]], seed=80 + k)
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -100))
        for k, (x, y, sc) in enumerate(((-6.8, 9.0, 1.2), (8.6, 2.0, 1.1), (-6.0, -12.5, 1.0))):
            instance(tr, (x, y, 0), rot=(0, 0, k * 2.3), scale=sc)
    except Exception as e:
        print("WARN trees X13", e)
    # real blades where the camera is low (front lawn strip) - never on the terrace
    lawn_grass(-0.6, -5.0, 3.2, 1.45, 0, 131, avoid=[(0.0, 0.0, 2.32, 3.62)], density=2000.0)
    lawn_grass(0.5, -8.6, 4.5, 2.2, 0, 132, avoid=[(0.0, 0.0, 2.32, 3.62)], density=900.0)
    for k, (cx, cy, rx, ry) in enumerate(((-4.7, 1.5, 2.35, 8.0), (4.7, 1.5, 2.35, 8.0), (0.0, 6.6, 2.4, 2.9))):   # no flat "carpet" behind the terrace
        lawn_grass(cx, cy, rx, ry, 0, 140 + k, avoid=[(0.0, 0.0, 2.32, 3.62)], density=650.0)
    gf = area("x_fill", (0.4, -6.5, 2.0), (-1.7, -2.95, 1.4), 380, 2.5, srgb(246, 244, 240))   # soft neutral bounce on the logo faces
    gf.visible_glossy = False
    S.frame_start, S.frame_end = 1, X13_END
    baked_camera(hermite_path(X13_WP, X13_END), fstop=5.0)


def tags_X13(path_out):
    # anchor points on the parts' camera-facing faces (world metres, from layout.json + STEP extents)
    pts = {"stopa": (-1.700, -3.012, 0.085),        # front face of the Stopa C1 sleeve
           "trojak": (-1.700, -3.010, 2.440),       # logo face of Trojak 3D C1
           "mocow": (-1.640, -1.015, 2.560)}        # Mocowanie belek 2 L_3 plate on the inner face of the long beam
    anchors_to_json(pts, X13_END, path_out)


XSHOTS["X13"] = shot_X13; XTAGS["X13"] = tags_X13; XEXPO["X13"] = 0.15; XBAKED.add("X13")
