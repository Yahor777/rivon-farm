"""RIVON Akademia — timber scenes (RVN-0001 "3 pytania do sprzedawcy drewna" and later wood topics).

blender -b -P wood_scenes.py -- --shot A --start 1 --end 140 --w 1080 --h 1920 --spp 128 --out DIR [--still] [--lcd 18]
Shots (30 fps, frame ranges from the recorded voice):
  A 1-140  timber yard: packets of planed pine beams on bearers under a timber shed, low raking sun, slow push-in to the ends
  B 1-76   moisture meter lying on the bench, pins pressed into the side face of a beam (touch f35), LCD reading (--lcd, default 18)
  C 1-184  wet -> dry time-lapse IN a structure (garden frame, no RIVON parts): wet beam dries, check opens, twist vs a straight
           neighbour (done ~f170)
  D 1-92   digital calipers close on a planed beam's section, LCD counts to the reading (--lcd, default 94.0)
  E 1-140  planed 94x94 beam slides (supported on an offcut) into the arm of the real RIVON Trojak 3D, seats ~f95 and holds
  F 1-214  impregnation: pine sections, pressure-treated (all sapwood) vs dip-treated (3-4 mm skin), 3/4 orbit + focus pull
  G 1-145  closing beauty: the validated film pergola (exact STEP parts, screws in every hole), garden, slow pull-back
Poly Haven (CC0) assets: studio/SCENES/akademia_wood/assets.txt, fetched by studio/AUTOMATION/ph_get.py into $PH_CACHE.
HDRIs are used for lighting/reflections only (camera rays see the procedural sky or the built set, never the photo).
Geometry of RIVON parts comes only from videos/rivon_film/cad (never edited; only material/light/camera here).
Timber species: Scots pine everywhere (sapwood pale, heartwood red-brown) - matches the impregnation sources (pine)."""
import os, sys, math, argparse, random
from pathlib import Path
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "videos" / "rivon_film"))
import film_lib as FL

ap = argparse.ArgumentParser()
ap.add_argument("--shot", required=True); ap.add_argument("--start", type=int, default=1); ap.add_argument("--end", type=int, default=1)
ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=128)
ap.add_argument("--out", required=True); ap.add_argument("--lcd", default=""); ap.add_argument("--still", action="store_true")
ap.add_argument("--adaptive", type=float, default=0.02, help="adaptive sampling threshold (lower = less noise/flicker)")
ap.add_argument("--min-spp", type=int, default=0, help="adaptive sampling minimum samples")
ap.add_argument("--hq-denoise", action="store_true", help="OIDN with albedo+normal passes, prefilter ACCURATE (temporal stability)")
ap.add_argument("--tags", default="", help="shot F only: write per-frame 1080x1920 screen positions of the sample tag points to this JSON and exit")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
COL = FL.collection("WOOD")
BEAM = 0.094          # planed section 94 x 94 mm (fits the Trojak socket: 96 mm clear inside, 1 mm play per side)
PH = Path(os.environ.get("PH_CACHE", "/home/claude/ph_cache"))
RNG = random.Random(7)
EXPOSURE = float(os.environ.get("WOOD_EXPOSURE", "0"))
AREA_SCALE = 0.25          # calibrated: key + window + fill land a ~70 % albedo surface near 0.8 linear


def ph_tex(pid, kind, res="2k"):
    p = PH / "tex" / f"{pid}_{res}_{kind}.jpg"
    if not p.exists():
        raise FileNotFoundError(f"{p} missing - run studio/AUTOMATION/ph_get.py studio/SCENES/akademia_wood/assets.txt $PH_CACHE")
    return bpy.data.images.load(str(p), check_existing=True)



# ------------------------------------------------------------------ node helpers
class NT:
    """Tiny node-building helper around a material node tree."""
    def __init__(self, m):
        self.m = m; self.nt = m.node_tree; self.N = self.nt.nodes
        self.b = self.N.get("Principled BSDF")

    def n(self, kind, **kw):
        nd = self.N.new(kind)
        for k, v in kw.items():
            if k.startswith("_"):
                nd.inputs[int(k[1:])].default_value = v
            elif k in nd.inputs and not hasattr(nd, k):
                nd.inputs[k].default_value = v
            else:
                setattr(nd, k, v)
        return nd

    def l(self, a, b):
        self.nt.links.new(a, b); return b

    def math(self, op, a, b=None, c=None, clamp=False):
        nd = self.N.new("ShaderNodeMath"); nd.operation = op; nd.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                self.l(v, nd.inputs[i])
        return nd.outputs[0]

    def mix(self, fac, a, b, blend="MIX"):
        nd = self.N.new("ShaderNodeMix"); nd.data_type = "RGBA"; nd.blend_type = blend
        for sock, v in ((nd.inputs[0], fac), (nd.inputs[6], a), (nd.inputs[7], b)):
            if isinstance(v, (int, float)):
                sock.default_value = v
            elif isinstance(v, tuple):
                sock.default_value = v if len(v) == 4 else v + (1,)
            else:
                self.l(v, sock)
        return nd.outputs[2]

    def mixf(self, fac, a, b):
        nd = self.N.new("ShaderNodeMix"); nd.data_type = "FLOAT"
        for sock, v in ((nd.inputs[0], fac), (nd.inputs[2], a), (nd.inputs[3], b)):
            if isinstance(v, (int, float)):
                sock.default_value = v
            else:
                self.l(v, sock)
        return nd.outputs[0]

    def maprange(self, v, a, b, c=0.0, d=1.0, interp="LINEAR"):
        nd = self.N.new("ShaderNodeMapRange"); nd.interpolation_type = interp
        nd.inputs[1].default_value = a; nd.inputs[2].default_value = b; nd.inputs[3].default_value = c; nd.inputs[4].default_value = d
        self.l(v, nd.inputs[0]); return nd.outputs[0]

    def ramp(self, v, stops):
        nd = self.N.new("ShaderNodeValToRGB"); el = nd.color_ramp.elements
        el[0].position, el[0].color = stops[0][0], stops[0][1] + (1,)
        el[1].position, el[1].color = stops[-1][0], stops[-1][1] + (1,)
        for p, c in stops[1:-1]:
            e = el.new(p); e.color = c + (1,)
        self.l(v, nd.inputs[0]); return nd.outputs[0]

    def noise(self, vec, scale, detail=2.0, rough=0.5, dim="3D"):
        nd = self.N.new("ShaderNodeTexNoise"); nd.noise_dimensions = dim
        nd.inputs["Scale"].default_value = scale; nd.inputs["Detail"].default_value = detail; nd.inputs["Roughness"].default_value = rough
        if vec is not None:
            self.l(vec, nd.inputs["Vector"])
        return nd

    def img(self, image, vec, cs="sRGB", proj="FLAT", interp="Linear"):
        t = self.N.new("ShaderNodeTexImage"); t.image = image; t.image.colorspace_settings.name = cs
        t.projection = proj; t.interpolation = interp
        if proj == "BOX":
            t.projection_blend = 0.25
        if vec is not None:
            self.l(vec, t.inputs[0])
        return t

    def comb(self, x, y, z=0.0):
        nd = self.N.new("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)):
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                self.l(v, nd.inputs[i])
        return nd.outputs[0]

    def vmath(self, op, a, b):
        nd = self.N.new("ShaderNodeVectorMath"); nd.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, tuple):
                nd.inputs[i].default_value = v
            else:
                self.l(v, nd.inputs[i])
        return nd


def new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, NT(m)


def srgb(r, g, b):
    f = lambda c: (c / 255.0) ** 2.2
    return (f(r), f(g), f(b))


# ------------------------------------------------------------------ wood

PINE = dict(early=srgb(230, 202, 152), late=srgb(210, 166, 108), knot=srgb(118, 78, 46),
            end_early=srgb(218, 190, 146), end_late=srgb(188, 150, 102),
            heart=srgb(240, 226, 206))       # multiplier for heartwood (red-brown, darker)


def wood(name, pal=PINE, ring_w=0.0040, rough_side=0.52, tile=0.9, img="coated_pine", seed=0.0, pith=None, saw_marks=0.3,
         lo=0.012, hi=0.10, heart_r=None, checks=True, end_dust=True):
    """Planed Scots pine. Side faces: scanned pine (Poly Haven coated_pine) remapped to fresh pine colours, fibres along
    the object Z (long) axis. End faces: growth rings around an off-centre pith (per board), irregular ring widths, real
    latewood bands (~30 % of each ring, sharp outer edge), crosscut saw marks, red-brown heartwood core (also visible on
    the side faces where the core reaches them), radial drying checks on some ends, light greying/dust and an odd crayon
    mark on a few ends. Per-board colour variation. heart_r: heartwood radius (m) or None = random per board."""
    m, T = new_mat(name); b = T.b
    tc = T.n("ShaderNodeTexCoord"); oi = T.n("ShaderNodeObjectInfo")
    P = tc.outputs["Object"]; Nn = tc.outputs["Normal"]
    sp = T.n("ShaderNodeSeparateXYZ"); T.l(P, sp.inputs[0])
    sn = T.n("ShaderNodeSeparateXYZ"); T.l(Nn, sn.inputs[0])
    x, y, z = sp.outputs
    anx, any_, anz = (T.math("ABSOLUTE", s) for s in sn.outputs)
    r = oi.outputs["Random"]
    rr = T.math("ADD", r, seed)
    r2 = T.math("FRACT", T.math("MULTIPLY", rr, 7.137)); r3 = T.math("FRACT", T.math("MULTIPLY", rr, 3.711))
    r4 = T.math("FRACT", T.math("MULTIPLY", rr, 11.31)); r5 = T.math("FRACT", T.math("MULTIPLY", rr, 5.97))
    # ---- pith & distance (shared by end grain rings and heartwood on all faces)
    if pith is None:
        # pith mostly OUTSIDE the 94 mm section (as in KVH/C24 beams cut from larger logs): rings show as arcs
        pa = T.math("MULTIPLY", r2, 6.2832); pr_ = T.math("MULTIPLY_ADD", r3, 0.085, 0.052)
        px = T.math("MULTIPLY", pr_, T.math("COSINE", pa)); py = T.math("MULTIPLY", pr_, T.math("SINE", pa))
    else:
        px, py = pith
    dx = T.math("SUBTRACT", x, px); dy = T.math("SUBTRACT", y, py)
    dy = T.math("MULTIPLY", dy, T.math("MULTIPLY_ADD", r3, 0.2, 0.92))      # slightly elliptic rings
    d0 = T.vmath("LENGTH", T.comb(dx, dy), (0, 0, 0)).outputs["Value"]
    nlow = T.noise(P, 6.0, 2.0, 0.5)
    nhi = T.noise(P, 90.0, 3.0, 0.6)
    d = T.math("MULTIPLY_ADD", nlow.outputs["Fac"], 0.010, d0)
    d = T.math("MULTIPLY_ADD", nhi.outputs["Fac"], 0.0007, d)
    # heartwood: radius per board (or given), ragged, follows the rings
    hr = T.math("MULTIPLY_ADD", r4, 0.04, 0.03) if heart_r is None else heart_r
    hn = T.noise(P, 30.0, 3.0, 0.6)
    hn2_ = T.noise(P, 28.0, 2.0, 0.5)
    hd = T.math("MULTIPLY_ADD", T.math("SUBTRACT", hn.outputs["Fac"], 0.5), 0.005,
                T.math("MULTIPLY_ADD", T.math("SUBTRACT", hn2_.outputs["Fac"], 0.5), 0.016, T.math("SUBTRACT", d, 0.005)))
    heart = T.maprange(T.math("SUBTRACT", hd, hr), 0.004, -0.004)           # 1 inside the core, soft ~8 mm transition
    heart.node.name = "HEART"
    # ---- side grain (scanned): u along length, v across the face
    xface = T.math("GREATER_THAN", anx, any_)
    v = T.mixf(xface, x, y)
    u = T.math("MULTIPLY_ADD", z, 1.0 / tile, T.math("MULTIPLY", rr, 13.7))
    vv = T.math("MULTIPLY_ADD", v, 1.0 / tile, T.math("MULTIPLY", r2, 5.3))
    uv = T.comb(u, vv)
    im = T.img(ph_tex(img, "diff"), uv)
    bw = T.n("ShaderNodeRGBToBW"); T.l(im.outputs[0], bw.inputs[0])
    sval = T.maprange(bw.outputs[0], lo, hi)
    side = T.ramp(sval, [(0.0, pal["knot"]), (0.22, pal["late"]), (0.55, tuple(0.5 * (a + c) for a, c in zip(pal["late"], pal["early"]))), (1.0, pal["early"])])
    # ---- end grain (procedural rings)
    wn = T.noise(T.comb(T.math("MULTIPLY", d, 40.0), rr, 0.0), 1.0, 1.0, 0.5)
    rw = T.math("MULTIPLY", T.math("MULTIPLY_ADD", wn.outputs["Fac"], 0.9, 0.55), ring_w)
    ph = T.math("FRACT", T.math("DIVIDE", d, rw))
    late = T.math("MULTIPLY", T.maprange(ph, 0.6, 0.88, 0.0, 0.85, "SMOOTHSTEP"), T.maprange(ph, 1.0, 0.96, 0.0, 1.0))
    end = T.mix(late, pal["end_early"], pal["end_late"])
    knd = T.noise(P, 40.0, 4.0, 0.6)
    end = T.mix(T.maprange(knd.outputs["Fac"], 0.3, 0.7, 0.0, 0.16), end, pal["end_late"])
    endmask = T.maprange(anz, 0.6, 0.85)
    if checks:   # radial drying checks on ~40 % of the ends: thin dark wedges from the outside toward the pith
        ang = T.math("ARCTAN2", dy, dx)
        ck = T.math("POWER", T.math("MAXIMUM", T.math("SINE", T.math("MULTIPLY_ADD", ang, 3.0, T.math("MULTIPLY", r5, 40.0))), 0.0), 900.0)
        ck = T.math("MULTIPLY", ck, T.maprange(d0, 0.012, 0.03))
        ck = T.math("MULTIPLY", ck, T.math("GREATER_THAN", r5, 0.72))
        end = T.mix(T.math("MULTIPLY", T.math("MINIMUM", ck, 1.0), 0.7), end, srgb(120, 92, 64))
    if end_dust:  # light greying / fine dust on ~30 % of ends, crayon mark on ~8 %
        dn = T.noise(P, 18.0, 3.0, 0.6)
        dm = T.math("MULTIPLY", T.maprange(dn.outputs["Fac"], 0.4, 0.75, 0.0, 0.35), T.math("GREATER_THAN", r4, 0.7))
        end = T.mix(dm, end, srgb(196, 184, 168))
        cn = T.noise(P, 60.0, 4.0, 0.7)
        cm = T.math("MULTIPLY", T.math("MULTIPLY", T.math("GREATER_THAN", cn.outputs["Fac"], 0.55),
                                        T.math("LESS_THAN", T.math("ABSOLUTE", T.math("SUBTRACT", y, T.math("MULTIPLY_ADD", r2, 0.04, -0.02))), 0.007)),
                     T.math("GREATER_THAN", r, 0.92))
        end = T.mix(cm, end, srgb(40, 86, 170))
    col = T.mix(endmask, side, end)
    col = T.mix(heart, col, T.mix(1.0, col, pal["heart"], "MULTIPLY"))      # red-brown heartwood on ends AND sides
    # per-board variation (hue/sat/value) +-8 % value
    hsv = T.n("ShaderNodeHueSaturation")
    T.l(T.math("MULTIPLY_ADD", r, 0.022, 0.489), hsv.inputs["Hue"])
    T.l(T.math("MULTIPLY_ADD", r2, 0.22, 0.90), hsv.inputs["Saturation"])
    T.l(T.math("MULTIPLY_ADD", r3, 0.16, 0.92), hsv.inputs["Value"])
    T.l(col, hsv.inputs["Color"]); hsv.name = "WOOD_COL"
    T.l(hsv.outputs[0], b.inputs["Base Color"])
    rimg = T.img(ph_tex(img, "rough"), uv, cs="Non-Color")
    rside = T.maprange(rimg.outputs[0], 0.0, 1.0, rough_side - 0.08, rough_side + 0.12)
    rough = T.mixf(endmask, rside, 0.84)
    T.l(rough, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.45
    sawv = T.math("ADD", T.math("MULTIPLY", x, 0.8), T.math("MULTIPLY", y, 0.6))
    sawn = T.noise(T.comb(T.math("MULTIPLY", sawv, 900.0), T.math("MULTIPLY", rr, 50.0), 0.0), 1.0, 2.0, 0.5)
    hside = T.math("MULTIPLY", sval, 0.5)
    hend = T.math("ADD", T.math("MULTIPLY", late, 0.35), T.math("MULTIPLY", sawn.outputs["Fac"], saw_marks))
    h = T.mixf(endmask, hside, hend); hn2 = h.node; hn2.name = "HEIGHT"
    bump = T.n("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.22; bump.inputs["Distance"].default_value = 0.0004
    T.l(h, bump.inputs["Height"]); T.l(bump.outputs[0], b.inputs["Normal"])
    return m


OAK = dict(early=srgb(176, 132, 88), late=srgb(138, 96, 58), knot=srgb(138, 96, 58),
           end_early=srgb(160, 116, 74), end_late=srgb(120, 80, 46), heart=srgb(255, 255, 255))



def base_src(m):
    return m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].links[0].from_socket


# ------------------------------------------------------------------ geometry
def beam_mesh(name, L, w=BEAM, h=None, r=0.0022, n_top=1, n_len=1, corner_seg=3):
    """Closed beam mesh, long axis = local Z (-L/2..L/2), section w x h with rounded arrises (radius r).
    Flat faces stay flat-shaded via extra vertices next to the arcs. n_top: subdivisions across the top face,
    n_len: subdivisions along the length (for twist / crack)."""
    h = h or w
    hx, hy = w / 2, h / 2
    pts = []
    corners = [((hx - r, hy - r), 0), ((-hx + r, hy - r), 90), ((-hx + r, -hy + r), 180), ((hx - r, -hy + r), 270)]
    eps = min(0.0008, r * 0.4)
    for ci, ((cx, cy), a0) in enumerate(corners):
        for k in range(corner_seg + 1):
            a = math.radians(a0 + 90.0 * k / corner_seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        # flat side to the next corner
        p0 = np.array(pts[-1]); nxt = corners[(ci + 1) % 4]
        a1 = math.radians(nxt[1]); p1 = np.array((nxt[0][0] + r * math.cos(a1), nxt[0][1] + r * math.sin(a1)))
        dvec = (p1 - p0); Ls = np.linalg.norm(dvec); dvec /= Ls
        ns = n_top if ci == 0 else 1                       # corner 0 -> 1 is the top face (+Y)
        inner = [eps] + [eps + (Ls - 2 * eps) * i / ns for i in range(1, ns)] + [Ls - eps]
        for t in inner:
            pts.append(tuple(p0 + dvec * t))
    ring = np.array(pts); nr = len(ring)
    zs = np.linspace(-L / 2, L / 2, n_len + 1)
    V = np.zeros(((n_len + 1) * nr, 3))
    for j, zz in enumerate(zs):
        V[j * nr:(j + 1) * nr, :2] = ring; V[j * nr:(j + 1) * nr, 2] = zz
    F = []
    for j in range(n_len):
        for i in range(nr):
            a, bb = j * nr + i, j * nr + (i + 1) % nr
            F.append([a, bb, bb + nr, a + nr])
    F.append(list(range(nr))[::-1]); F.append([n_len * nr + i for i in range(nr)])
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F); me.update()
    for p in me.polygons:
        p.use_smooth = len(p.vertices) == 4
    return me


def beam(name, length, loc, mat, rot=(0, math.radians(90), 0), coll=None, **kw):
    """Long axis = object Z (so end grain shows rings), rotated to lie along world X by default."""
    me = beam_mesh(name, length, **kw); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); ob.location = loc; ob.rotation_euler = rot; FL.link(ob, coll or COL)
    return ob


def rbox(name, size, loc, mat, bevel=0.003, seg=3, rot=(0, 0, 0), coll=None):
    ob = FL.box(name, size, loc, mat, coll or COL, bevel=0)
    ob.rotation_euler = rot
    if bevel:
        bv = ob.modifiers.new("bev", "BEVEL"); bv.width = bevel; bv.segments = seg; bv.limit_method = "ANGLE"
        bv.harden_normals = False
        for p in ob.data.polygons:
            p.use_smooth = True
        ob.data.set_sharp_from_angle(angle=math.radians(35)) if hasattr(ob.data, "set_sharp_from_angle") else None
    return ob


def import_ph_model(pid, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, res="1k"):
    p = PH / "models" / f"{pid}_{res}" / f"{pid}_{res}.gltf"
    if not p.exists():
        raise FileNotFoundError(f"{p} missing - run ph_get.py")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(p))
    new = [o for o in bpy.data.objects if o not in before]
    for o in list(new):
        if o.type not in ("MESH", "EMPTY") or any(k in o.name.lower() for k in ("graffiti", "icosphere", "wgt", "ctrl", "tgt_", "def_")):
            new.remove(o); bpy.data.objects.remove(o, do_unlink=True)
    root = bpy.data.objects.new(f"PH_{pid}", None); FL.link(root, COL)
    for o in new:
        FL.link(o, COL)
        if o.parent is None:
            o.parent = root
    root.location = loc; root.rotation_euler = rot; root.scale = (scale,) * 3
    return root


def instance(root, loc, rot=(0, 0, 0), scale=1.0):
    """Linked duplicate of an imported model hierarchy."""
    nr = bpy.data.objects.new(root.name + "_i", None); FL.link(nr, COL)
    def dup(o, parent):
        for c in o.children:
            d = c.copy(); FL.link(d, COL); d.parent = parent; d.matrix_parent_inverse = c.matrix_parent_inverse.copy(); dup(c, d)
    dup(root, nr)
    nr.location = loc; nr.rotation_euler = rot; nr.scale = (scale,) * 3
    return nr



# ------------------------------------------------------------------ materials (other)
def pbr(name, pid, scale=1.0, tint=None, rough_add=0.0, bump=0.4, proj="BOX", val=1.0, sat=1.0, rot_y=0.0, hue=0.5):
    m, T = new_mat(name); b = T.b
    tc = T.n("ShaderNodeTexCoord")
    mp = T.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / scale,) * 3
    mp.inputs["Rotation"].default_value = (0, math.radians(rot_y), 0)
    T.l(tc.outputs["Object"], mp.inputs[0])
    d = T.img(ph_tex(pid, "diff"), mp.outputs[0], proj=proj)
    col = d.outputs[0]
    if tint:
        col = T.mix(1.0, col, tint, "MULTIPLY")
    if val != 1.0 or sat != 1.0 or hue != 0.5:
        hs = T.n("ShaderNodeHueSaturation"); hs.inputs["Value"].default_value = val; hs.inputs["Saturation"].default_value = sat
        hs.inputs["Hue"].default_value = hue
        T.l(col, hs.inputs["Color"]); col = hs.outputs[0]
    T.l(col, b.inputs["Base Color"])
    rg = T.img(ph_tex(pid, "rough"), mp.outputs[0], cs="Non-Color", proj=proj)
    T.l(T.math("ADD", rg.outputs[0], rough_add, clamp=True), b.inputs["Roughness"])
    if bump:
        bw = T.n("ShaderNodeRGBToBW"); T.l(d.outputs[0], bw.inputs[0])
        bp = T.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.002 * scale
        T.l(bw.outputs[0], bp.inputs["Height"]); T.l(bp.outputs[0], b.inputs["Normal"])
    return m


def plain(name, col, rough=0.5, metal=0.0, spec=0.5, coat=0.0, noise_bump=0.0, emis=None, noise_scale=700.0, col_var=0.0):
    m, T = new_mat(name); b = T.b
    b.inputs["Base Color"].default_value = col + (1,) if len(col) == 3 else col
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if coat:
        b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.08
    if noise_bump or col_var:
        tc = T.n("ShaderNodeTexCoord"); nz = T.noise(tc.outputs["Object"], noise_scale, 4.0, 0.6)
        if noise_bump:
            bp = T.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = noise_bump; bp.inputs["Distance"].default_value = 0.0002
            T.l(nz.outputs["Fac"], bp.inputs["Height"]); T.l(bp.outputs[0], b.inputs["Normal"])
            rr = T.maprange(nz.outputs["Fac"], 0.3, 0.7, rough * 0.85, rough * 1.15); T.l(rr, b.inputs["Roughness"])
        if col_var:
            n2 = T.noise(tc.outputs["Object"], noise_scale / 60.0, 3.0, 0.6)
            c = T.mix(T.maprange(n2.outputs["Fac"], 0.3, 0.7, 0.0, col_var), col, tuple(v * 0.6 for v in col[:3]))
            T.l(c, b.inputs["Base Color"])
    if emis:
        b.inputs["Emission Color"].default_value = emis[0] + (1,); b.inputs["Emission Strength"].default_value = emis[1]
    return m


def emission(name, col, strength):
    return FL.mat_emission(name, col + (1,), strength)


def powder_coat(neutral=False):
    """RAL 9005 jet black powder coat: base ~ sRGB 0.035, satin (rough ~0.5), faint orange peel, a trace of dust on
    upward faces. Edge softening is shading-only (Bevel node) - the STEP geometry is never modified."""
    m, T = new_mat("RIVON_RAL9005_powder"); b = T.b
    b.inputs["Base Color"].default_value = (0.0028, 0.0028, 0.0030, 1) if not neutral else (0.0012, 0.0022, 0.0040, 1)
    if neutral:
        b.inputs["Specular Tint"].default_value = (0.52, 0.76, 1.0, 1)
        b.inputs["Specular IOR Level"].default_value = 0.22 if neutral != 2 else 0.12   # satin: less sky/sun sheen, reads RAL 9005 black
        if neutral == 2:                                         # outdoor golden sun: stronger neutralisation of the warm sheen
            b.inputs["Specular Tint"].default_value = (0.56, 0.78, 1.0, 1)
    b.inputs["Metallic"].default_value = 0.0; b.inputs["Specular IOR Level"].default_value = 0.42
    if neutral == 2:                                             # RVN-0013 QA r2: upward faces mirrored the sky (grey) - satin really satin
        b.inputs["Specular IOR Level"].default_value = 0.20
    tc = T.n("ShaderNodeTexCoord")
    peel = T.noise(tc.outputs["Object"], 420.0, 3.0, 0.55)
    fine = T.noise(tc.outputs["Object"], 2600.0, 2.0, 0.5)
    rr = T.maprange(fine.outputs["Fac"], 0.3, 0.7, 0.46, 0.56) if not neutral else (T.maprange(fine.outputs["Fac"], 0.3, 0.7, 0.28, 0.34) if neutral != 2 else T.maprange(fine.outputs["Fac"], 0.3, 0.7, 0.40, 0.48))
    # dust: faint, only on faces pointing up (world normal z), patchy
    geo = T.n("ShaderNodeNewGeometry"); sz = T.n("ShaderNodeSeparateXYZ"); T.l(geo.outputs["Normal"], sz.inputs[0])
    up = T.maprange(sz.outputs[2], 0.8, 1.0)
    dn = T.noise(tc.outputs["Object"], 60.0, 4.0, 0.7)
    dm = T.math("MULTIPLY", up, T.maprange(dn.outputs["Fac"], 0.55, 0.8, 0.0, 0.35))
    T.l(T.mix(dm, b.inputs["Base Color"].default_value[:], srgb(150, 140, 128) if not neutral else srgb(140, 140, 140)), b.inputs["Base Color"])
    T.l(T.mixf(dm, rr, 0.85), b.inputs["Roughness"])
    bp = T.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12; bp.inputs["Distance"].default_value = 0.0002
    T.l(peel.outputs["Fac"], bp.inputs["Height"])
    bv = T.n("ShaderNodeBevel"); bv.samples = 4; bv.inputs["Radius"].default_value = 0.0007
    T.l(bv.outputs[0], bp.inputs["Normal"]); T.l(bp.outputs[0], b.inputs["Normal"])
    return m



# ------------------------------------------------------------------ light / world / camera
def world(hdri, strength=0.8, rot_deg=0.0, cam_col=None, sky=None, clamp=None):
    """HDRI lights the scene; camera rays see cam_col or a procedural sky - never the photo."""
    w = bpy.data.worlds.new("world"); S.world = w; w.use_nodes = True
    nt = w.node_tree; N = nt.nodes; Lk = nt.links.new
    out = N["World Output"]; bg = N["Background"]
    env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(str(PH / "hdri" / f"{hdri}_1k.hdr"), check_existing=True)
    mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot_deg))
    Lk(tc.outputs["Generated"], mp.inputs[0]); Lk(mp.outputs[0], env.inputs[0]); Lk(env.outputs[0], bg.inputs[0])
    if clamp:                                # RVN-0007 pre-final P0-2: the photo's own sun is clipped, so only the lamp casts shadows
        cl = N.new("ShaderNodeVectorMath"); cl.operation = "MINIMUM"; cl.inputs[1].default_value = (clamp,) * 3
        Lk(env.outputs[0], cl.inputs[0]); Lk(cl.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength
    bg2 = N.new("ShaderNodeBackground")
    if sky:
        st = N.new("ShaderNodeTexSky")
        for attr, val in sky.items():
            if hasattr(st, attr):
                try:
                    setattr(st, attr, val)
                except Exception:
                    pass
        Lk(st.outputs[0], bg2.inputs[0]); bg2.inputs[1].default_value = sky.get("_strength", 0.1)
    else:
        bg2.inputs[0].default_value = (cam_col or (0.8, 0.72, 0.62)) + (1,); bg2.inputs[1].default_value = 1.0
    lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMixShader")
    Lk(lp.outputs["Is Camera Ray"], mx.inputs[0]); Lk(bg.outputs[0], mx.inputs[1]); Lk(bg2.outputs[0], mx.inputs[2])
    Lk(mx.outputs[0], out.inputs[0])
    return w


def sun(energy, elev, azim, color=(1.0, 0.86, 0.70), angle=1.2):
    """azim: direction the light comes FROM, degrees counter-clockwise from +X."""
    L = bpy.data.lights.new("sun", "SUN"); L.energy = energy; L.color = color; L.angle = math.radians(angle)
    o = bpy.data.objects.new("sun", L); FL.link(o, COL)
    d = Vector((math.cos(math.radians(azim)) * math.cos(math.radians(elev)), math.sin(math.radians(azim)) * math.cos(math.radians(elev)), math.sin(math.radians(elev))))
    o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    return o


def area(name, loc, target, energy, size, color=(1.0, 0.9, 0.78), size_y=None, spread=None, cam_vis=False):
    L = bpy.data.lights.new(name, "AREA"); L.energy = energy * AREA_SCALE; L.color = color
    if size_y:
        L.shape = "RECTANGLE"; L.size = size; L.size_y = size_y
    else:
        L.size = size
    if spread:
        L.spread = math.radians(spread)
    o = bpy.data.objects.new(name, L); o.location = loc; FL.link(o, COL)
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = cam_vis
    return o


def camera(keys, lens=50, fstop=4.0, focus=True, sensor=36):
    """keys: (frame, loc, target[, lens]). Smooth eased Bezier moves, no shake."""
    cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); FL.link(cam, COL); S.camera = cam
    cam.data.lens = lens; cam.data.sensor_width = sensor; cam.data.clip_start = 0.01
    foc = None
    if focus:
        cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop; cam.data.dof.aperture_blades = 7
        foc = bpy.data.objects.new("FOCUS", None); FL.link(foc, COL); cam.data.dof.focus_object = foc
    for k in keys:
        f, loc, tgt = k[:3]
        cam.location = loc; cam.keyframe_insert("location", frame=f)
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.keyframe_insert("rotation_euler", frame=f)
        if len(k) > 3:
            cam.data.lens = k[3]; cam.data.keyframe_insert("lens", frame=f)
        if foc:
            foc.location = tgt; foc.keyframe_insert("location", frame=f)
    return cam


def ease_all():
    """Soft ease on every animated property (brand curve ~ cubic-bezier(.45,0,.2,1)); no linear or jerky moves."""
    def fcurves(ad):
        act = ad.action
        if act is None:
            return []
        if hasattr(act, "fcurves"):
            try:
                return list(act.fcurves)
            except Exception:
                pass
        out = []
        for layer in getattr(act, "layers", []):
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out += list(cb.fcurves)
        return out
    ids = list(bpy.data.objects) + list(bpy.data.materials) + list(bpy.data.cameras) + list(bpy.data.lights) + list(bpy.data.shape_keys) + list(bpy.data.node_groups)
    for idb in ids:
        ad = getattr(idb, "animation_data", None)
        if not ad:
            continue
        for fc in fcurves(ad):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.animation_data:
            for fc in fcurves(m.node_tree.animation_data):
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"



def sawdust(cx, cy, z, rx, ry, n=900, seed=3, mat=None, size=0.0012, density_falloff=True):
    """Fine sawdust: tiny flat flakes scattered on a surface (cheap geometry, no particles)."""
    rnd = np.random.default_rng(seed)
    pts = rnd.normal(0, 1, (n, 2)) * np.array([rx, ry]) * 0.5 if density_falloff else (rnd.random((n, 2)) - 0.5) * np.array([rx, ry]) * 2
    V, F = [], []
    for i, (px, py) in enumerate(pts):
        s = size * (0.4 + rnd.random() * 1.4); a = rnd.random() * math.pi
        ca, sa = math.cos(a), math.sin(a)
        e = 0.6 + rnd.random() * 1.6
        quad = [(-s * e, -s * 0.5), (s * e, -s * 0.5), (s * e * 0.7, s * 0.5), (-s * e * 0.8, s * 0.6)]
        base = len(V)
        for qx, qy in quad:
            V.append((cx + px + qx * ca - qy * sa, cy + py + qx * sa + qy * ca, z + 0.0002 + rnd.random() * 0.0004))
        F.append([base, base + 1, base + 2, base + 3])
    me = bpy.data.meshes.new("sawdust"); me.from_pydata(V, [], F); me.update()
    me.materials.append(mat or plain("sawdust_m", srgb(226, 190, 140), rough=0.9))
    ob = bpy.data.objects.new("sawdust", me); FL.link(ob, COL)
    return ob


def shaving(name, loc, rot_z, mat, width=0.03, turns=0.95, r0=0.012, length=0.16, seed=1):
    """A curled hand-plane shaving: thin ribbon rolling into a loose spiral."""
    rnd = random.Random(seed)
    V, F = [], []
    n = 60
    for i in range(n + 1):
        t = i / n
        ang = t * turns * 2 * math.pi
        rad = r0 * (1.0 + 1.8 * (1 - t)) if t > 0.25 else None
        if rad is None:      # flat-ish start lying on the bench
            px, pz = -length * (0.25 - t) * 3.0, 0.0
        else:
            a = (t - 0.25) / 0.75 * turns * 2 * math.pi
            rr = r0 * (1.0 + 0.9 * (1 - (t - 0.25) / 0.75))
            px, pz = rr * math.sin(a), rr * (1 - math.cos(a))
        wob = 0.002 * math.sin(t * 17 + seed)
        for s in (-1, 1):
            V.append((px, s * width / 2 * (0.8 + 0.2 * math.sin(t * 9)) + wob, pz + 0.0003))
    for i in range(n):
        a = 2 * i
        F.append([a, a + 2, a + 3, a + 1])
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); ob.location = loc; ob.rotation_euler = (0, 0, rot_z); FL.link(ob, COL)
    so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.0003
    return ob



def workshop(bench_len=2.0, bench_depth=0.82, props=True, sun_az=123, sun_elev=20, sun_e=3.2, hdri_s=0.5, bench_pal=OAK):
    """Bright, warm carpentry workshop around an oiled oak workbench at the origin (top at z = 0.85).
    Walls: honey pine board cladding (vertical) with white plaster above; big mullioned window on the back-left with a
    garden outside (real plants, lit by the sun); pine shelves with hand tools; timber rack; ledged door; warm floor.
    No OSB, no grey metal shelving, no cardboard."""
    top_z = 0.85
    world("artist_workshop", hdri_s, rot_deg=40, cam_col=srgb(214, 228, 240))
    bench_m = wood("bench_oak", bench_pal, rough_side=0.6, img="coated_pine", tile=1.4, seed=0.37, lo=0.025, hi=0.09, heart_r=0.0, checks=False, end_dust=False)
    nst = 9; sw = bench_depth / nst
    for i in range(nst):
        beam(f"bench_stave_{i}", bench_len, (0, -bench_depth / 2 + sw * (i + 0.5), top_z - 0.03), bench_m,
             rot=(0, math.radians(90), 0), w=0.06, h=sw - 0.0004, r=0.0012)
    legm = wood("bench_leg", bench_pal, seed=0.71, heart_r=0.0, checks=False, end_dust=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            beam(f"leg_{sx}{sy}", top_z - 0.06, (sx * (bench_len / 2 - 0.12), sy * (bench_depth / 2 - 0.08), (top_z - 0.06) / 2), legm, rot=(0, 0, 0), w=0.08, r=0.002)
        beam(f"stretch_{sx}", bench_depth - 0.1, (sx * (bench_len / 2 - 0.12), 0, 0.18), legm, rot=(math.radians(90), 0, 0), w=0.06, r=0.002)
    for i in range(5):
        beam(f"shelf_board_{i}", bench_len - 0.32, (0, -0.28 + i * 0.13, 0.215), legm, w=0.022, h=0.12, rot=(0, math.radians(90), 0), r=0.001)
    # room shell
    rbox("floor", (14, 14, 0.02), (0, 0, -0.01), pbr("floor_c", "concrete_floor_worn_001", scale=2.5, val=2.6, sat=0.9, tint=srgb(255, 236, 214)), bevel=0)
    clad = pbr("cladding", "coated_pine", scale=1.6, rot_y=90.0, val=1.9, sat=0.62, bump=0.25, hue=0.505)
    plaster = pbr("plaster", "white_plaster_02", scale=2.0, tint=srgb(250, 242, 230), bump=0.2)
    wy = 1.75; H = 3.4
    wx0, wx1, wz0, wz1 = -1.95, -0.25, 0.95, 2.35
    def wall_block(nm, x0, x1, z0, z1, m, y=wy, t=0.12):
        rbox(nm, (x1 - x0, t, z1 - z0), ((x0 + x1) / 2, y + t / 2, (z0 + z1) / 2), m, bevel=0)
    W0, W1 = -5.0, 5.0
    wall_block("wall_l", W0, wx0, 0, H, clad); wall_block("wall_r", wx1, W1, 0, H, clad)
    wall_block("wall_b", wx0, wx1, 0, wz0, clad); wall_block("wall_t", wx0, wx1, wz1, H, plaster)
    rbox("ceiling", (10, 8, 0.05), (0, -1.5, H + 0.025), plaster, bevel=0)
    jm = wood("joist", seed=0.55)
    for k in range(9):
        beam(f"joist_{k}", 7.5, (-4.0 + 1.0 * k, -1.8, H - 0.11), jm, rot=(math.radians(90), 0, 0), w=0.08, h=0.2, r=0.002)
    rbox("wall_left", (0.12, 8, H), (-5.0, -2.2, H / 2), clad, bevel=0)
    rbox("wall_right", (0.12, 8, H), (5.0, -2.2, H / 2), clad, bevel=0)
    rbox("wall_front", (10, 0.12, H), (0, -4.5, H / 2), plain("neg_fill", srgb(40, 36, 32), rough=0.9), bevel=0)
    # skirting
    rbox("skirting", (10, 0.02, 0.1), (0, wy - 0.01, 0.05), plain("skirt", srgb(236, 230, 220), 0.5), bevel=0.002)
    # window: white frame, mullion + transom, deep sill, glass (thin, reflective) and a real garden outside
    frame_m = plain("window_frame", srgb(240, 238, 232), rough=0.35)
    ft = 0.07
    for nm, sz, lc in (("wf_l", (ft, 0.12, wz1 - wz0), (wx0 + ft / 2, wy + 0.06, (wz0 + wz1) / 2)),
                       ("wf_r", (ft, 0.12, wz1 - wz0), (wx1 - ft / 2, wy + 0.06, (wz0 + wz1) / 2)),
                       ("wf_b", (wx1 - wx0, 0.12, ft), ((wx0 + wx1) / 2, wy + 0.06, wz0 + ft / 2)),
                       ("wf_t", (wx1 - wx0, 0.12, ft), ((wx0 + wx1) / 2, wy + 0.06, wz1 - ft / 2)),
                       ("wf_m", (0.05, 0.1, wz1 - wz0), ((wx0 + wx1) / 2, wy + 0.06, (wz0 + wz1) / 2)),
                       ("wf_h", (wx1 - wx0, 0.1, 0.045), ((wx0 + wx1) / 2, wy + 0.06, wz0 + 0.64 * (wz1 - wz0)))):
        rbox(nm, sz, lc, frame_m, bevel=0.004, seg=2)
    rbox("sill", (wx1 - wx0 + 0.12, 0.26, 0.035), ((wx0 + wx1) / 2, wy - 0.07, wz0 - 0.0175), wood("sill_w", seed=0.3), bevel=0.003)
    # outside: lawn, hedge, shrubs and a tree in sun (camera sees a soft bright garden, not a white card)
    rbox("out_lawn", (30, 20, 0.02), (0, wy + 10.2, 0.2), plain("out_lawn_m", srgb(120, 150, 72), rough=0.9, col_var=0.4, noise_scale=120), bevel=0)
    try:
        s2 = import_ph_model("shrub_04", loc=(0, 0, -100))
        for k in range(6):
            instance(s2, (-2.6 + 0.55 * k, wy + 2.2 + 0.4 * (k % 2), 0.2), rot=(0, 0, k * 1.3), scale=1.6)
        tr = import_ph_model("island_tree_02", loc=(0, 0, -100))
        instance(tr, (-0.2, wy + 7.0, 0.2), rot=(0, 0, 0.7), scale=1.1)
    except Exception as e:
        print("WARN outside plants", e)
    # daylight through the window (+ sun patch)
    win_c = ((wx0 + wx1) / 2, wy + 0.2, (wz0 + wz1) / 2)
    area("window_light", (win_c[0], wy + 0.3, win_c[2]), (win_c[0] + 0.3, -1.0, 0.8), 520, wx1 - wx0, srgb(255, 246, 236), size_y=wz1 - wz0)
    sun(sun_e, sun_elev, sun_az, color=srgb(255, 218, 172), angle=2.0)
    area("ceil_left", (-2.6, 0.6, H - 0.2), (-2.6, 0.9, 0.0), 800, 2.2, srgb(255, 238, 216), size_y=1.4)
    area("ceil_right", (2.8, 0.6, H - 0.2), (2.8, 0.9, 0.0), 700, 2.2, srgb(255, 238, 216), size_y=1.4)
    area("ceil_back", (0.0, 1.2, H - 0.2), (0.0, 1.3, 0.0), 450, 3.0, srgb(255, 240, 222), size_y=0.8)
    # pine shelves (left of the window) with hand tools, jars; timber rack (right); leaning boards; ledged door
    shelf_m = wood("shelf_pine", seed=0.44)
    brk = plain("bracket", srgb(40, 38, 36), rough=0.45, metal=0.6)
    sx0 = -3.9
    for lv, z in enumerate((0.95, 1.40, 1.85)):
        beam(f"wshelf_{lv}", 1.7, (sx0 + 0.85, wy - 0.14, z), shelf_m, w=0.028, h=0.26, rot=(0, math.radians(90), 0), r=0.0015)
        for bx in (sx0 + 0.2, sx0 + 1.5):
            rbox(f"wbrk_{lv}_{bx:.1f}", (0.025, 0.22, 0.03), (bx, wy - 0.12, z - 0.03), brk, bevel=0.002)
    jar = plain("jar_glass", srgb(220, 224, 220), rough=0.08, spec=0.8)
    lid = plain("jar_lid", srgb(160, 120, 60), rough=0.4, metal=0.7)
    for k in range(5):
        FL.cyl(f"jar_{k}", 0.045, 0.12, (sx0 + 0.15 + 0.11 * k, wy - 0.14, 1.40 + 0.014 + 0.06), jar, COL, seg=24)
        FL.cyl(f"jarlid_{k}", 0.047, 0.015, (sx0 + 0.15 + 0.11 * k, wy - 0.14, 1.40 + 0.014 + 0.127), lid, COL, seg=24)
    for k in range(4):            # stacked offcuts / small boards on the top shelf
        beam(f"offc_shelf_{k}", 0.35 + 0.05 * k, (sx0 + 1.05, wy - 0.16, 1.85 + 0.014 + 0.012 + 0.024 * k), shelf_m, w=0.024, h=0.12 - 0.01 * k,
             rot=(0, math.radians(90), math.radians(4 * k - 6)), r=0.001)
    rack_m = wood("rack_wood", seed=0.13)
    for i, x in enumerate((0.3, 1.5, 2.7)):
        for zz in (1.45, 1.85):
            rbox(f"brk_{i}_{zz}", (0.04, 0.36, 0.035), (x, wy - 0.18, zz), brk, bevel=0.002)
    for j, (zz, w_, h_, dy) in enumerate(((1.45, 0.094, 0.094, -0.06), (1.45, 0.094, 0.094, -0.17), (1.45, 0.045, 0.145, -0.27),
                                         (1.85, 0.145, 0.032, -0.09), (1.85, 0.12, 0.032, -0.24))):
        beam(f"rack_{j}", 3.2 + 0.1 * (j % 2), (1.5 + 0.05 * j, wy + dy, zz + 0.018 + h_ / 2), rack_m, w=h_, h=w_, rot=(0, math.radians(90), 0), r=0.002)
    for j in range(5):
        beam(f"lean_{j}", 2.1 - 0.12 * j, (3.0 + 0.09 * j, wy - 0.28 + 0.02 * j, 1.0 - 0.06 * j), rack_m, w=0.12 + 0.02 * (j % 2), h=0.028,
             rot=(math.radians(-14), 0, math.radians(2 * (j % 3))), r=0.001)
    door_m = wood("door_wood", seed=0.8)
    for k in range(7):
        beam(f"door_board_{k}", 2.05, (3.75 + 0.13 * k, wy - 0.02, 1.03), door_m, rot=(0, 0, 0), w=0.13, h=0.025, r=0.001)
    for zz in (0.35, 1.7):
        beam(f"door_ledge_{zz}", 0.86, (4.14, wy - 0.05, zz), door_m, rot=(0, math.radians(90), 0), w=0.12, h=0.025, r=0.001)
    rbox("door_handle", (0.02, 0.05, 0.14), (3.77, wy - 0.08, 1.05), plain("handle_m", srgb(30, 30, 32), 0.4, metal=0.8), bevel=0.004)
    # hanging pendant lamps (enamel, warm) - real forms in the bokeh
    enamel = plain("enamel", srgb(236, 232, 224), rough=0.3)
    bulb = emission("bulb", srgb(255, 214, 160), 6.0)
    for k, (lx, ly) in enumerate(((-0.6, 0.1), (0.9, 0.1))):
        FL.cyl(f"cord_{k}", 0.003, H - 2.15, (lx, ly, 2.15 + (H - 2.15) / 2), plain("cord", srgb(30, 30, 30), 0.6), COL, seg=8)
        sh = FL.cyl(f"shade_{k}", 0.16, 0.12, (lx, ly, 2.1), enamel, COL, seg=32)
        FL.sphere(f"bulb_{k}", 0.035, (lx, ly, 2.03), bulb, COL, seg=16)
    if props:
        try:
            import_ph_model("wooden_crate_01", loc=(-3.0, 1.25, 0.0), rot=(0, 0, 0.2))
            import_ph_model("wooden_broom", loc=(-2.2, 1.6, 0.0), rot=(math.radians(-12), 0, 0.3))
            import_ph_model("handsaw_wood", loc=(0.9, wy - 0.03, 1.05), rot=(math.radians(90), 0, 0))
            import_ph_model("hand_plane_no4", loc=(sx0 + 0.5, wy - 0.12, 0.95 + 0.014), rot=(0, 0, 0.3))
        except Exception as e:
            print("WARN props:", e)
    sawdust(0.4, -0.7, 0.0, 1.4, 0.9, n=1500, seed=11, size=0.0025)
    sawdust(0.0, 0.0, top_z, bench_len * 0.7, bench_depth * 0.5, n=1300, seed=5, size=0.0011)
    return top_z


def bench_props(top_z, exclude_x=(-0.5, 0.5), seed=2, shavings=True):
    sh_m = plain("shaving_m", srgb(236, 206, 160), rough=0.55)
    try:
        import_ph_model("hand_plane_no4", loc=(exclude_x[1] + 0.25, 0.12, top_z), rot=(0, 0, math.radians(200)))
        import_ph_model("measuring_tape_01", loc=(exclude_x[0] - 0.22, 0.18, top_z), rot=(0, 0, math.radians(30)))
    except Exception as e:
        print("WARN bench props:", e)
    if shavings:
        for k in range(4):
            shaving(f"shav_{k}", (exclude_x[1] + 0.1 + 0.09 * k, -0.12 + 0.07 * (k % 2), top_z), 0.6 * k + 0.3, sh_m, width=0.026 + 0.006 * (k % 2), seed=k)


def leaf_mats():
    if "leaf_a" in bpy.data.materials:
        return [bpy.data.materials[n] for n in ("leaf_a", "leaf_b", "leaf_c")]
    out = []
    for nm, c in (("leaf_a", srgb(70, 104, 42)), ("leaf_b", srgb(92, 124, 52)), ("leaf_c", srgb(58, 86, 38))):
        m = plain(nm, c, rough=0.55, spec=0.4)
        b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 0.0
        b.inputs["Subsurface Weight"].default_value = 0.0
        out.append(m)
    return out


def leaf_cloud(name, pts, nrm, size=0.05, mats=None, seed=1, jitter=0.6):
    """Thousands of small leaf cards on given surface points (normals nrm): reads as real foliage in soft focus."""
    rnd = np.random.default_rng(seed)
    mats = mats or leaf_mats()
    V = []; F = []; MI = []
    for (px, py, pz), (nx, ny, nz) in zip(pts, nrm):
        n = np.array([nx, ny, nz]) + rnd.normal(0, jitter, 3); n /= np.linalg.norm(n)
        t = np.cross(n, [0, 0, 1.0] if abs(n[2]) < 0.9 else [1.0, 0, 0]); t /= np.linalg.norm(t)
        bvec = np.cross(n, t)
        a = rnd.uniform(0, 2 * math.pi); t, bvec = t * math.cos(a) + bvec * math.sin(a), -t * math.sin(a) + bvec * math.cos(a)
        sz = size * rnd.uniform(0.7, 1.3)
        c = np.array([px, py, pz])
        q = [c - t * sz * 0.5, c + bvec * sz * 0.32, c + t * sz * 0.5, c - bvec * sz * 0.32]
        b0 = len(V); V += [tuple(v) for v in q]; F.append([b0, b0 + 1, b0 + 2, b0 + 3]); MI.append(rnd.integers(0, len(mats)))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.array(MI, dtype=np.int32))
    ob = bpy.data.objects.new(name, me); FL.link(ob, COL)
    return ob


def leaf_hedge(name, p0, p1, height=1.8, depth=0.9, density=900, seed=2):
    """Clipped hornbeam hedge between ground points p0 -> p1: dark inner core + leaf cards on front/back/top/ends."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = np.linalg.norm(p1 - p0); u = (p1 - p0) / L; nrm = np.array([u[1], -u[0]])      # front normal (right of the line)
    rnd = np.random.default_rng(seed)
    core = plain("hedge_core", srgb(34, 48, 24), rough=0.9)
    c = (p0 + p1) / 2
    rbox(name + "_core", (L, depth - 0.12, height - 0.08), (c[0], c[1], (height - 0.08) / 2), core, bevel=0.05, rot=(0, 0, math.atan2(u[1], u[0])))
    pts, ns = [], []
    def add(n_pts, fn):
        for _ in range(int(n_pts)):
            pp, nn = fn(); pts.append(pp); ns.append(nn)
    def face(side):
        def f():
            t = rnd.uniform(0, L); zz = rnd.uniform(0.05, height)
            xy = p0 + u * t + nrm * side * depth / 2 * rnd.uniform(0.92, 1.04)
            return (xy[0], xy[1], zz), (nrm[0] * side, nrm[1] * side, 0.0)
        return f
    def top():
        t = rnd.uniform(0, L); dd = rnd.uniform(-depth / 2, depth / 2)
        xy = p0 + u * t + nrm * dd
        return (xy[0], xy[1], height * rnd.uniform(0.97, 1.02)), (0, 0, 1.0)
    area_f = L * height; area_t = L * depth
    add(area_f * density, face(1)); add(area_f * density * 0.3, face(-1)); add(area_t * density, top)
    return leaf_cloud(name, pts, ns, size=0.055, seed=seed)


def leaf_ball(name, centre, radius, n=500, flowers=None, seed=3, squash=0.8):
    """Rounded shrub (hydrangea): leaf cards on an ellipsoid + optional flower heads (clusters of small florets)."""
    rnd = np.random.default_rng(seed)
    v = rnd.normal(0, 1, (n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; v[:, 2] = np.abs(v[:, 2]) * squash
    pts = np.array(centre) + v * radius * rnd.uniform(0.85, 1.05, (n, 1))
    FL.sphere(name + "_core", radius * 0.9, tuple(centre), plain("shrub_core", srgb(30, 44, 22), 0.9), COL, seg=12, scale=(1, 1, squash))
    leaf_cloud(name, pts, v, size=0.07, seed=seed)
    if flowers:
        heads = v[v[:, 2] > 0.25][: max(4, n // 60)]
        fp, fn_ = [], []
        for hv in heads:
            hc = np.array(centre) + hv * radius * 1.02
            for _ in range(40):
                w = rnd.normal(0, 1, 3); w /= np.linalg.norm(w)
                fp.append(tuple(hc + w * 0.07)); fn_.append(tuple(w))
        leaf_cloud(name + "_fl", fp, fn_, size=0.028, mats=flowers, seed=seed + 1, jitter=0.4)


def lawn_mat(name="lawn_t", scale=1.6):
    """Scanned lawn (Poly Haven leafy_grass) shifted to a fresh Polish late-summer green, low sheen."""
    return pbr(name, "leafy_grass", scale=scale, tint=srgb(176, 218, 140), hue=0.52, sat=1.25, val=1.1, bump=0.8, rough_add=0.15)


def grass_patch(cx, cy, rx, ry, n=160, seed=4, avoid=None, scale=(0.7, 1.2)):
    """Scanned grass clumps (Poly Haven grass_medium_01/02) scattered over an ellipse: real blades in the near field."""
    try:
        g1 = import_ph_model("grass_medium_01", loc=(0, 0, -100)); g2 = import_ph_model("grass_medium_02", loc=(0, 0, -100))
    except Exception as e:
        print("WARN grass", e); return
    rs = random.Random(seed)
    k = 0
    while k < n:
        x = cx + rs.uniform(-rx, rx); y = cy + rs.uniform(-ry, ry)
        if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 > 1:
            continue
        if avoid and any(abs(x - ax) < aw and abs(y - ay) < ah for ax, ay, aw, ah in avoid):
            continue
        instance(g1 if rs.random() < 0.6 else g2, (x, y, -0.065), rot=(0, 0, rs.uniform(0, 6.28)), scale=rs.uniform(*scale))
        k += 1


def garden(sun_e=4.2, sun_elev=22, sun_az=330, house=(-5.6, 7.6, 36.0), hedge_line=(-2.6, 3.8), hedge=True):
    """Polish garden, warm low sun: lawn with colour variation, clipped hornbeam/thuja hedge (dense, rounded box with
    leafy micro-relief), hydrangeas in front of it, scanned trees, a two-storey rendered house with framed windows,
    sills and glass that reflects the sky (sheer curtains behind), terrace paving. Lighting HDRI = reflections only."""
    world("brick_factory_01", 0.55, rot_deg=110, sky=dict(sky_type="NISHITA", sun_elevation=math.radians(sun_elev), sun_rotation=math.radians(sun_az - 90),
                                                           altitude=150.0, air_density=1.1, dust_density=1.8, _strength=0.12, sun_disc=False))
    sun(sun_e, sun_elev, sun_az, color=srgb(255, 208, 156), angle=1.0)
    hx, hy, thd = house; th = math.radians(thd); ux, uy = math.cos(th), math.sin(th)
    nx_, ny_ = math.sin(th), -math.cos(th)                       # facade normal (toward the camera side)

    def along(cx, cy, t, d=0.0):                                 # t along the facade line, d away from the camera
        return (cx + ux * t - nx_ * d, cy + uy * t - ny_ * d)
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), lawn_mat(), bevel=0)
    # clipped hedge (hornbeam/thuja), 1.8 m, along the line in front of the house
    # clipped hornbeam hedge, 1.8 m, along a line in front of the house; hydrangeas in front
    hx0, hy0 = hedge_line
    for k in (range(3) if hedge else []):
        a_ = along(hx0, hy0, -9.0 + 6.0 * k); b_ = along(hx0, hy0, -9.0 + 6.0 * (k + 1) - 0.05)
        leaf_hedge(f"hedge_{k}", a_, b_, height=1.8, depth=0.9, density=700, seed=k + 2)
    flw = [plain("hydr_fl_a", srgb(236, 230, 216), rough=0.7), plain("hydr_fl_b", srgb(220, 190, 204), rough=0.7)]
    for k in (range(7) if hedge else []):
        x, y = along(hx0, hy0, -6.0 + 1.9 * k, -0.95)
        leaf_ball(f"hydr_{k}", (x, y, 0.12), 0.48, n=2200, flowers=[flw[k % 2]], seed=20 + k)
    # house: rendered facade, plinth, eaves, framed windows with sills, glass reflecting sky + sheer curtains
    fac = plain("facade_g", srgb(240, 234, 224), rough=0.85, noise_bump=0.5, col_var=0.06, noise_scale=40)
    rbox("house", (14, 0.3, 7.0), (hx, hy, 3.5), fac, bevel=0, rot=(0, 0, th))
    rbox("house_plinth", (14.02, 0.32, 0.5), (hx, hy, 0.25), plain("plinth_g", srgb(120, 116, 110), 0.8, col_var=0.2, noise_scale=30), bevel=0, rot=(0, 0, th))
    rbox("house_eaves", (14.6, 0.8, 0.28), (hx - nx_ * 0.2, hy - ny_ * 0.2, 7.0), plain("eaves", srgb(64, 60, 56), 0.5), bevel=0.01, rot=(0, 0, th))
    frame = plain("win_frame", srgb(70, 68, 66), rough=0.4)
    glass = plain("win_glass", srgb(96, 104, 110), rough=0.02, spec=1.0, col_var=0.3, noise_scale=3)   # curtain tone + sky reflection
    sill = plain("win_sill", srgb(190, 186, 180), rough=0.4)
    for k, t in enumerate((-4.8, -1.6, 1.6, 4.8)):
        for zz in (1.7, 4.9):
            x, y = along(hx, hy, t)
            def off(dd):
                return (x + nx_ * dd, y + ny_ * dd)
            rbox(f"hwin_{k}_{zz}", (1.5, 0.06, 1.7), off(0.16) + (zz,), frame, bevel=0.01, rot=(0, 0, th))
            rbox(f"hglass_{k}_{zz}", (1.36, 0.06, 1.56), off(0.17) + (zz,), glass, bevel=0, rot=(0, 0, th))
            rbox(f"hmull_{k}_{zz}", (0.05, 0.06, 1.56), off(0.20) + (zz,), frame, bevel=0.004, rot=(0, 0, th))
            rbox(f"hsill_{k}_{zz}", (1.65, 0.22, 0.04), off(0.24) + (zz - 0.87,), sill, bevel=0.004, rot=(0, 0, th))
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -100))
        for k, (t, dd, sc) in enumerate(((-9.0, -1.5, 1.0), (6.0, -2.5, 1.2), (-3.5, 6.0, 1.1), (12.0, 0.5, 0.9))):
            x, y = along(hx, hy, t, dd)
            instance(tr, (x, y, 0), rot=(0, 0, k * 2.1), scale=sc)
    except Exception as e:
        print("WARN garden trees", e)
    return along



# ------------------------------------------------------------------ LCD: real 7-segment font
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc",
       "8": "abcdefg", "9": "abcdfg", "-": "g", " ": ""}


def seven_seg(name, text, h, loc, rot, on_mat, off_mat, slant_deg=7.0, parent=None, ghosts=True):
    """Classic 7-segment digits: hexagonal segments with mitred ends, 0.9 x T gaps at the joints, 7 deg italic,
    generous inter-digit spacing, decimal point in the inter-digit gap. Lit = on_mat; unlit 'ghost' segments = off_mat
    (keep them only a few % darker than the LCD background). Origin = centre of the digit string, text in local XY."""
    W = h * 0.56                 # segment-centre width of a digit
    T = h * 0.15                 # segment thickness
    g = T * 0.32                 # gap at each joint
    sl = math.tan(math.radians(slant_deg))
    hh = h / 2

    def hseg(yc):
        x0, x1 = -W / 2 + g, W / 2 - g
        return [(x0, yc), (x0 + T / 2, yc + T / 2), (x1 - T / 2, yc + T / 2), (x1, yc), (x1 - T / 2, yc - T / 2), (x0 + T / 2, yc - T / 2)]

    def vseg(xc, y0, y1):
        y0, y1 = y0 + g, y1 - g
        return [(xc, y0), (xc + T / 2, y0 + T / 2), (xc + T / 2, y1 - T / 2), (xc, y1), (xc - T / 2, y1 - T / 2), (xc - T / 2, y0 + T / 2)]

    shapes = {"a": hseg(hh), "g": hseg(0.0), "d": hseg(-hh),
              "f": vseg(-W / 2, 0.0, hh), "b": vseg(W / 2, 0.0, hh), "e": vseg(-W / 2, -hh, 0.0), "c": vseg(W / 2, -hh, 0.0)}
    chars = []
    for ch in text:
        if ch == "." and chars:
            chars[-1] = (chars[-1][0], True)
        else:
            chars.append((ch, False))
    adv = W * 1.72                # inter-digit gap ~ 0.72 W - T  (>= 35 % of the segment length)
    x0 = -adv * (len(chars) - 1) / 2
    lit_V, lit_F, off_V, off_F = [], [], [], []
    for i, (ch, dot) in enumerate(chars):
        ox = x0 + i * adv
        for s_ in "abcdefg":
            on = s_ in SEG.get(ch, "")
            if not on and not ghosts:
                continue
            V, F = (lit_V, lit_F) if on else (off_V, off_F)
            b0 = len(V); V += [(px + ox + sl * py, py, 0.0) for px, py in shapes[s_]]; F.append(list(range(b0, b0 + 6)))
        if i < len(chars) - 1 or dot:
            V, F = (lit_V, lit_F) if dot else (off_V, off_F)
            if dot or ghosts:
                cx, cy, rd = ox + W / 2 + (adv - W) / 2 + sl * (-hh), -hh, T * 0.62
                b0 = len(V); n = 10
                V += [(cx + rd * math.cos(2 * math.pi * k / n), cy + rd * math.sin(2 * math.pi * k / n), 0.0) for k in range(n)]
                F.append(list(range(b0, b0 + n)))
    objs = []
    for nm, V, F, m, dz in ((name + "_on", lit_V, lit_F, on_mat, 0.00008), (name + "_off", off_V, off_F, off_mat, 0.00004)):
        if not V:
            continue
        me = bpy.data.meshes.new(nm); me.from_pydata(V, [], F); me.update(); me.materials.append(m)
        o = bpy.data.objects.new(nm, me); FL.link(o, COL); o.location = loc; o.rotation_euler = rot
        if parent:
            o.parent = parent
        objs.append(o)
    return objs, (len(chars) * adv)


def lcd_mats():
    """Reflective STN LCD: light grey-green background, near-black lit segments, ghost segments ~6 % darker than bg."""
    bg = plain("lcd_bg", srgb(182, 192, 168), rough=0.16, spec=0.6, emis=(srgb(196, 208, 178), 0.25))
    on = plain("lcd_on", srgb(16, 18, 17), rough=0.55, spec=0.25)
    off = plain("lcd_off", srgb(171, 181, 158), rough=0.16, spec=0.6, emis=(srgb(184, 196, 167), 0.25))
    return bg, on, off



def text_obj(name, s, size, loc, rot, mat, parent=None, font="DejaVuSans-Bold.ttf", align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = "CENTER"
    fp = Path("/usr/share/fonts/truetype/dejavu") / font
    if fp.exists():
        cu.font = bpy.data.fonts.load(str(fp), check_existing=True)
    ob = bpy.data.objects.new(name, cu); ob.location = loc; ob.rotation_euler = rot; ob.data.materials.append(mat); FL.link(ob, COL)
    if parent:
        ob.parent = parent
    return ob


def stainless(name, aniso_axis="X", scale=900.0):
    """Brushed stainless: anisotropic-looking streak roughness along aniso_axis (object space)."""
    m, T = new_mat(name); b = T.b
    b.inputs["Base Color"].default_value = srgb(200, 202, 204) + (1,); b.inputs["Metallic"].default_value = 1.0
    tc = T.n("ShaderNodeTexCoord"); mp = T.n("ShaderNodeMapping")
    sc = {"X": (2.0, scale, scale), "Y": (scale, 2.0, scale), "Z": (scale, scale, 2.0)}[aniso_axis]
    mp.inputs["Scale"].default_value = sc; T.l(tc.outputs["Object"], mp.inputs[0])
    nz = T.noise(mp.outputs[0], 1.0, 6.0, 0.7)
    T.l(T.maprange(nz.outputs["Fac"], 0.3, 0.7, 0.16, 0.30), b.inputs["Roughness"])
    bp = T.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.05; bp.inputs["Distance"].default_value = 0.0001
    T.l(nz.outputs["Fac"], bp.inputs["Height"]); T.l(bp.outputs[0], b.inputs["Normal"])
    if hasattr(b, "distribution"):
        pass
    b.inputs["Anisotropic"].default_value = 0.6
    tg = T.n("ShaderNodeTangent"); tg.direction_type = "RADIAL"; tg.axis = {"X": "X", "Y": "Y", "Z": "Z"}[aniso_axis]
    T.l(tg.outputs[0], b.inputs["Tangent"])
    return m


def rubber(name, col=srgb(28, 29, 31), rough=0.72):
    return plain(name, col, rough=rough, spec=0.35, noise_bump=0.25)


def soft_plastic(name, col, rough=0.5):
    return plain(name, col, rough=rough, spec=0.5, noise_bump=0.08)


def rounded(name, size, loc, mat, radius, seg=4, parent=None, rot=(0, 0, 0)):
    """Box with large rounded edges (moulded plastic look): bevel + weighted smooth."""
    ob = FL.box(name, size, loc, mat, COL, bevel=0); ob.rotation_euler = rot
    bv = ob.modifiers.new("bev", "BEVEL"); bv.width = radius; bv.segments = seg; bv.limit_method = "NONE"; bv.harden_normals = False
    for p in ob.data.polygons:
        p.use_smooth = True
    if parent:
        ob.parent = parent
    return ob



def calipers(reading, jaw_gap):
    """150 mm digital calipers, real proportions: stainless bar 16 x 3.5 mm with engraved mm scale, outside jaws 40 mm,
    inside jaws, black slider housing with LCD + 3 buttons, thumb roller. Origin = inner face of the fixed jaw at bar centre;
    measuring direction +X. Returns (root, slider)."""
    root = bpy.data.objects.new("CAL", None); FL.link(root, COL)
    st = stainless("cal_steel", "X", 1100)
    eng = plain("engrave", srgb(30, 30, 32), rough=0.5)
    blk = soft_plastic("cal_house", srgb(24, 25, 27), 0.35)
    bg, on, off = lcd_mats()
    T = 0.0035
    # bar: from x=-0.012 (behind the fixed jaw) to 0.215
    rounded("cal_bar", (0.235, T, 0.016), (0.105, 0, 0), st, 0.0005, seg=2, parent=root)
    # engraved scale (front face, y = -T/2): mm ticks along the bar
    V, F = [], []
    for k in range(0, 156):
        x = 0.001 * k + 0.004; ln = 0.0045 if k % 10 == 0 else (0.0032 if k % 5 == 0 else 0.002)
        b0 = len(V); hw = 0.00009
        V += [(x - hw, 0, 0.0075 - ln), (x + hw, 0, 0.0075 - ln), (x + hw, 0, 0.0075), (x - hw, 0, 0.0075)]; F.append([b0, b0 + 1, b0 + 2, b0 + 3])
    me = bpy.data.meshes.new("scale"); me.from_pydata(V, [], F); me.update(); me.materials.append(eng)
    so = bpy.data.objects.new("cal_scale", me); FL.link(so, COL); so.parent = root; so.location = (0, -T / 2 - 0.00005, 0)
    for k in range(0, 16):
        text_obj(f"cal_n{k}", str(k), 0.0021, (0.004 + 0.01 * k, -T / 2 - 0.00006, 0.0007), (math.radians(90), 0, 0), eng, parent=root)
    # fixed jaw (outside jaw down, inside jaw up); jaw inner face at x=0
    def jaw(nm, sign, parent):
        Vj = [(0, 0), (0, -0.040), (sign * 0.0035, -0.046), (sign * 0.011, -0.030), (sign * 0.013, -0.008), (sign * 0.016, 0.008),
              (sign * 0.008, 0.008), (sign * 0.004, 0.024), (sign * 0.0005, 0.022), (0, 0.008)]
        verts = [(x, 0, z) for x, z in Vj]
        me = bpy.data.meshes.new(nm); me.from_pydata(verts, [], [list(range(len(verts)))[:: (1 if sign < 0 else -1)]]); me.update(); me.materials.append(st)
        o = bpy.data.objects.new(nm, me); FL.link(o, COL); o.parent = parent; o.location = (0, 0, 0)
        sol = o.modifiers.new("t", "SOLIDIFY"); sol.thickness = T; sol.offset = 0.0
        bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.0004; bv.segments = 2; bv.limit_method = "ANGLE"
        return o
    jaw("cal_fixed", -1, root)
    slide = bpy.data.objects.new("SLIDE", None); FL.link(slide, COL); slide.parent = root
    jaw("cal_jaw", 1, slide)
    rounded("cal_slframe", (0.050, T + 0.003, 0.022), (0.030, 0, -0.001), st, 0.001, seg=2, parent=slide)
    rounded("cal_house", (0.066, 0.0105, 0.027), (0.046, -0.0062, 0.0035), blk, 0.003, seg=4, parent=slide)
    rounded("cal_lcd", (0.038, 0.0008, 0.0125), (0.050, -0.0116, 0.006), bg, 0.0008, seg=2, parent=slide)
    for o in seven_seg("cal_digits", reading, 0.0088, (0.0490, -0.0122, 0.0060), (math.radians(90), 0, 0), on, off)[0]:
        o.parent = slide
    text_obj("cal_mm", "mm", 0.0026, (0.0665, -0.0122, 0.0035), (math.radians(90), 0, 0), on, parent=slide)
    for i, (x, lab) in enumerate(((0.024, "ON/OFF"), (0.0715, "ZERO"))):
        bt = FL.cyl(f"cal_b{i}", 0.0028, 0.002, (x, -0.0116, -0.004), plain(f"btn{i}", srgb(58, 60, 64), 0.5), COL, seg=20, rot=(math.radians(90), 0, 0)); bt.parent = slide
        text_obj(f"cal_bl{i}", lab, 0.0015, (x, -0.0118, 0.0001), (math.radians(90), 0, 0), plain("print2", srgb(210, 210, 212), 0.5), parent=slide)
    roller = FL.cyl("cal_roller", 0.0045, 0.003, (0.010, 0, -0.0115), st, COL, seg=24, rot=(math.radians(90), 0, 0)); roller.parent = slide
    lock = FL.cyl("cal_lock", 0.0025, 0.004, (0.040, 0, 0.0115), st, COL, seg=16); lock.parent = slide
    # depth rod not shown; slider position = jaw gap
    slide.location = (jaw_gap, 0, 0)
    return root, slide



def moisture_meter(reading):
    """Pin-type wood moisture meter (~150 x 62 x 30 mm), modelled on real tools: graphite soft-touch body, slim dark-orange
    rubber bumpers on the long edges only (< 10 % of the surface), tapered nose with a black collar and two stainless
    pins (dia 2 mm, 12 mm long, 24 mm apart), LCD close to the pin end, 3 rubber keys below it.
    Local frame: pins point to -Z from the origin plane (tips at z = -0.012), body along +Z, display on the -Y face."""
    root = bpy.data.objects.new("METER", None); FL.link(root, COL)
    body_m = soft_plastic("meter_body", srgb(58, 60, 64), 0.45)
    edge_m = rubber("meter_edge", srgb(150, 70, 30), 0.6)
    dark_m = rubber("meter_dark", srgb(30, 31, 33), 0.7)
    pin_m = stainless("pins", "Z", 1500)
    bg, on, off = lcd_mats()
    face_m = plain("meter_face", srgb(20, 21, 23), rough=0.12, spec=0.7)
    # pins + collar + nose
    for x in (-0.012, 0.012):
        p = FL.cyl(f"pin_{x}", 0.001, 0.012, (x, 0, -0.006), pin_m, COL, seg=16); p.parent = root
        tip = FL.cyl(f"pintip_{x}", 0.0003, 0.0015, (x, 0, -0.0127), pin_m, COL, seg=12); tip.parent = root
        col_ = FL.cyl(f"pincollar_{x}", 0.0028, 0.004, (x, 0, 0.002), dark_m, COL, seg=20); col_.parent = root
    rounded("m_nose", (0.046, 0.022, 0.030), (0, 0, 0.004 + 0.015), dark_m, 0.006, seg=4, parent=root)
    # body + edge bumpers
    rounded("m_body", (0.062, 0.030, 0.150), (0, 0, 0.030 + 0.075), body_m, 0.009, seg=5, parent=root)
    for sx in (-1, 1):            # charcoal side bumpers, a thin dark-orange accent line on the front edges only
        rounded(f"m_edge_{sx}", (0.0036, 0.031, 0.128), (sx * 0.0305, 0, 0.040 + 0.064), dark_m, 0.0016, seg=3, parent=root)
        rounded(f"m_acc_{sx}", (0.0016, 0.0016, 0.120), (sx * 0.0300, -0.0148, 0.040 + 0.064), edge_m, 0.0006, seg=2, parent=root)
    rounded("m_seam", (0.046, 0.0302, 0.0008), (0, 0, 0.128), dark_m, 0.0003, seg=1, parent=root)   # battery-cover seam
    # display window close to the pin end
    rounded("m_face", (0.050, 0.0016, 0.044), (0, -0.0152, 0.066), face_m, 0.004, seg=3, parent=root)
    rounded("m_lcd", (0.042, 0.0010, 0.030), (0, -0.0160, 0.068), bg, 0.0015, seg=2, parent=root)
    # text reads with the pins at the TOP (as on real pin meters): rotate 180 deg about the face normal
    TR = (math.radians(90), math.radians(180), 0)
    digits, wdt = seven_seg("m_digits", (reading or "18").replace("%", "").strip(), 0.017, (0.0045, -0.01665, 0.0685), TR, on, off, parent=root)
    text_obj("m_pct", "%", 0.0075, (0.0045 - wdt / 2 - 0.0035, -0.01665, 0.0736), TR, on, parent=root)
    for i, x in enumerate((-0.014, 0.0, 0.014)):
        b_ = FL.cyl(f"m_btn{i}", 0.0045, 0.003, (x, -0.0152, 0.104), dark_m, COL, seg=24, rot=(math.radians(90), 0, 0)); b_.parent = root
    pr = plain("print", srgb(196, 198, 200), 0.5)
    text_obj("m_print", "WOOD  MOISTURE", 0.0030, (0, -0.0153, 0.0915), TR, pr, parent=root)
    for i, (x, lab) in enumerate(((0.014, "ON"), (0.0, "MODE"), (-0.014, "HOLD"))):
        text_obj(f"m_bl{i}", lab, 0.0022, (x, -0.0153, 0.1115), TR, pr, parent=root)
    return root



def trojak(neutral=False):
    V, F, off = [], [], 0
    for fn in ("Trojak_3D_s0", "Trojak_3D_s1", "Trojak_3D_s2"):
        v, f = FL.read_stl(str(REPO / "videos/rivon_film/cad" / f"{fn}.stl")); V.append(v); F.append(f + off); off += len(v)
    V = np.vstack(V) * 0.001; F = np.vstack(F)
    V[:, 1] *= -1; V[:, 2] *= -1                 # layout orientation diag(1,-1,-1): post socket down, arms up
    me = FL.mesh_from_arrays("TROJAK", V, F)
    # orientation flip (det = +1 for diag(1,-1,-1)) keeps winding; smooth shading only via auto-smooth by angle
    for p in me.polygons:
        p.use_smooth = True
    if hasattr(me, "set_sharp_from_angle"):
        me.set_sharp_from_angle(angle=math.radians(30))
    tro = bpy.data.objects.new("TROJAK", me); FL.link(tro, COL)
    tro.data.materials.append(powder_coat(neutral))
    return tro



def crack_beam(name, L, mat):
    """Beam with a dense top face and a shape key 'open' that opens a drying check along the top (+Y local face)."""
    me = beam_mesh(name, L, n_top=96, n_len=int(260 * max(1.0, L)), r=0.0022)
    ob = bpy.data.objects.new(name, me); FL.link(ob, COL); me.materials.append(mat)
    V = np.array([v.co[:] for v in me.vertices])
    rnd = np.random.default_rng(9)
    zz = V[:, 2]
    # check path: slightly off-centre, wandering with the grain, tapering out before the ends
    path = 0.0008 + 0.0018 * np.sin(zz * 5.0 + 1.3) + 0.0008 * np.sin(zz * 19.0) + 0.0004 * np.sin(zz * 61.0)   # +-3 mm wander
    endf = np.clip((0.36 * L - np.abs(zz + 0.03 * L)) / (0.16 * L), 0, 1) ** 0.8
    d = np.abs(V[:, 0] - path)
    top = V[:, 1] > BEAM / 2 - 1e-5
    w_open = 0.0026 * endf                       # half width of the opening at the surface (max ~4.8 mm wide)
    depth = 0.016 * endf
    prof = np.clip(1 - d / np.maximum(w_open, 1e-6), 0, 1)
    sk0 = ob.shape_key_add(name="Basis"); sk = ob.shape_key_add(name="open", from_mix=False)
    co = V.copy()
    co[:, 1] -= np.where(top, depth * prof ** 0.6, 0.0)
    # lips pushed apart slightly + gentle raised edge (wood shrinks away from the check)
    side = np.sign(V[:, 0] - path)
    lip = np.clip(1 - np.abs(d - w_open) / 0.003, 0, 1) * top * endf
    co[:, 0] += side * 0.0005 * lip
    sk.data.foreach_set("co", co.ravel())
    # attribute for the shader: 1 inside the check (dark crevice)
    att = me.attributes.new("crack", "FLOAT", "POINT")
    att.data.foreach_set("value", (prof * top).astype(np.float32))
    return ob, sk



# ------------------------------------------------------------------ shots
def shot_A0():
    """Timber yard (skład drewna): packets of planed pine on bearers with stickers and steel straps, glulam shed,
    low warm sun raking across the end faces (each staggered end throws a shadow on its neighbour)."""
    world("brick_factory_01", 0.7, rot_deg=150, sky=dict(sky_type="NISHITA", sun_elevation=math.radians(18), sun_rotation=math.radians(-60),
                                                          altitude=200.0, air_density=1.2, dust_density=1.6, _strength=0.12, sun_disc=False))
    sun(5.0, 17, 196, color=srgb(255, 206, 150), angle=0.8)          # ~15 deg to the end-face plane
    area("yard_fill", (1.5, -3.0, 1.2), (0, 0, 0.6), 600, 3.0, srgb(255, 236, 214))    # soft bounce from the yard
    rbox("ground", (60, 60, 0.02), (0, 0, -0.01), pbr("yard_ground", "gravel_concrete", scale=2.2, val=1.15, sat=0.75, bump=0.6), bevel=0)
    m = wood("pine_yard", ring_w=0.0042)
    rough_m = wood("bearer_rough", dict(early=srgb(160, 128, 92), late=srgb(118, 88, 58), knot=srgb(70, 50, 30),
                                        end_early=srgb(150, 118, 84), end_late=srgb(112, 84, 54), heart=srgb(240, 220, 210)), rough_side=0.8, seed=0.5)
    stick_m = wood("sticker", seed=0.9, checks=False)
    strap = plain("strap", srgb(70, 72, 76), rough=0.35, metal=0.9)
    rnd = np.random.default_rng(4)

    def packet(cx, y0, nx, nz, L, name="p"):
        gap = 0.006; layer_h = BEAM + 0.022
        z0 = 0.10
        for j, yb in enumerate((0.35, L * 0.5, L - 0.4)):
            beam(f"{name}_bear_{j}", nx * (BEAM + gap) + 0.16, (cx, y0 + yb, 0.05), rough_m, rot=(0, math.radians(90), 0), w=0.10, r=0.004)
        for k in range(nz):
            z = z0 + k * layer_h + BEAM / 2
            for i in range(nx):
                x = cx + (i - (nx - 1) / 2) * (BEAM + gap) + rnd.normal(0, 0.0012)
                st = rnd.uniform(0.005, 0.040) if rnd.random() < 0.7 else rnd.uniform(0.0, 0.006)
                beam(f"{name}_{k}_{i}", L, (x, y0 - st + L / 2, z + rnd.normal(0, 0.0005)), m, rot=(math.radians(-90), 0, rnd.normal(0, 0.002)), r=0.0025)
            if k < nz - 1:
                for j, yb in enumerate((0.30, L * 0.5, L - 0.4)):
                    beam(f"{name}_stk_{k}_{j}", nx * (BEAM + gap) + 0.02, (cx + rnd.normal(0, 0.01), y0 + yb + rnd.normal(0, 0.015), z + BEAM / 2 + 0.011), stick_m,
                         rot=(0, math.radians(90), 0), w=0.022, h=0.040, r=0.001)
        # two steel straps around the packet (no text)
        Wp = nx * (BEAM + gap) + 0.004; Hp = nz * layer_h; zc = z0 + Hp / 2 - 0.011
        for yb in (0.55, L - 0.7):
            yy = y0 + yb
            for sx in (-1, 1):
                rbox(f"{name}_strap_v{sx}_{yb:.1f}", (0.0008, 0.019, Hp + 0.004), (cx + sx * Wp / 2, yy, zc), strap, bevel=0)
            for sz in (-1, 1):
                rbox(f"{name}_strap_h{sz}_{yb:.1f}", (Wp, 0.019, 0.0008), (cx, yy, zc + sz * (Hp / 2 + 0.002)), strap, bevel=0)

    packet(0.0, 0.0, 6, 9, 4.2, name="hero")
    packet(-0.95, 0.55, 6, 7, 4.2, name="left")
    packet(0.98, 0.9, 5, 8, 4.0, name="right")
    packet(-1.95, 1.4, 6, 10, 4.2, name="far_l")
    packet(2.0, 1.8, 6, 6, 4.0, name="far_r")
    post_m = wood("glulam", seed=0.21, checks=False)
    for x in (-2.75, 2.75):
        for y in (-0.6, 2.4, 5.4):
            beam(f"shed_post_{x}_{y}", 3.4, (x, y, 1.7), post_m, rot=(0, 0, 0), w=0.14, r=0.003)
        beam(f"shed_beam_{x}", 6.4, (x, 2.4, 3.48), post_m, rot=(math.radians(90), 0, 0), w=0.14, h=0.20, r=0.003)
    for y in (-0.6, 2.4, 5.4):
        beam(f"shed_tie_{y}", 5.8, (0, y, 3.62), post_m, rot=(0, math.radians(90), 0), w=0.08, h=0.16, r=0.003)
    for k in range(9):
        beam(f"purlin_{k}", 6.6, (-2.8 + 0.7 * k, 2.4, 3.75), post_m, rot=(math.radians(90), 0, 0), w=0.06, h=0.12, r=0.002)
    rbox("shed_roof", (6.4, 7.4, 0.03), (0, 2.4, 3.84), plain("roof_sheet", srgb(70, 66, 62), rough=0.6), bevel=0)
    fac = plain("facade", srgb(240, 232, 218), rough=0.85, noise_bump=0.5, col_var=0.08, noise_scale=40)
    FY = 13.0
    rbox("warehouse", (22, 0.3, 6.5), (1.0, FY, 3.25), fac, bevel=0)
    rbox("warehouse_plinth", (22, 0.32, 0.45), (1.0, FY - 0.01, 0.225), plain("plinth", srgb(128, 124, 118), 0.85), bevel=0)
    rbox("fascia", (22, 0.5, 0.5), (1.0, FY - 0.1, 6.5), plain("fascia_m", srgb(58, 58, 60), 0.5), bevel=0.01)
    gl = plain("win_glass_y", srgb(150, 156, 160), rough=0.03, spec=1.0); fr = plain("win_fr", srgb(60, 60, 62), 0.4)
    for k, x in enumerate((-7.0, -4.6, 3.4, 5.8, 8.2)):
        rbox(f"fw_{k}", (1.6, 0.06, 1.5), (x, FY - 0.16, 3.6), fr, bevel=0.01)
        rbox(f"fg_{k}", (1.5, 0.06, 1.4), (x, FY - 0.18, 3.6), gl, bevel=0)
    try:
        import_ph_model("rollershutter_door", loc=(-1.2, FY - 0.17, 0), rot=(0, 0, 0), scale=1.6)
        tr = import_ph_model("island_tree_02", loc=(0, 0, -100))
        for k, (x, y, sc) in enumerate(((-9.5, 11.0, 1.1), (-13.0, 8.0, 1.2), (-6.5, 16.0, 1.0), (5.5, 16.5, 1.1), (11.0, 15.0, 1.2), (13.0, 8.5, 1.0))):
            instance(tr, (x, y, 0), rot=(0, 0, k * 1.9), scale=sc)
    except Exception as e:
        print("WARN yard models", e)
    sawdust(0.0, -0.35, 0.0, 1.6, 0.5, n=1600, seed=21, size=0.003, mat=plain("yard_dust", srgb(214, 180, 132), rough=0.95))
    for k in range(3):
        beam(f"offcut_{k}", 0.25 + 0.1 * k, (0.75 + 0.15 * k, -0.55 + 0.1 * k, BEAM / 2), m, rot=(0, math.radians(90), 0.4 + 0.5 * k))
    S.frame_start, S.frame_end = 1, 140
    camera([(1, (0.78, -1.75, 0.62), (0.05, 0.0, 0.62), 40), (140, (0.62, -1.42, 0.60), (0.03, 0.0, 0.61), 42)], fstop=3.2)


def hero_end_beam(name, L, mat, N=320, r=0.0025):
    """Planed 94x94 beam whose near end (local z = -L/2, faces -Z) is a dense grid (for a real displaced crack);
    rounded arrises (r) by a smooth square->rounded-square corner mapping. Long axis = local Z."""
    h = BEAM / 2
    g = np.linspace(-h, h, N + 1)
    X, Y = np.meshgrid(g, g, indexing="ij")
    P = np.stack([X, Y], -1).reshape(-1, 2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = np.array([sx * (h - r), sy * (h - r)])
            d = (P - c) * np.array([sx, sy])
            m = (d[:, 0] > 0) & (d[:, 1] > 0)
            dd = d[m]; ln = np.linalg.norm(dd, axis=1); mx = dd.max(1)
            dd = dd * (mx / np.maximum(ln, 1e-9))[:, None]
            P[m] = c + dd * np.array([sx, sy])
    z0 = -L / 2
    V = [(p[0], p[1], z0) for p in P]
    idx = lambda i, j: i * (N + 1) + j
    F = []
    for i in range(N):
        for j in range(N):
            F.append([idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i + 1, j)])      # normal -Z
    nface = len(F)
    # boundary loop (counter-clockwise seen from +Z)
    loop = [idx(i, 0) for i in range(N)] + [idx(N, j) for j in range(N)] + [idx(i, N) for i in range(N, 0, -1)] + [idx(0, j) for j in range(N, 0, -1)]
    nb = len(loop)
    rings = [loop]
    for zz in np.linspace(z0, L / 2, 6)[1:]:
        base = len(V); V += [(P[k][0], P[k][1], zz) for k in loop]; rings.append(list(range(base, base + nb)))
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(nb):
            k2 = (k + 1) % nb
            F.append([a[k], a[k2], b[k2], b[k]])
    F.append(rings[-1][:])
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    bm_ = bmesh.new(); bm_.from_mesh(me); bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces); bm_.to_mesh(me); bm_.free()
    for k, p in enumerate(me.polygons):
        p.use_smooth = (k < nface) or (nface <= k < len(me.polygons) - 1)      # smooth end face too: no faceted crack lips
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); FL.link(ob, COL)
    return ob, N, (2 * h / N)


def smooth01(t, a, b):
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


CRACK_T = dict(run=(1, 10), open_full=16, settle=20, fibres=(8, 14), dust=(8, 30),
               second_run=(4, 14), second_open=18)      # frame timing of the hook crack (also written to NOTES.md for the sound edit)


def crack_states(ob, cell, paths, frames):
    """One shape key per frame: radial drying checks running from the pith outward and opening (real displacement:
    the material on both sides separates, the vertices along the crack line sink into a deep V)."""
    me = ob.data
    V0 = np.array([v.co[:] for v in me.vertices])
    face = np.abs(V0[:, 2] - V0[:, 2].min()) < 1e-6
    Pf = V0[face, :2]
    pre = []
    for path in paths:
        pts = np.array(path["pts"])
        seg = pts[1:] - pts[:-1]; sl = np.linalg.norm(seg, axis=1); cum = np.r_[0, np.cumsum(sl)]; Ltot = cum[-1]
        best_d = np.full(len(Pf), 1e9); best_s = np.zeros(len(Pf)); best_sign = np.ones(len(Pf)); best_n = np.zeros((len(Pf), 2))
        for k in range(len(seg)):
            u = seg[k] / sl[k]; n = np.array([-u[1], u[0]])
            rel = Pf - pts[k]; t = np.clip(rel @ u, 0, sl[k]); q = pts[k] + np.outer(t, u)
            dv = Pf - q; d = np.linalg.norm(dv, axis=1)
            better = d < best_d
            best_d[better] = d[better]; best_s[better] = (cum[k] + t[better]) / Ltot
            sg = np.sign(dv[better] @ n); sg[sg == 0] = 1.0
            best_sign[better] = sg; best_n[better] = n
        pre.append((best_d, best_s, best_sign, best_n, path))
    sk = ob.shape_key_add(name="Basis")
    keys = {}
    for f in frames:
        co = V0.copy(); off = np.zeros((len(Pf), 3))
        for d, s, sg, n, path in pre:
            r0, r1 = path["run"]; tip = path["tip0"] + (1 - path["tip0"]) * smooth01(f, r0, r1)
            op = path["w"] * (path.get("op0", 0.0) + (1 - path.get("op0", 0.0)) * smooth01(f, path["open"][0], path["open"][1]))
            lip = 1 + 0.16 * np.sin(s * 91.0 + 0.4) * np.sin(s * 37.0 + 1.1) \
                + 0.05 * np.sin(s * 263.0 + 3.0 * np.sin(s * 29.0 + 0.7)) * (0.6 + 0.4 * np.sin(s * 53.0 + 2.0))   # fibrous lips, uneven spacing
            w = op * lip * (0.12 + 0.88 * s) * np.clip((tip - s) / 0.10, 0, 1) ** 0.7 * (s <= tip)
            on = np.clip(w / (2 * cell), 0, 1)                    # where the check is open: pull the grid rows next to the
            R = 1.5 * cell                                          # line onto it first, so the lip edge follows the line and
            de = d + on * (np.where(d < R, d * d / R, d) - d)       # not the grid (no serration); monotonic, no folding
            lat = sg * (w / 2 * np.exp(-np.maximum(d - w / 2, 0) / 0.0035) + (de - d))
            off[:, :2] += lat[:, None] * n
            dep = path["depth"] * (0.25 + 0.75 * s) * np.clip(w / max(path["w"], 1e-6) * 3, 0, 1) * np.clip(1 - de / (3.6 * cell), 0, 1) ** 1.2
            off[:, 2] += dep
        co[face] += off
        kb = ob.shape_key_add(name=f"f{f:03d}", from_mix=False); kb.data.foreach_set("co", co.ravel()); keys[f] = kb
    fl = list(frames)
    for i, f in enumerate(fl):
        kb = keys[f]
        for ff, v in ((f - 1, 0.0), (f, 1.0), (f + 1, 0.0)):
            if ff < fl[0]:
                continue
            if ff > fl[-1]:
                v = 1.0 if f == fl[-1] else 0.0
            kb.value = v; kb.keyframe_insert("value", frame=ff)
    return keys


def dust_puff(name, origin, normal_out, frames, n=140, seed=3):
    """Tiny puff of wood dust from the crack mouth: flakes fly out, drift down and shrink (one shape key per frame)."""
    rnd = np.random.default_rng(seed)
    o = np.array(origin); no = np.array(normal_out) / np.linalg.norm(normal_out)
    v0 = (no[None, :] * rnd.uniform(0.15, 0.55, (n, 1)) + rnd.normal(0, 0.18, (n, 3))) * 0.6
    sz = rnd.uniform(0.00025, 0.0009, n)
    quad = np.array([[-1, -0.6, 0], [1, -0.6, 0], [1, 0.6, 0], [-1, 0.6, 0]], float)
    rot = [Matrix.Rotation(rnd.uniform(0, 6.28), 3, Vector(rnd.normal(0, 1, 3)).normalized()) for _ in range(n)]
    def state(t):                                            # t in seconds since the puff
        V = []
        for k in range(n):
            p = o + v0[k] * 0.09 * (1 - np.exp(-5.0 * t)) + np.array([0, 0, -0.012]) * t * t
            s_ = sz[k] * (1.0 if t < 0.5 else max(0.0, 1 - (t - 0.5) / 0.5)) * (min(1.0, t * 12) if t > 0 else 0.0)
            for q in quad:
                V.append(tuple(p + np.array(rot[k] @ Vector(q)) * s_))
        return V
    Vb = state(0.0)
    F = [[4 * k, 4 * k + 1, 4 * k + 2, 4 * k + 3] for k in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(Vb, [], F); me.update()
    me.materials.append(plain(name + "_m", srgb(236, 208, 166), rough=0.9))
    ob = bpy.data.objects.new(name, me); FL.link(ob, COL)
    ob.shape_key_add(name="Basis")
    f0 = frames[0]
    fl = list(frames)
    for f in fl:
        kb = ob.shape_key_add(name=f"d{f:03d}", from_mix=False)
        kb.data.foreach_set("co", np.array(state((f - f0) / 30.0)).ravel())
        for ff, v in ((f - 1, 0.0), (f, 1.0), (f + 1, 0.0)):
            if ff > fl[-1]:
                v = 1.0 if f == fl[-1] else 0.0
            kb.value = v; kb.keyframe_insert("value", frame=ff)
    return ob


def frame_ring(name, ow, oh, iw, ih, depth, loc, mat, bevel=0.006):
    """Rectangular window surround as ONE closed mesh (mitred corners, no overlapping boxes): outer ow x oh, opening
    iw x ih, depth along Y; centred at loc (x, y, z)."""
    cx, cy, cz = loc; V = []
    for yy in (cy - depth / 2, cy + depth / 2):
        for (hw, hh) in ((ow / 2, oh / 2), (iw / 2, ih / 2)):
            V += [(cx - hw, yy, cz - hh), (cx + hw, yy, cz - hh), (cx + hw, yy, cz + hh), (cx - hw, yy, cz + hh)]
    # index: front outer 0-3, front inner 4-7, back outer 8-11, back inner 12-15
    F = []
    for i in range(4):
        j = (i + 1) % 4
        F.append([i, j, 4 + j, 4 + i])                 # front mitred quad
        F.append([8 + i, 12 + i, 12 + j, 8 + j])       # back
        F.append([i, 8 + i, 8 + j, j])                 # outer side
        F.append([4 + i, 4 + j, 12 + j, 12 + i])       # opening side
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    bm_ = bmesh.new(); bm_.from_mesh(me); bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces); bm_.to_mesh(me); bm_.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); FL.link(ob, COL)
    if bevel:
        bv = ob.modifiers.new("bev", "BEVEL"); bv.width = bevel; bv.segments = 3; bv.limit_method = "ANGLE"
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(35)) if hasattr(me, "set_sharp_from_angle") else None
    return ob


def yard_window_mats():
    """Materials of the shot-A warehouse windows (round 9): plaster surround, anthracite frame, aluminium sill and a
    glossy glass (F0 ~8 %, roughness 0.05) whose colour shows a light roller blind half down behind it over a dim room."""
    fr = plain("win_fr", srgb(58, 58, 62), 0.4); sur = plain("win_sur", srgb(232, 224, 210), 0.85, noise_bump=0.4)
    alu = plain("win_sill_a", srgb(150, 152, 156), rough=0.3, metal=0.8)
    gl, T = new_mat("win_glass_a"); b = T.b
    tc = T.n("ShaderNodeTexCoord"); sp = T.n("ShaderNodeSeparateXYZ"); T.l(tc.outputs["Object"], sp.inputs[0])
    nz = T.noise(tc.outputs["Object"], 2.5, 3.0, 0.6)
    room = T.mix(T.maprange(nz.outputs["Fac"], 0.3, 0.7), srgb(40, 44, 48), srgb(62, 64, 66))
    slat = T.maprange(T.math("FRACT", T.math("MULTIPLY", sp.outputs[2], 1 / 0.025)), 0.0, 1.0, 0.88, 1.0)
    blind_c = T.mix(1.0, srgb(118, 114, 106), T.comb(slat, slat, slat), "MULTIPLY")
    bl = T.maprange(sp.outputs[2], 0.10, 0.13, 0.0, 1.0)          # blind down to ~0.1 m above the pane centre
    T.l(T.mix(bl, room, blind_c), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.05; b.inputs["Specular IOR Level"].default_value = 1.0
    return dict(fr=fr, sur=sur, alu=alu, gl=gl)


def yard_window(name, x, ys, zc, M):
    """One warehouse window: one-piece surround (1.84 x 1.64, 0.12 deep, opening 1.60 x 1.40), a 4-bar frame inside the
    opening, glass pane with mullion and transom, aluminium sill. ys = surround centre y (front = ys - 0.06)."""
    frame_ring(f"fs_{name}", 1.84, 1.64, 1.60, 1.40, 0.12, (x, ys, zc), M["sur"])
    frame_ring(f"fw_{name}", 1.60, 1.40, 1.48, 1.28, 0.06, (x, ys + 0.03, zc), M["fr"], bevel=0.004)
    g = rbox(f"fg_{name}", (1.48, 0.02, 1.28), (x, ys + 0.035, zc), M["gl"], bevel=0)
    rbox(f"fm_{name}", (0.05, 0.05, 1.28), (x, ys, zc), M["fr"], bevel=0.004)
    rbox(f"fh_{name}", (1.48, 0.05, 0.05), (x, ys, zc + 0.35), M["fr"], bevel=0.004)
    rbox(f"fsill_{name}", (1.8, 0.2, 0.03), (x, ys - 0.1, zc - 0.83), M["alu"], bevel=0.004)
    return g


def _yard_env():
    """Shared yard set (identical to shot A0's set, without its camera)."""
    world("brick_factory_01", 0.7, rot_deg=150, sky=dict(sky_type="NISHITA", sun_elevation=math.radians(18), sun_rotation=math.radians(-60),
                                                          altitude=200.0, air_density=1.2, dust_density=1.6, _strength=0.12, sun_disc=False))
    sun(5.0, 17, 196, color=srgb(255, 206, 150), angle=0.8)
    area("yard_fill", (1.5, -3.0, 1.2), (0, 0, 0.6), 600, 3.0, srgb(255, 236, 214))
    rbox("ground", (60, 60, 0.02), (0, 0, -0.01), pbr("yard_ground", "gravel_concrete", scale=2.2, val=1.15, sat=0.75, bump=0.6), bevel=0)
    m = wood("pine_yard", ring_w=0.0042)
    rough_m = wood("bearer_rough", dict(early=srgb(160, 128, 92), late=srgb(118, 88, 58), knot=srgb(70, 50, 30),
                                        end_early=srgb(150, 118, 84), end_late=srgb(112, 84, 54), heart=srgb(240, 220, 210)), rough_side=0.8, seed=0.5)
    stick_m = wood("sticker", seed=0.9, checks=False)
    strap = plain("strap", srgb(70, 72, 76), rough=0.35, metal=0.9)
    rnd = np.random.default_rng(4)

    def packet(cx, y0, nx, nz, L, name="p"):
        gap = 0.006; layer_h = BEAM + 0.022
        z0 = 0.10
        for j, yb in enumerate((0.35, L * 0.5, L - 0.4)):
            beam(f"{name}_bear_{j}", nx * (BEAM + gap) + 0.16, (cx, y0 + yb, 0.05), rough_m, rot=(0, math.radians(90), 0), w=0.10, r=0.004)
        for k in range(nz):
            z = z0 + k * layer_h + BEAM / 2
            for i in range(nx):
                x = cx + (i - (nx - 1) / 2) * (BEAM + gap) + rnd.normal(0, 0.0012)
                st = rnd.uniform(0.005, 0.040) if rnd.random() < 0.7 else rnd.uniform(0.0, 0.006)
                beam(f"{name}_{k}_{i}", L, (x, y0 - st + L / 2, z + rnd.normal(0, 0.0005)), m, rot=(math.radians(-90), 0, rnd.normal(0, 0.002)), r=0.0025)
            if k < nz - 1:
                for j, yb in enumerate((0.30, L * 0.5, L - 0.4)):
                    beam(f"{name}_stk_{k}_{j}", nx * (BEAM + gap) + 0.02, (cx + rnd.normal(0, 0.01), y0 + yb + rnd.normal(0, 0.015), z + BEAM / 2 + 0.011), stick_m,
                         rot=(0, math.radians(90), 0), w=0.022, h=0.040, r=0.001)
        Wp = nx * (BEAM + gap) + 0.004; Hp = nz * layer_h; zc = z0 + Hp / 2 - 0.011
        for yb in (0.55, L - 0.7):
            yy = y0 + yb
            for sx in (-1, 1):
                rbox(f"{name}_strap_v{sx}_{yb:.1f}", (0.0008, 0.019, Hp + 0.004), (cx + sx * Wp / 2, yy, zc), strap, bevel=0)
            for sz in (-1, 1):
                rbox(f"{name}_strap_h{sz}_{yb:.1f}", (Wp, 0.019, 0.0008), (cx, yy, zc + sz * (Hp / 2 + 0.002)), strap, bevel=0)

    packet(0.0, 0.0, 6, 9, 4.2, name="hero")
    packet(-0.95, 0.55, 6, 7, 4.2, name="left")
    packet(0.98, 0.9, 5, 8, 4.0, name="right")
    packet(-1.95, 1.4, 6, 10, 4.2, name="far_l")
    packet(2.0, 1.8, 6, 6, 4.0, name="far_r")
    post_m = wood("glulam", seed=0.21, checks=False)
    for x in (-2.75, 2.75):
        for y in (-0.6, 2.4, 5.4):
            beam(f"shed_post_{x}_{y}", 3.4, (x, y, 1.7), post_m, rot=(0, 0, 0), w=0.14, r=0.003)
        beam(f"shed_beam_{x}", 6.4, (x, 2.4, 3.48), post_m, rot=(math.radians(90), 0, 0), w=0.14, h=0.20, r=0.003)
    for y in (-0.6, 2.4, 5.4):
        beam(f"shed_tie_{y}", 5.8, (0, y, 3.62), post_m, rot=(0, math.radians(90), 0), w=0.08, h=0.16, r=0.003)
    for k in range(9):
        beam(f"purlin_{k}", 6.6, (-2.8 + 0.7 * k, 2.4, 3.75), post_m, rot=(math.radians(90), 0, 0), w=0.06, h=0.12, r=0.002)
    rbox("shed_roof", (6.4, 7.4, 0.03), (0, 2.4, 3.84), plain("roof_sheet", srgb(70, 66, 62), rough=0.6), bevel=0)
    fac = plain("facade", srgb(240, 232, 218), rough=0.85, noise_bump=0.5, col_var=0.08, noise_scale=40)
    FY = 13.0
    rbox("warehouse", (22, 0.3, 6.5), (1.0, FY, 3.25), fac, bevel=0)
    rbox("warehouse_plinth", (22, 0.32, 0.45), (1.0, FY - 0.01, 0.225), plain("plinth", srgb(128, 124, 118), 0.85), bevel=0)
    rbox("fascia", (22, 0.5, 0.5), (1.0, FY - 0.1, 6.5), plain("fascia_m", srgb(58, 58, 60), 0.5), bevel=0.01)
    # real windows: plaster surround (reveal), anthracite frame + mullion/transom, reflective glass with a dim interior
    # behind it (blinds half down), aluminium sill
    mats_w = yard_window_mats()
    for k, x in enumerate((-7.0, -4.6, 3.4, 5.8, 8.2)):
        yard_window(f"w{k}", x, FY - 0.2, 3.6, mats_w)
    # lower annexe left of the warehouse (closes the left horizon in the drift, f110-146): plaster, plinth, fascia, 2 windows
    AX, AW, AH, AY = -14.6, 9.0, 5.6, FY + 0.5
    rbox("annex", (AW, 0.3, AH), (AX, AY, AH / 2), fac, bevel=0)
    rbox("annex_plinth", (AW, 0.32, 0.45), (AX, AY - 0.01, 0.225), plain("plinth_ax", srgb(128, 124, 118), 0.85), bevel=0)
    rbox("annex_fascia", (AW, 0.45, 0.4), (AX, AY - 0.08, AH), plain("fascia_ax", srgb(58, 58, 60), 0.5), bevel=0.01)
    for k, x in enumerate((AX - 2.2, AX + 1.6)):
        yard_window(f"ax{k}", x, AY - 0.2, 2.9, mats_w)
    try:
        import_ph_model("rollershutter_door", loc=(-1.2, FY - 0.17, 0), rot=(0, 0, 0), scale=1.6)
        tr = import_ph_model("island_tree_02", loc=(0, 0, -100))
        for k, (x, y, sc) in enumerate(((-9.5, 11.0, 1.1), (-13.0, 8.0, 1.2), (-6.5, 16.0, 1.0), (5.5, 16.5, 1.1), (11.0, 15.0, 1.2), (13.0, 8.5, 1.0),
                                       (-12.5, 17.5, 1.25), (-17.5, 16.0, 1.15))):
            instance(tr, (x, y, 0), rot=(0, 0, k * 1.9), scale=sc)
    except Exception as e:
        print("WARN yard models", e)
    sawdust(0.0, -0.35, 0.0, 1.6, 0.5, n=1600, seed=21, size=0.003, mat=plain("yard_dust", srgb(214, 180, 132), rough=0.95))
    # offcuts lying flat on the ground, closed solids, well apart (no contact, centres >= 0.4 m apart)
    for k, (x, y, L_, yaw) in enumerate(((0.70, -0.55, 0.25, 0.35), (1.10, -0.48, 0.30, 1.45), (0.93, -0.96, 0.34, 0.85))):
        beam(f"offcut_{k}", L_, (x, y, BEAM / 2), m, rot=(0, math.radians(90), yaw))
    return m, stick_m


A_PULL = (34, 46, 64)       # hook pull-back: start (from rest), peak speed, joins the drift (frames)


A_LAND = (52, 76, 5.0, 12.0)    # round 10: pull-back landing re-timed between these frames (keys f53-75 only)


def a_pull_landing(sv_fn, vd, A_=A_LAND[0], B_=A_LAND[1], J=A_LAND[2], N=A_LAND[3]):
    """Round 10 (QA v4): the r7 pull-back braked in ~5 frames (f59-64). Re-time the path parameter between A_ and B_
    only, so every camera key <= A_ and >= B_ stays identical: from A_ the deceleration builds up smoothly over J frames
    (cosine, continuous with the old acceleration at A_), holds for C frames, then fades out over N frames (cosine) into
    the unchanged drift speed vd. C and the peak deceleration are solved so that position AND speed at B_ match the
    old curve exactly. Returns {frame: sv} for A_ < frame < B_."""
    h = 1e-4
    p0 = sv_fn(A_); v0 = (sv_fn(A_ + h) - sv_fn(A_ - h)) / (2 * h); a0 = (sv_fn(A_ + h) - 2 * p0 + sv_fn(A_ - h)) / h ** 2
    p1 = sv_fn(B_); T_ = B_ - A_
    tt = np.linspace(0.0, T_, 240001); dt = tt[1] - tt[0]
    def path(C):
        am = (v0 - vd + a0 * J / 2) / (J / 2 + C + N / 2)       # makes v(B_) = vd exactly (cosine ramps average their ends)
        acc = np.where(tt < J, a0 + (-am - a0) * (0.5 - 0.5 * np.cos(np.pi * np.minimum(tt, J) / J)),
              np.where(tt < J + C, -am, np.where(tt < J + C + N, -am * (0.5 + 0.5 * np.cos(np.pi * np.clip(tt - J - C, 0, N) / N)), 0.0)))
        vel = v0 + np.concatenate([[0.0], np.cumsum((acc[1:] + acc[:-1]) * 0.5 * dt)])
        pos = p0 + np.concatenate([[0.0], np.cumsum((vel[1:] + vel[:-1]) * 0.5 * dt)])
        return pos
    lo, hi = 0.0, T_ - J - N
    for _ in range(60):                                          # end position grows with C -> bisection
        mid = 0.5 * (lo + hi)
        if path(mid)[-1] < p1:
            lo = mid
        else:
            hi = mid
    pos = path(0.5 * (lo + hi))
    return {f: float(np.interp(f - A_, tt, pos)) for f in range(A_ + 1, B_)}


def shot_A():
    """HOOK «wilgotne drewno pęka» (146 f): f1-36 extreme sunlit macro of a pine end grain, a radial drying check runs
    from the pith outward and opens (real displaced geometry), fibres tear, a tiny dust puff; f36-60 speed-ramped
    pull-back (motion blur) reveals the beam lying on top of a stack in the yard, one beam in the stack twisted;
    f60-146 calm drift. Upper third (title) and caption zone kept calm in the drift."""
    m, stick_m = _yard_env()
    top = 0.10 + 8 * (BEAM + 0.022) + BEAM                    # top of the hero packet's top layer
    zs = top + 0.022                                          # bottom of the beams lying on the extra stickers
    for j, yb in enumerate((0.30, 2.1, 3.8)):                 # stickers for the two loose beams on top
        beam(f"top_stk_{j}", 0.36, (-0.02, yb, top + 0.011), stick_m, rot=(0, math.radians(90), 0), w=0.022, h=0.040, r=0.001)
    # hero: lies on top, its end sticks out 0.16 m past the stack ends; its end grain cracks
    Lh = 3.9
    PX, PY = 0.004, -0.014                                    # pith (local end-face coords; local -y = world up): eccentric, high
    palH = dict(PINE); palH["end_late"] = srgb(202, 166, 118)  # soft early/late contrast (no carved-target look)
    hero_m = wood("pine_hero", palH, ring_w=0.0042, seed=0.37, pith=(PX, PY), heart_r=0.028, checks=False, end_dust=False, saw_marks=0.3)
    T_ = NT(hero_m)
    for nd in list(T_.N):
        if nd.type == "BUMP":
            nd.inputs["Strength"].default_value = 0.025         # rings are colour, not grooves
        if nd.type == "MATH" and nd.operation == "FRACT" and nd.inputs[0].links and nd.inputs[0].links[0].from_node.type == "MATH" \
                and nd.inputs[0].links[0].from_node.operation == "DIVIDE":
            # Ring phase rebuilt so that it is strictly monotonic in the radius (rings can never fold, cross or
            # overhang): radius x eccentric growth + a smooth angle-only offset (+-1.75 mm, <= 0.1 mm/deg, faded in
            # from the pith so the centre stays round) + +-0.5 mm fine irregularity; ring widths vary per year via a
            # monotonic warp of the ring index (0.65x-2.2x of the mean width).
            tcn = T_.n("ShaderNodeTexCoord"); sp_ = T_.n("ShaderNodeSeparateXYZ"); T_.l(tcn.outputs["Object"], sp_.inputs[0])
            ddx = T_.math("SUBTRACT", sp_.outputs[0], PX); ddy = T_.math("SUBTRACT", sp_.outputs[1], PY)
            rad = T_.vmath("LENGTH", T_.comb(ddx, ddy), (0, 0, 0)).outputs["Value"]
            ang = T_.math("ARCTAN2", ddy, ddx)
            ecc = T_.math("MULTIPLY_ADD", T_.math("COSINE", T_.math("SUBTRACT", ang, 0.9)), 0.20, 1.0)     # eccentric growth (wider rings on one side)
            aoff = T_.math("MULTIPLY", T_.math("SINE", T_.math("MULTIPLY_ADD", ang, 2.0, 0.7)), 0.0010)
            aoff = T_.math("MULTIPLY_ADD", T_.math("SINE", T_.math("MULTIPLY_ADD", ang, 3.0, 2.1)), 0.0005, aoff)
            aoff = T_.math("MULTIPLY_ADD", T_.math("SINE", T_.math("MULTIPLY_ADD", ang, 5.0, 0.4)), 0.00025, aoff)
            fade = T_.math("DIVIDE", rad, T_.math("ADD", rad, 0.010))
            lob2 = T_.noise(tcn.outputs["Object"], 35.0, 2.0, 0.5)
            dd = T_.math("MULTIPLY", rad, ecc)
            dd = T_.math("MULTIPLY_ADD", aoff, fade, dd)
            dd = T_.math("MULTIPLY_ADD", T_.math("SUBTRACT", lob2.outputs["Fac"], 0.5), 0.0020, dd)   # Fac ~0.25-0.75 -> about +-0.5 mm
            u = T_.math("DIVIDE", dd, 0.0042)                                                       # ring index
            ph_ = T_.math("MULTIPLY_ADD", T_.math("SINE", T_.math("MULTIPLY_ADD", u, 6.2832 / 7.3, 1.3)), 0.35, u)
            ph_ = T_.math("MULTIPLY_ADD", T_.math("SINE", T_.math("MULTIPLY_ADD", u, 6.2832 / 3.1, 0.4)), 0.12, ph_)
            T_.l(ph_, nd.inputs[0])
    ob, N, cell = hero_end_beam("hero_beam", Lh, hero_m, N=480)
    ob.rotation_euler = (math.radians(-90), 0, 0)
    ob.location = (0.05, -0.16 + Lh / 2, zs + BEAM / 2)
    h = BEAM / 2
    # local end-face coords: x = world x, local -y = world up. Main check: pith -> world-top edge; second one shorter.
    main = dict(pts=[(PX, PY), (0.002, -0.022), (-0.002, -0.031), (-0.005, -0.040), (-0.007, -h - 0.002)],
                run=CRACK_T["run"], tip0=0.45, open=(1, CRACK_T["open_full"]), op0=0.38, w=0.0032, depth=0.026)
    sec = dict(pts=[(PX, PY), (0.016, -0.0152), (0.030, -0.0168), (h + 0.002, -0.0185)],
               run=CRACK_T["second_run"], tip0=0.0, open=(CRACK_T["second_run"][0], CRACK_T["second_open"]), w=0.0013, depth=0.012)
    crack_states(ob, cell, [main, sec], range(1, CRACK_T["settle"] + 1))
    # torn fibres at the mouth of the main check (appear as it tears open), on both crack lips
    fib = plain("fibre", srgb(196, 160, 112), rough=0.7)
    rs = random.Random(5)
    for k in range(6):
        side = 1 if k % 2 else -1
        x0 = -0.007 + side * 0.0019 + rs.uniform(-0.0004, 0.0004)
        yy = -h + 0.0006 + rs.uniform(0, 0.006)
        fo = FL.cyl(f"fibre_{k}", 0.00007, 0.0018 + rs.uniform(0, 0.0014), (0, 0, 0), fib, COL, seg=5)
        fo.parent = ob
        fo.location = (x0, yy, -Lh / 2 - 0.0006)
        fo.rotation_euler = (math.radians(rs.uniform(-25, 25)), math.radians(90 + side * rs.uniform(5, 25)), 0)
        a0, a1 = CRACK_T["fibres"]
        fo.scale = (1, 1, 0.0); fo.keyframe_insert("scale", frame=a0 + k % 4)
        fo.scale = (1, 1, 1.0); fo.keyframe_insert("scale", frame=a1)
    # dust puff from the crack mouth (local end face, near the top edge) toward the camera
    mouth = ob.matrix_world @ Vector((-0.007, -h + 0.004, -Lh / 2 - 0.001))
    dust_puff("crack_dust", tuple(mouth), (0.0, -1.0, 0.35), range(CRACK_T["dust"][0], CRACK_T["dust"][1] + 1))
    # second loose beam on top: dried with a visible twist (8 deg over 3.9 m) - rests on the stickers, lifted by the corner drop
    tw_m = wood("pine_twist", seed=0.73)
    tb = beam("twist_beam", Lh, (-0.10, -0.06 + Lh / 2, zs + BEAM / 2 + 0.0042), tw_m, rot=(math.radians(-90), 0, 0), n_len=40)   # lift = corner drop at the stickers
    twm = tb.modifiers.new("twist", "SIMPLE_DEFORM"); twm.deform_method = "TWIST"; twm.deform_axis = "Z"; twm.angle = math.radians(12)
    # sunlit macro: a soft warm kicker so the very first frame is bright and the crack walls read
    area("macro_kick", (0.30, -0.55, zs + 0.25), (0.05, -0.16, zs + BEAM / 2), 30, 0.25, srgb(255, 226, 190))
    S.frame_start, S.frame_end = 1, 146
    fc = Vector((0.050, -0.16, zs + BEAM / 2))               # end face centre (world)
    # f1-34 macro (whole crack path in y 650-1150 at 1080x1920), slight push-in
    M1 = (fc + Vector((0.075, -0.42, 0.095)), fc + Vector((0.001, 0, 0.0280)), 100.0)
    M2 = (fc + Vector((0.068, -0.385, 0.088)), fc + Vector((0.000, 0, 0.0275)), 100.0)
    cam = camera([(1, tuple(M1[0]), tuple(M1[1]), M1[2]), (A_PULL[0], tuple(M2[0]), tuple(M2[1]), M2[2])], fstop=2.8)
    foc = cam.data.dof.focus_object
    for f in (1, A_PULL[0]):
        foc.location = fc + Vector((0, 0, 0.022)); foc.keyframe_insert("location", frame=f)
    cam.data.dof.aperture_fstop = 2.8; cam.data.dof.keyframe_insert("aperture_fstop", frame=A_PULL[0])
    # one continuous pull-back f34 -> f64 baked per frame: starts from rest, peaks ~f46, eases into a drift that keeps
    # moving in the same direction until f146 (never stops and restarts)
    W = (Vector((1.10, -2.60, 1.95)), Vector((0.0, 0.60, 0.75)), 28.0)
    f0, f1_ = A_PULL[0], A_PULL[2]; k = 0.06                  # drift = 6 % of the pull-back vector over f64-146
    r = (f1_ - f0) * k / (146 - f1_) / 0.92                    # end slope (per unit t, incl. the skew) matching the drift speed
    foc_a, foc_b = fc + Vector((0, 0, 0.022)), Vector((0.0, 0.1, 1.15))
    prev = cam.rotation_euler.copy()
    def sv_r7(f):
        if f <= f1_:
            t = ((f - f0) / (f1_ - f0)) ** 0.92                 # slight skew: peak speed a little before the middle (~f46-47)
            return (-2 * t ** 3 + 3 * t ** 2) + (t ** 3 - t ** 2) * r
        return 1.0 + k * (f - f1_) / (146 - f1_)
    sv_r10 = a_pull_landing(sv_r7, k / (146 - f1_))
    for f in range(f0 + 1, 147):
        sv = sv_r10.get(f, sv_r7(f))
        loc = M2[0].lerp(W[0], sv) if sv <= 1 else W[0] + (W[0] - M2[0]) * (sv - 1)
        st = 2 * sv * sv - sv ** 3 if sv <= 1 else sv                # aim lags the move (same value/slope at sv=1):
        tgt = M2[1].lerp(W[1], st) if sv <= 1 else W[1] + (W[1] - M2[1]) * (sv - 1)   # crack stays in band f35-36
        lens = M2[2] + (W[2] - M2[2]) * sv
        cam.location = loc; cam.keyframe_insert("location", frame=f)
        e = (tgt - loc).to_track_quat("-Z", "Y").to_euler("XYZ", prev); prev = e
        cam.rotation_euler = e; cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
        foc.location = foc_a.lerp(foc_b, min(sv, 1.0)); foc.keyframe_insert("location", frame=f)
        cam.data.dof.aperture_fstop = 2.8 + 2.2 * min(sv, 1.0); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.5


def shot_B():
    """Meter lies on the bench, slides in and its pins are pressed into the clean side grain of a beam (no knot)."""
    top_z = workshop()
    area("key", (-0.5, -0.8, 1.45), (0.0, -0.1, 0.9), 140, 1.0, srgb(255, 232, 205))
    area("fill", (0.9, -0.7, 1.2), (0.0, -0.1, 0.9), 60, 1.4, srgb(255, 240, 224))
    pal_b = dict(PINE); pal_b["knot"] = PINE["late"]                # no dark knots in the measuring zone
    m = wood("pine_b", pal_b, seed=0.42, heart_r=0.0)
    beam("beam_b", 1.3, (-0.05, 0.0, top_z + BEAM / 2), m, rot=(0, math.radians(90), 0))
    bench_props(top_z, exclude_x=(-0.7, 0.62))
    meter = moisture_meter(A.lcd or "18")
    R = Matrix(((-1, 0, 0), (0, 0, -1), (0, -1, 0)))             # pins -> +Y (into the beam), display -> up
    yaw = Matrix.Rotation(math.radians(6), 3, "Z")
    meter.rotation_euler = (yaw @ R).to_euler()
    zc = top_z + 0.0157                                           # body (31 mm) rests on the bench
    face = -BEAM / 2
    dirv = yaw @ Vector((0, 1, 0))
    x0 = 0.02
    for f, ins in ((1, -0.05), (35, 0.0), (46, 0.003), (76, 0.003)):
        p = Vector((x0, face, zc)) - dirv * (0.012 - ins)
        meter.location = p; meter.keyframe_insert("location", frame=f)
    S.frame_start, S.frame_end = 1, 76
    camera([(1, (0.16, -0.42, top_z + 0.40), (0.02, -0.11, top_z + 0.02), 55), (76, (0.15, -0.39, top_z + 0.37), (0.02, -0.105, top_z + 0.02), 55)], fstop=5.0)


# ------------------------------------------------------------------ round 4: Polish single-family house + premium garden (C, G only)
def window_glass_mat():
    """Glass = fresnel mix of a clear transparent pass (interior and curtains visible) and a sharp sky/garden reflection."""
    m = bpy.data.materials.get("glass_fresnel")
    if m:
        return m
    m = bpy.data.materials.new("glass_fresnel"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; N.clear()
    out = N.new("ShaderNodeOutputMaterial"); tr = N.new("ShaderNodeBsdfTransparent")
    gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.015
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.32
    mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 0.38; mr.inputs[4].default_value = 1.0
    nt.links.new(lw.outputs["Fresnel"], mr.inputs[0])
    mx = N.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def mown_lawn(name="mown_lawn"):
    """Freshly mown lawn: even fresh green, mowing stripes (+-6 %), soft patches, fine blade relief - no weeds."""
    m, T = new_mat(name); b = T.b
    tc = T.n("ShaderNodeTexCoord"); P = tc.outputs["Object"]
    sp = T.n("ShaderNodeSeparateXYZ"); T.l(P, sp.inputs[0])
    stripe = T.math("GREATER_THAN", T.math("FRACT", T.math("MULTIPLY", sp.outputs[0], 1 / 1.6)), 0.5)
    patch = T.noise(P, 0.35, 3.0, 0.6); fine = T.noise(P, 220.0, 4.0, 0.7); tuft = T.noise(P, 45.0, 4.0, 0.7)
    c0, c1 = srgb(110, 146, 66), srgb(84, 116, 50)
    mid = T.noise(P, 7.0, 4.0, 0.65)
    col = T.mix(T.maprange(stripe, 0, 1, 0.0, 0.55), c0, c1)
    col = T.mix(T.maprange(mid.outputs["Fac"], 0.3, 0.7, 0.0, 0.5), col, srgb(72, 104, 44))
    col = T.mix(T.maprange(patch.outputs["Fac"], 0.35, 0.7, 0.0, 0.5), col, srgb(124, 146, 68))
    dry = T.noise(P, 0.12, 2.0, 0.5)
    col = T.mix(T.maprange(dry.outputs["Fac"], 0.55, 0.7, 0.0, 0.3), col, srgb(140, 142, 80))
    col = T.mix(T.maprange(fine.outputs["Fac"], 0.3, 0.7, 0.0, 0.4), col, srgb(64, 100, 38))
    col = T.mix(T.maprange(tuft.outputs["Fac"], 0.35, 0.65, 0.0, 0.45), col, srgb(128, 156, 74))
    # real blade detail: luminance of the scanned lawn (Poly Haven leafy_grass) modulates the mown green
    mpg = T.n("ShaderNodeMapping"); mpg.inputs["Scale"].default_value = (1 / 1.1, 1 / 1.1, 1 / 1.1); T.l(P, mpg.inputs[0])
    gi = T.img(ph_tex("leafy_grass", "diff"), mpg.outputs[0])
    gbw = T.n("ShaderNodeRGBToBW"); T.l(gi.outputs[0], gbw.inputs[0])
    gl_ = T.maprange(gbw.outputs[0], 0.12, 0.44, 0.6, 1.3)
    col = T.mix(1.0, col, T.comb(gl_, gl_, gl_), "MULTIPLY")
    T.l(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.78; b.inputs["Specular IOR Level"].default_value = 0.35
    b.inputs["Sheen Weight"].default_value = 0.35; b.inputs["Sheen Tint"].default_value = srgb(200, 230, 170) + (1,)
    bp = T.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.9; bp.inputs["Distance"].default_value = 0.006
    T.l(T.math("ADD", gbw.outputs[0], T.math("MULTIPLY", tuft.outputs["Fac"], 0.3)), bp.inputs["Height"]); T.l(bp.outputs[0], b.inputs["Normal"])
    return m


def slabs_mat(name="slabs"):
    """Large-format light warm-grey concrete terrace slabs (~60 x 60 cm, Poly Haven large_floor_tiles_02)."""
    return pbr(name, "large_floor_tiles_02", scale=1.8, tint=srgb(255, 246, 232), val=1.75, sat=0.55, bump=0.35)


def render_mat(name, tint=(240, 235, 226)):
    """Fine white render with a real, low-contrast plaster texture (Poly Haven white_plaster_02 luminance, +-8 %)."""
    m, T = new_mat(name); b = T.b
    tc = T.n("ShaderNodeTexCoord"); mp = T.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 1.2,) * 3
    T.l(tc.outputs["Object"], mp.inputs[0])
    im = T.img(ph_tex("white_plaster_02", "diff"), mp.outputs[0], proj="BOX")
    bw = T.n("ShaderNodeRGBToBW"); T.l(im.outputs[0], bw.inputs[0])
    v = T.maprange(bw.outputs[0], 0.15, 0.40, 0.90, 1.06)
    big = T.noise(tc.outputs["Object"], 0.6, 3.0, 0.6)
    v = T.math("MULTIPLY", v, T.maprange(big.outputs["Fac"], 0.35, 0.65, 0.96, 1.03))
    col = T.mix(1.0, srgb(*tint), T.comb(v, v, v), "MULTIPLY")
    T.l(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.92; b.inputs["Specular IOR Level"].default_value = 0.3
    bp = T.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.003
    T.l(bw.outputs[0], bp.inputs["Height"]); T.l(bp.outputs[0], b.inputs["Normal"])
    return m


def polish_house(name, cx, cy, rot_deg, W=12.0, D=9.0, H=5.8, pitch=35.0, openings=None, door=None, downpipes=(), furnish=False,
                 tint=(240, 235, 226), lit=0.0, plinth_z=None):
    """Modern Polish single-family house (2 storeys, light render, anthracite gable roof with overhang, gutter and
    downpipe, recessed anthracite PVC windows with aluminium sills, glass with reflections, curtains and interiors,
    large HS terrace door). Built in local coords: front facade at y = -D/2 facing -Y; then rotated/placed."""
    root = bpy.data.objects.new(name, None); FL.link(root, COL)
    def P(o):
        o.parent = root; return o
    render = render_mat(name + "_render", tint)
    plinth = plain(name + "_plinth", srgb(92, 90, 88), rough=0.8, noise_bump=0.5, col_var=0.15, noise_scale=30)
    anth = plain(name + "_anth", srgb(52, 54, 58), rough=0.4, spec=0.5)
    alu = plain(name + "_alu", srgb(80, 82, 86), rough=0.3, metal=0.8)
    roof_m = plain(name + "_roof", srgb(44, 44, 46), rough=0.55, noise_bump=0.3, noise_scale=60)
    glass = window_glass_mat()
    curtain = plain(name + "_curtain", srgb(196, 184, 166), rough=0.9, col_var=0.3, noise_scale=6)
    room = plain(name + "_room", srgb(150, 146, 140), rough=0.9, col_var=0.25, noise_scale=1.5)
    if lit:                                                        # evening: warm lamp-lit rooms behind the glass
        room = plain(name + "_room", srgb(150, 146, 140), rough=0.9, emis=(srgb(255, 196, 132), lit))
        curtain = plain(name + "_curtain", srgb(196, 184, 166), rough=0.9, emis=(srgb(255, 206, 150), lit * 0.45))
    openings = openings or []
    walls = FL.box(name + "_walls", (W, D, H), (0, 0, H / 2), render, COL, bevel=0); P(walls)
    cut = []
    rev = 0.14                                                     # window reveal depth
    for k, (ox, oz, ow, oh) in enumerate(openings + ([door] if door else [])):
        c = FL.box(f"{name}_cut{k}", (ow, 3.2, oh), (ox, -D / 2 + 1.45, oz + oh / 2), render, COL, bevel=0); P(c)   # opening into the room
        c.hide_render = True; c.hide_viewport = True; cut.append(c)
        # interior: dark-warm room box behind + curtains
        rbox(f"{name}_room{k}", (ow + 0.4, 0.02, oh + 0.3), (ox, -D / 2 + rev + 1.6, oz + oh / 2), room, bevel=0).parent = root
        isdoor = door is not None and (ox, oz, ow, oh) == tuple(door)
        cw = ow * (0.10 if isdoor else 0.24)
        for sx in (() if isdoor else (-1, 1)):          # HS terrace door: no curtains (clear view into the room)
            rbox(f"{name}_cur{k}_{sx}", (cw, 0.03, oh - 0.05), (ox + sx * (ow / 2 - cw / 2 - 0.04), -D / 2 + rev + 0.25, oz + oh / 2), curtain, bevel=0.01).parent = root
        # frame (70 mm profiles), mullion / sliding panel split, glass, sill
        fy = -D / 2 + rev
        ft = 0.07
        for nm, sz, lc in (("l", (ft, 0.08, oh), (ox - ow / 2 + ft / 2, fy, oz + oh / 2)), ("r", (ft, 0.08, oh), (ox + ow / 2 - ft / 2, fy, oz + oh / 2)),
                           ("b", (ow, 0.08, ft), (ox, fy, oz + ft / 2)), ("t", (ow, 0.08, ft), (ox, fy, oz + oh - ft / 2)),
                           ("m", (0.06 if not isdoor else 0.09, 0.09, oh), (ox + (0.0 if not isdoor else ow * 0.0), fy - 0.005, oz + oh / 2))):
            rbox(f"{name}_fr{k}{nm}", sz, lc, anth, bevel=0.004).parent = root
        g = rbox(f"{name}_gl{k}", (ow - 0.1, 0.01, oh - 0.1), (ox, fy - 0.01, oz + oh / 2), glass, bevel=0); g.parent = root
        g.visible_shadow = False
        if not isdoor:
            rbox(f"{name}_sill{k}", (ow + 0.1, rev + 0.06, 0.025), (ox, -D / 2 - 0.02, oz - 0.0125), alu, bevel=0.003).parent = root
        else:
            rbox(f"{name}_thr{k}", (ow, rev + 0.04, 0.02), (ox, -D / 2 + rev / 2, oz - 0.01), alu, bevel=0.002).parent = root
    if cut:
        un = cut[0]
        if len(cut) > 1:
            jn = bpy.data.meshes.new(name + "_cutters"); import bmesh as _b
            bm_ = _b.new()
            for c in cut:
                tmp = c.data.copy(); tmp.transform(Matrix.Translation(c.location)); bm_.from_mesh(tmp); bpy.data.meshes.remove(tmp)
            bm_.to_mesh(jn); bm_.free()
            un = bpy.data.objects.new(name + "_cutters", jn); FL.link(un, COL); un.parent = root; un.hide_render = True; un.hide_viewport = True
        bo = walls.modifiers.new("open", "BOOLEAN"); bo.operation = "DIFFERENCE"; bo.object = un; bo.solver = "EXACT"
    if plinth_z is None:
        rbox(name + "_plinth", (W + 0.02, D + 0.02, 0.45), (0, 0, 0.225), plinth, bevel=0).parent = root
    else:                                    # RVN-0004 final QA D2: plinth as a skin with the door opening left free, bottom below the ground
        zt, zb, th = 0.45, plinth_z, 0.05; dx0, dx1 = (door[0] - door[2] / 2, door[0] + door[2] / 2) if door else (0.0, 0.0)
        segs = [((-W / 2 - 0.01, dx0), (zb, zt)), ((dx1, W / 2 + 0.01), (zb, zt))] + ([((dx0, dx1), (zb, door[1] - 0.02))] if door else [])
        for i_, ((xa, xb), (za, zc)) in enumerate(segs):
            rbox(f"{name}_plinth{i_}", (xb - xa, th, zc - za), ((xa + xb) / 2, -D / 2 - 0.01 + th / 2, (za + zc) / 2), plinth, bevel=0).parent = root
        rbox(name + "_plinth_b", (W + 0.02, th, zt - zb), (0, D / 2 + 0.01 - th / 2, (zt + zb) / 2), plinth, bevel=0).parent = root
        for sx in (-1, 1):
            rbox(f"{name}_plinth_s{sx}", (th, D + 0.02, zt - zb), (sx * (W / 2 + 0.01 - th / 2), 0, (zt + zb) / 2), plinth, bevel=0).parent = root
    # gable roof along X with 0.55 m overhangs, fascia, gutter on the front eave, downpipe at the left corner
    t = math.tan(math.radians(pitch)); ov = 0.55; Rh = (D / 2) * t
    sl = math.hypot(D / 2 + ov, (D / 2 + ov) * t)
    for s in (-1, 1):
        rs = FL.box(f"{name}_roof{s}", (W + 2 * ov, sl, 0.18), (0, s * (D / 2 + ov) / 2, H + Rh - (D / 2 + ov) * t / 2 + 0.09), roof_m, COL, bevel=0)
        rs.rotation_euler = (-s * math.radians(pitch), 0, 0); P(rs)
    gv = [(-D / 2, H), (D / 2, H), (0, H + Rh)]
    for sx in (-1, 1):                                            # gable triangles (render)
        V = [(sx * W / 2, y_, z_) for y_, z_ in gv]
        me = bpy.data.meshes.new(f"{name}_gable{sx}"); me.from_pydata(V, [], [[0, 1, 2]]); me.materials.append(render)
        o = bpy.data.objects.new(f"{name}_gable{sx}", me); FL.link(o, COL); P(o)
        so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.3; so.offset = -sx * 1.0 if False else 0.0
    rbox(name + "_fascia", (W + 2 * ov, 0.03, 0.22), (0, -D / 2 - ov, H - ov * t + 0.02), anth, bevel=0.003).parent = root
    gut = FL.cyl(name + "_gutter", 0.065, W + 2 * ov, (0, -D / 2 - ov - 0.07, H - ov * t - 0.04), anth, COL, seg=20, rot=(0, math.radians(90), 0)); P(gut)
    for k, dx in enumerate((-W / 2 + 0.25,) + tuple(downpipes)):
        dp = FL.cyl(f"{name}_downpipe{k}", 0.05, H - ov * t, (dx, -D / 2 - 0.1, (H - ov * t) / 2), anth, COL, seg=16); P(dp)
        for zb in (1.2, 3.4):
            rbox(f"{name}_dpclip{k}_{zb}", (0.12, 0.1, 0.03), (dx, -D / 2 - 0.05, zb), anth, bevel=0.003).parent = root
    # white soffit under the front overhang (kills the green lawn bounce strip under the eaves)
    rbox(name + "_soffit", (W + 2 * ov, ov, 0.02), (0, -D / 2 - ov / 2, H - ov * t / 2 - 0.2), plain(name + "_soffit_m", srgb(236, 234, 228), 0.7), bevel=0,
         rot=(math.radians(pitch), 0, 0)).parent = root
    if furnish and door:            # minimal living room behind the HS door: floor, sofa, floor lamp, plant (seen in bokeh)
        ox, oz, ow, oh = door
        fy0 = -D / 2 + rev
        rbox(name + "_ifloor", (ow + 0.4, 1.7, 0.02), (ox, fy0 + 0.85, oz), plain(name + "_oak_floor", srgb(168, 128, 88), 0.5, col_var=0.2, noise_scale=4), bevel=0).parent = root
        fab = plain(name + "_sofa", srgb(118, 116, 112), 0.95, noise_bump=0.5, noise_scale=200)
        rbox(name + "_sofa_b", (2.0, 0.85, 0.42), (ox - 0.4, fy0 + 1.15, oz + 0.21), fab, bevel=0.04).parent = root
        rbox(name + "_sofa_back", (2.0, 0.2, 0.45), (ox - 0.4, fy0 + 1.5, oz + 0.62), fab, bevel=0.05).parent = root
        lampm = plain(name + "_lamp", srgb(30, 30, 32), 0.4, metal=0.6)
        c_ = FL.cyl(name + "_lamp_pole", 0.012, 1.5, (ox + 1.2, fy0 + 1.3, oz + 0.75), lampm, COL, seg=10); P(c_)
        sh_ = FL.cyl(name + "_lamp_shade", 0.18, 0.22, (ox + 1.2, fy0 + 1.3, oz + 1.55), plain(name + "_shade", srgb(236, 226, 206), 0.8,
                                                                                            emis=(srgb(255, 214, 160), 1.5)), COL, seg=24); P(sh_)
        pot = FL.cyl(name + "_pot", 0.16, 0.34, (ox - 1.6, fy0 + 0.55, oz + 0.17), plain(name + "_potm", srgb(70, 68, 64), 0.6), COL, seg=24); P(pot)

    root.location = (cx, cy, 0); root.rotation_euler = (0, 0, math.radians(rot_deg))
    return root


def golden_sun(energy=5.0, elev=14.0, az=240.0, sky_strength=0.10):
    world("brick_factory_01", 0.42, rot_deg=110, sky=dict(sky_type="NISHITA", sun_elevation=math.radians(elev), sun_rotation=math.radians(az - 90),
                                                           altitude=120.0, air_density=1.3, dust_density=2.4, _strength=sky_strength, sun_disc=False))
    return sun(energy, elev, az, color=srgb(255, 184, 120), angle=1.6)      # ~3400-3600 K, long soft shadows


def plank_fence(name, p0, p1, h=1.6, board=0.12, gap=0.02, post_step=2.4, seed=1):
    """Neighbour boundary: modern horizontal-board timber fence (stained larch), wooden posts. No metal."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = np.linalg.norm(p1 - p0); u = (p1 - p0) / L; ang = math.atan2(u[1], u[0]); c = (p0 + p1) / 2
    fm = wood(name + "_larch", dict(early=srgb(150, 108, 74), late=srgb(120, 82, 54), knot=srgb(96, 64, 40),
                                    end_early=srgb(140, 100, 70), end_late=srgb(110, 76, 50), heart=srgb(255, 255, 255)),
              seed=seed * 0.13, heart_r=0.0, checks=False, end_dust=False, rough_side=0.7)
    n = int(h / (board + gap))
    for k in range(n):
        beam(f"{name}_b{k}", L, (c[0], c[1], 0.08 + k * (board + gap) + board / 2), fm, rot=(0, math.radians(90), ang), w=board, h=0.022, r=0.001)
    for k in range(int(L / post_step) + 1):
        q = p0 + u * min(k * post_step, L)
        beam(f"{name}_p{k}", h + 0.1, (q[0] - u[1] * 0.04, q[1] + u[0] * 0.04, (h + 0.1) / 2), fm, rot=(0, 0, ang), w=0.09, r=0.002)


def neighbourhood(fences=(), trees=(), houses=()):
    """Closes the horizon: fences, scanned trees, neighbours' houses (rooflines in the bokeh)."""
    for i, (a, b) in enumerate(fences):
        plank_fence(f"fence{i}", a, b, seed=i + 1)
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -100))
        for k, (x, y, sc) in enumerate(trees):
            instance(tr, (x, y, 0), rot=(0, 0, k * 1.37), scale=sc)
    except Exception as e:
        print("WARN neighbourhood trees", e)
    for i, (x, y, rot) in enumerate(houses):
        polish_house(f"nh{i}", x, y, rot, W=10.0, D=8.5, openings=[(-2.8, 0.9, 1.4, 1.4), (2.6, 0.9, 1.4, 1.4), (-2.8, 3.3, 1.3, 1.3), (2.6, 3.3, 1.3, 1.3)],
                     door=(0.0, 0.02, 1.0, 2.2))


def lawn_grass(cx, cy, rx, ry, n, seed, avoid=(), scale=None, density=2200.0, h=(0.025, 0.055)):
    """Freshly mown lawn blades: dense thin triangular blade cards (25-55 mm) over a rectangle (cx +- rx, cy +- ry),
    3 greens + a few dry blades. Sits on the lawn texture so the near field reads as real short grass, not a carpet."""
    rnd = np.random.default_rng(seed)
    N_ = int(4 * rx * ry * density)
    x = cx + rnd.uniform(-rx, rx, N_); y = cy + rnd.uniform(-ry, ry, N_)
    keep = np.ones(N_, bool)
    for ax, ay, aw, ah in avoid:
        keep &= ~((np.abs(x - ax) < aw) & (np.abs(y - ay) < ah))
    x, y = x[keep], y[keep]; N_ = len(x)
    a = rnd.uniform(0, 2 * np.pi, N_); hh = rnd.uniform(*h, N_); w = rnd.uniform(0.002, 0.0035, N_)
    lean = rnd.normal(0, 0.25, N_); la = rnd.uniform(0, 2 * np.pi, N_)
    z0 = -0.06
    V = np.zeros((N_ * 3, 3))
    V[0::3] = np.c_[x - np.cos(a) * w, y - np.sin(a) * w, np.full(N_, z0)]
    V[1::3] = np.c_[x + np.cos(a) * w, y + np.sin(a) * w, np.full(N_, z0)]
    V[2::3] = np.c_[x + np.cos(la) * lean * hh, y + np.sin(la) * lean * hh, z0 + hh]
    F = np.arange(N_ * 3).reshape(-1, 3)
    me = bpy.data.meshes.new(f"lawn_blades_{seed}"); me.from_pydata(V.tolist(), [], F.tolist()); me.update()
    mats = [plain(f"blade_{seed}_{k}", c, rough=0.6, spec=0.35) for k, c in enumerate((srgb(96, 138, 54), srgb(118, 154, 62), srgb(78, 116, 44), srgb(156, 156, 92)))]
    for m in mats:
        m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.0
        me.materials.append(m)
    mi = rnd.choice(4, N_, p=[0.38, 0.32, 0.26, 0.04]).astype(np.int32)
    me.polygons.foreach_set("material_index", mi)
    ob = bpy.data.objects.new(f"lawn_blades_{seed}", me); FL.link(ob, COL)
    return ob


# ------------------------------------------------------------------ shot C round 9: scanned-leaf hedge, varied lawn
def sprig_lib():
    """Scanned leafy sprigs (Poly Haven shrub_04, CC0): the model's 4 sprigs as separate objects (origin at the stem
    base) in a collection that is NOT linked to the scene; geometry nodes instance them. The scanned material gets a
    per-instance colour variation (Object Info > Random: value +-12 %, slight yellow/blue-green shift)."""
    if "SPRIGS" in bpy.data.collections:
        return bpy.data.collections["SPRIGS"]
    root = import_ph_model("shrub_04", loc=(0, 0, 0))
    src = [o for o in root.children_recursive if o.type == "MESH"][0]
    me = src.data.copy(); me.transform(src.matrix_world)
    nv = len(me.vertices)
    par = np.arange(nv)
    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    ev = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", ev)
    for a, b_ in ev.reshape(-1, 2):
        ra, rb = find(a), find(b_)
        if ra != rb:
            par[ra] = rb
    comp = np.array([find(i) for i in range(nv)])
    co = np.empty(nv * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    cx = {c: co[comp == c, 0].mean() for c in np.unique(comp)}
    grp = np.searchsorted([0.09, 0.24, 0.385], [cx[c] for c in comp])        # 4 sprigs, split at the gaps in x
    coll = bpy.data.collections.new("SPRIGS")
    mat = me.materials[0]
    for g in range(4):
        bm_ = bmesh.new(); bm_.from_mesh(me); bm_.verts.ensure_lookup_table()
        bmesh.ops.delete(bm_, geom=[v for v in bm_.verts if grp[v.index] != g], context="VERTS")
        pts = np.array([v.co[:] for v in bm_.verts])
        base = Vector((pts[:, 0].mean(), pts[:, 1].mean(), pts[:, 2].min()))
        bmesh.ops.translate(bm_, verts=bm_.verts[:], vec=-base)
        m2 = bpy.data.meshes.new(f"sprig_{g}"); bm_.to_mesh(m2); bm_.free(); m2.materials.append(mat)
        ob = bpy.data.objects.new(f"sprig_{g}", m2); coll.objects.link(ob)
    for nm in {o.name for o in list(root.children_recursive) + [root]}:
        if nm in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
    T = NT(mat); b = T.b
    bc = b.inputs["Base Color"].links[0].from_socket
    # the scan is a pale sage green: shift it to a fresh hedge green (hornbeam / privet), +-12 % per sprig
    hs = T.n("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.5; hs.inputs["Value"].default_value = 0.55
    T.l(bc, hs.inputs["Color"])
    oi = T.n("ShaderNodeObjectInfo")
    hv = T.mix(T.maprange(oi.outputs["Random"], 0.0, 1.0), srgb(132, 196, 112), srgb(166, 204, 124))
    T.l(T.mix(1.0, hs.outputs[0], hv, "MULTIPLY"), b.inputs["Base Color"])
    return coll


def sprig_cover(emitter, density, seed, scale=(0.9, 1.5), tilt=0.55):
    """Scanned sprigs on the faces of emitter (base on the surface, growing along the face normal with a random tilt
    and spin, random variant and size); the emitter itself stays as the dark inner core.
    Round 10 (QA v4 flicker): the scatter is computed HERE in numpy with a fixed seed and stored as a point mesh
    (attributes var / scl / rot); geometry nodes only instance on those points. The previous version used the GN
    'Distribute Points on Faces' node, whose result was not reproducible between Blender processes (the hydrangea
    spheres got 124-155 sprigs depending on the process: the emitter's polygon/loop order and quad triangulation are
    not reproducible between processes), so frames rendered by different farm tasks had different hydrangeas and their shadows
    on the lawn jumped from frame to frame. Triangles are built here from canonically ordered polygons by a fixed fan split."""
    coll = sprig_lib()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = emitter.evaluated_get(dg); me = ev.to_mesh(); mw = ev.matrix_world.copy()
    # own triangulation: the emitter's polygon/loop order (bmesh UV sphere) and Blender's quad split are NOT
    # reproducible between processes, which is what made the scatter change per process
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    lv = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", lv)
    ls = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_start", ls)
    lt = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_total", lt)
    polys = []
    for s0, n_ in zip(ls, lt):                              # canonical form: start at the lowest vertex index (winding
        pv = list(lv[s0:s0 + n_]); i0 = pv.index(min(pv))   # kept), polygons sorted -> independent of the polygon/loop
        polys.append(tuple(pv[i0:] + pv[:i0]))              # order, which bmesh does not reproduce between processes
    tri = np.array([(pv[0], pv[j], pv[j + 1]) for pv in sorted(polys) for j in range(1, len(pv) - 1)], np.int64)
    ev.to_mesh_clear()
    a, b_, c = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    cr = np.cross(b_ - a, c - a); area = 0.5 * np.linalg.norm(cr, axis=1)
    keep = area > 1e-12; a, b_, c, cr, area = a[keep], b_[keep], c[keep], cr[keep], area[keep]
    nrm = cr / np.linalg.norm(cr, axis=1)[:, None]
    rng = np.random.default_rng(seed)
    n = int(round(area.sum() * density))
    ti = rng.choice(len(area), n, p=area / area.sum())
    u = rng.uniform(0, 1, n); v = rng.uniform(0, 1, n); flip = u + v > 1; u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
    P = a[ti] + (b_[ti] - a[ti]) * u[:, None] + (c[ti] - a[ti]) * v[:, None]
    var = rng.integers(0, 4, n); scl = rng.uniform(scale[0], scale[1], n)
    eul = np.c_[rng.uniform(-tilt, tilt, n), rng.uniform(-tilt, tilt, n), rng.uniform(0, 6.2832, n)]
    rot = np.zeros((n, 3))
    for k in range(n):
        q = Vector(nrm[ti[k]]).to_track_quat("Z", "Y")
        rot[k] = (q.to_matrix() @ Matrix(Euler(eul[k], "XYZ").to_matrix())).to_euler("XYZ")[:]
    pm = bpy.data.meshes.new(emitter.name + "_pts"); pm.vertices.add(n); pm.vertices.foreach_set("co", P.ravel())
    for nm, typ, arr in (("var", "INT", var.astype(np.int32)), ("scl", "FLOAT", scl.astype(np.float32)), ("rot", "FLOAT_VECTOR", rot.astype(np.float32).ravel())):
        at = pm.attributes.new(nm, typ, "POINT"); at.data.foreach_set("vector" if typ == "FLOAT_VECTOR" else "value", arr)
    pm.update()
    po = bpy.data.objects.new(emitter.name + "_pts", pm); FL.link(po, COL); po.matrix_world = mw
    ng = bpy.data.node_groups.new(emitter.name + "_gn", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N_ = ng.nodes; L_ = ng.links.new
    gi = N_.new("NodeGroupInput"); go = N_.new("NodeGroupOutput")
    m2p = N_.new("GeometryNodeMeshToPoints"); L_(gi.outputs[0], m2p.inputs["Mesh"])
    ci = N_.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = coll
    ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    def attr(nm, dt):
        na = N_.new("GeometryNodeInputNamedAttribute"); na.data_type = dt; na.inputs["Name"].default_value = nm
        return na.outputs[0]
    io = N_.new("GeometryNodeInstanceOnPoints")
    L_(m2p.outputs[0], io.inputs["Points"]); L_(ci.outputs[0], io.inputs["Instance"])
    io.inputs["Pick Instance"].default_value = True
    L_(attr("var", "INT"), io.inputs["Instance Index"])
    e2r = N_.new("FunctionNodeEulerToRotation"); L_(attr("rot", "FLOAT_VECTOR"), e2r.inputs[0]); L_(e2r.outputs[0], io.inputs["Rotation"])
    L_(attr("scl", "FLOAT"), io.inputs["Scale"])
    L_(io.outputs[0], go.inputs[0])
    md = po.modifiers.new("sprigs", "NODES"); md.node_group = ng
    return emitter


def sprig_hedge(name, p0, p1, height=1.7, depth=0.8, density=120, seed=2):
    """Clipped hedge from scanned leaf sprigs: a dark inner core (the emitter, inset so the sprigs make up the outer
    ~0.25 m) covered by thousands of randomly tilted/spun/scaled sprigs; sprig tips form a slightly shaggy envelope."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = np.linalg.norm(p1 - p0); u = (p1 - p0) / L; c = (p0 + p1) / 2
    core = plain("hedge_core_c", srgb(30, 42, 22), rough=0.9)
    hc = height - 0.24
    em = rbox(name, (L - 0.2, depth - 0.42, hc), (c[0], c[1], hc / 2), core, bevel=0.06, rot=(0, 0, math.atan2(u[1], u[0])))
    return sprig_cover(em, density, seed)


def sprig_ball(name, centre, radius, density=150, flowers=None, seed=3, squash=0.8, n_fl=30):
    """Rounded shrub (hydrangea) from scanned sprigs on an inner ellipsoid + flower heads (clusters of small florets)."""
    rnd_ = np.random.default_rng(seed)
    em = FL.sphere(name, radius * 0.62, tuple(centre), plain("shrub_core_c", srgb(28, 40, 20), 0.9), COL, seg=16, scale=(1, 1, squash))
    sprig_cover(em, density, seed, scale=(0.9, 1.35), tilt=0.5)
    if flowers:
        v = rnd_.normal(0, 1, (400, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; v[:, 2] = np.abs(v[:, 2]) * squash
        heads = v[v[:, 2] > 0.3][:n_fl // 3 + 6]
        fp, fn_ = [], []
        for hv in heads:
            hc_ = np.array(centre) + hv * radius * 1.0
            for _ in range(40):
                w = rnd_.normal(0, 1, 3); w /= np.linalg.norm(w)
                fp.append(tuple(hc_ + w * 0.07)); fn_.append(tuple(w))
        leaf_cloud(name + "_fl", fp, fn_, size=0.028, mats=flowers, seed=seed + 1, jitter=0.4)


C_GRAVEL = (-3.6, 2.25, -1.7, 2.3)        # shot C gravel band around the terrace (x0, x1, y0, y1)


def c_bed_edge_y(x):
    return 3.25 + 0.05 * np.sin(x * 3.1 + 0.4) + 0.03 * np.sin(x * 7.7 + 1.3)       # front edge of the bed under the hedge


def c_bed_edge_x(y):
    return 6.45 + 0.05 * np.sin(y * 2.9 + 1.1) + 0.03 * np.sin(y * 8.3 + 0.2)       # bed along the side hedge (x = 7)


C_HYDR = [(-1.8 + 1.7 * k, 3.05) for k in range(5)]     # hydrangeas in front of the hedge, each in a mulch ring (r ~0.5 m)


def c_in_bed(x, y):
    bed = (y > c_bed_edge_y(x)) | (x > c_bed_edge_x(y))
    for k, (hx, hy) in enumerate(C_HYDR):
        a = np.arctan2(y - hy, x - hx)
        bed |= np.hypot(x - hx, y - hy) < 0.50 + 0.04 * np.sin(5 * a + k) + 0.02 * np.sin(9 * a + 2 * k)
    return bed


def mown_lawn_c(name="mown_lawn_c"):
    """Shot C lawn: the mown lawn + natural variation - large lusher / drier patches, small blue-green clover patches,
    a worn, thinner band along the gravel edge, and a bark-mulch bed with a soft irregular edge under the hedges."""
    m = mown_lawn(name); T = NT(m); b = T.b
    src = b.inputs["Base Color"].links[0].from_socket
    tc = T.n("ShaderNodeTexCoord"); P = tc.outputs["Object"]
    sp = T.n("ShaderNodeSeparateXYZ"); T.l(P, sp.inputs[0]); x, y = sp.outputs[0], sp.outputs[1]
    n1 = T.noise(P, 0.8, 2.0, 0.5); n2 = T.noise(P, 2.2, 3.0, 0.6); n3 = T.noise(P, 5.0, 3.0, 0.6); n4 = T.noise(P, 18.0, 3.0, 0.6)
    col = T.mix(T.maprange(n1.outputs["Fac"], 0.5, 0.68, 0.0, 0.5), src, srgb(66, 100, 40))          # lusher, darker
    col = T.mix(T.maprange(n2.outputs["Fac"], 0.58, 0.72, 0.0, 0.55), col, srgb(152, 150, 86))       # drier, yellower
    col = T.mix(T.maprange(n3.outputs["Fac"], 0.62, 0.75, 0.0, 0.35), col, srgb(80, 112, 76))        # clover / moss
    # distance outside the gravel rectangle -> worn band (thin, dry grass with soil showing), irregular width
    x0, x1, y0, y1 = C_GRAVEL
    dx = T.math("MAXIMUM", T.math("MAXIMUM", T.math("SUBTRACT", x0, x), T.math("SUBTRACT", x, x1)), 0.0)
    dy = T.math("MAXIMUM", T.math("MAXIMUM", T.math("SUBTRACT", y0, y), T.math("SUBTRACT", y, y1)), 0.0)
    dist = T.vmath("LENGTH", T.comb(dx, dy), (0, 0, 0)).outputs["Value"]
    wb = T.math("MULTIPLY_ADD", n4.outputs["Fac"], 0.22, 0.04)
    worn = T.math("MULTIPLY", T.maprange(T.math("SUBTRACT", dist, wb), 0.06, -0.02), T.maprange(n3.outputs["Fac"], 0.3, 0.6, 0.55, 0.9))
    col = T.mix(worn, col, srgb(132, 118, 80))
    # bark-mulch beds (same edge curve as the blade scatter, + 1-2 cm fine wobble)
    ey = T.math("ADD", T.math("MULTIPLY", T.math("SINE", T.math("MULTIPLY_ADD", x, 3.1, 0.4)), 0.05), T.math("MULTIPLY", T.math("SINE", T.math("MULTIPLY_ADD", x, 7.7, 1.3)), 0.03))
    ex = T.math("ADD", T.math("MULTIPLY", T.math("SINE", T.math("MULTIPLY_ADD", y, 2.9, 1.1)), 0.05), T.math("MULTIPLY", T.math("SINE", T.math("MULTIPLY_ADD", y, 8.3, 0.2)), 0.03))
    wob = T.math("MULTIPLY", T.math("SUBTRACT", n4.outputs["Fac"], 0.5), 0.04)
    by = T.maprange(T.math("SUBTRACT", T.math("SUBTRACT", y, T.math("ADD", ey, 3.25)), wob), -0.015, 0.015)
    bx = T.maprange(T.math("SUBTRACT", T.math("SUBTRACT", x, T.math("ADD", ex, 6.45)), wob), -0.015, 0.015)
    bed = T.math("MULTIPLY", T.math("MAXIMUM", by, bx), T.maprange(y, -6.4, -6.2))
    for k, (hx, hy) in enumerate(C_HYDR):
        rx_ = T.math("SUBTRACT", x, hx); ry_ = T.math("SUBTRACT", y, hy)
        a = T.math("ARCTAN2", ry_, rx_)
        rr = T.math("ADD", T.math("MULTIPLY", T.math("SINE", T.math("MULTIPLY_ADD", a, 5.0, float(k))), 0.04),
                    T.math("MULTIPLY", T.math("SINE", T.math("MULTIPLY_ADD", a, 9.0, 2.0 * k)), 0.02))
        dk = T.vmath("LENGTH", T.comb(rx_, ry_), (0, 0, 0)).outputs["Value"]
        bed = T.math("MAXIMUM", bed, T.maprange(T.math("SUBTRACT", T.math("SUBTRACT", dk, T.math("ADD", rr, 0.50)), wob), 0.015, -0.015))
    mn = T.noise(P, 60.0, 4.0, 0.7)
    mulch = T.mix(T.maprange(mn.outputs["Fac"], 0.3, 0.7), srgb(52, 36, 24), srgb(96, 70, 46))
    col = T.mix(bed, col, mulch)
    hs = T.n("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.88; T.l(col, hs.inputs["Color"]); col = hs.outputs["Color"]
    T.l(col, b.inputs["Base Color"])
    T.l(T.mixf(bed, 0.78, 0.92), b.inputs["Roughness"])
    T.l(T.mixf(bed, 0.35, 0.0), b.inputs["Sheen Weight"])
    return m


def _desat(c, k):
    """move a linear RGB(A) colour k towards its luminance (k = 0.12 -> 12 % less saturated)"""
    r, g, b_ = c[0], c[1], c[2]; Y = 0.2126 * r + 0.7152 * g + 0.0722 * b_
    out = [Y + (v - Y) * (1 - k) for v in (r, g, b_)]
    return tuple(out) + tuple(c[3:])


def lawn_grass_c(x0, x1, y0, y1, density, seed):
    """Shot C lawn blades: density and height vary in soft patches (longer, lusher grass / short, thin grass), the
    worn band along the gravel is thinner and shorter, a few blades creep 2-6 cm over the gravel edge (base on the
    gravel), none in the mulch beds."""
    rnd = np.random.default_rng(seed)
    N_ = int((x1 - x0) * (y1 - y0) * density * 1.6)
    x = rnd.uniform(x0, x1, N_); y = rnd.uniform(y0, y1, N_)
    patch = 0.5 + 0.25 * np.sin(x * 1.7 + 0.3) * np.sin(y * 2.3 + 1.2) + 0.25 * np.sin(x * 4.1 + y * 3.3 + 2.0)   # 0..1
    gx0, gx1, gy0, gy1 = C_GRAVEL
    ddx = np.maximum(np.maximum(gx0 - x, x - gx1), 0); ddy = np.maximum(np.maximum(gy0 - y, y - gy1), 0)
    dist = np.hypot(ddx, ddy)
    inside = (x > gx0) & (x < gx1) & (y > gy0) & (y < gy1)
    creep = 0.02 + 0.04 * (0.5 + 0.5 * np.sin(y * 13.0 + 0.7) * np.sin(y * 5.1))
    on_gravel = inside & (np.minimum(gx1 - x, gy1 - y) < creep)
    worn = (~inside) & (dist < 0.10 + 0.08 * (0.5 + 0.5 * np.sin(y * 6.0 + x * 2.0)))
    keep_p = (0.45 + 0.55 * patch) * np.where(worn, 0.35, 1.0) * np.where(on_gravel, 0.25, 1.0)
    keep = (rnd.uniform(0, 1, N_) < keep_p) & ((~inside) | on_gravel)
    keep &= ~c_in_bed(x + rnd.uniform(-0.015, 0.015, N_), y + rnd.uniform(-0.015, 0.015, N_))
    x, y, patch, worn, on_gravel = x[keep], y[keep], patch[keep], worn[keep], on_gravel[keep]; N_ = len(x)
    a = rnd.uniform(0, 2 * np.pi, N_)
    hh = rnd.uniform(0.022, 0.05, N_) * (0.75 + 0.75 * patch) * np.where(worn, 0.6, 1.0)
    w = rnd.uniform(0.002, 0.0035, N_)
    lean = rnd.normal(0, 0.28, N_); la = rnd.uniform(0, 2 * np.pi, N_)
    z0 = np.where(on_gravel, -0.022, -0.062)
    V = np.zeros((N_ * 3, 3))
    V[0::3] = np.c_[x - np.cos(a) * w, y - np.sin(a) * w, z0]
    V[1::3] = np.c_[x + np.cos(a) * w, y + np.sin(a) * w, z0]
    V[2::3] = np.c_[x + np.cos(la) * lean * hh, y + np.sin(la) * lean * hh, z0 + hh]
    F = np.arange(N_ * 3).reshape(-1, 3)
    me = bpy.data.meshes.new(f"lawn_blades_c{seed}"); me.from_pydata(V.tolist(), [], F.tolist()); me.update()
    cols = tuple(_desat(c, 0.12) for c in (srgb(96, 138, 54), srgb(118, 154, 62), srgb(78, 116, 44), srgb(156, 156, 92), srgb(70, 104, 46)))
    mats = [plain(f"bladec_{seed}_{k}", c, rough=0.6, spec=0.35) for k, c in enumerate(cols)]
    for m in mats:
        m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.0
        me.materials.append(m)
    pr = np.array([0.34, 0.28, 0.22, 0.04, 0.12])
    mi = rnd.choice(5, N_, p=pr)
    dry = worn & (rnd.uniform(0, 1, N_) < 0.35)
    mi[dry] = 3
    me.polygons.foreach_set("material_index", mi.astype(np.int32))
    ob = bpy.data.objects.new(f"lawn_blades_c{seed}", me); FL.link(ob, COL)
    return ob


def knee_brace(name, x_face, sx, y, zt, mat, leg=0.5, t=0.07):
    """45-degree knee brace between a post face (x = x_face) and the beam underside (z = zt), ends cut flush (no gaps,
    no intersection). Object local Z runs along the brace so the wood grain follows it."""
    c = t * math.sqrt(2)
    P = [(x_face, zt - leg), (x_face + sx * leg, zt), (x_face + sx * (leg - c), zt), (x_face, zt - leg + c)]
    cen = Vector((sum(p[0] for p in P) / 4, y, sum(p[1] for p in P) / 4))
    rot = Matrix.Rotation(math.radians(45 * sx), 3, "Y"); inv = rot.inverted()
    V = []
    for yy in (-t / 2, t / 2):
        for px_, pz in P:
            V.append(tuple(inv @ (Vector((px_, y + yy, pz)) - cen)))
    F = [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); me.materials.append(mat)
    import bmesh as _bm
    bm_ = _bm.new(); bm_.from_mesh(me); _bm.ops.recalc_face_normals(bm_, faces=bm_.faces); bm_.to_mesh(me); bm_.free()
    ob = bpy.data.objects.new(name, me); ob.location = cen; ob.rotation_euler = rot.to_euler(); FL.link(ob, COL)
    bv = ob.modifiers.new("bev", "BEVEL"); bv.width = 0.0015; bv.segments = 2; bv.limit_method = "ANGLE"
    return ob


CHECK_C = dict(run=(145, 163), open=(147, 170))         # shot-C drying check timing (frames): runs from the free end, opens


def end_check(ob, L, frames, length=0.50, wmax=0.0045, depth=0.022):
    """Drying check on the top face starting at the free end (local z = +L/2) and running 0.5 m inward; it runs
    (tip moves) f145-163 and opens to ~4.5 mm by f170: real split of the mesh (one shape key per frame). Also writes
    a 'crack' attribute (final mask) for a slight darkening of the crevice."""
    me = ob.data
    V0 = np.array([v.co[:] for v in me.vertices])
    top = V0[:, 1] > BEAM / 2 - 1e-5
    zz = V0[:, 2]
    s = (L / 2 - zz) / length                                          # 0 at the end, 1 at 0.5 m in
    path = 0.004 + 0.0022 * np.sin(zz * 9.0 + 0.7) + 0.0009 * np.sin(zz * 31.0) + 0.0004 * np.sin(zz * 83.0)
    d = V0[:, 0] - path; ad = np.abs(d); sg = np.where(d >= 0, 1.0, -1.0)
    cell = BEAM / 96
    sk0 = ob.shape_key_add(name="Basis")
    keys = []
    for f in frames:
        tip = smooth01(f, CHECK_C["run"][0], CHECK_C["run"][1]) * 1.0
        op = smooth01(f, CHECK_C["open"][0], CHECK_C["open"][1])
        w = wmax * op * (1 - 0.65 * np.clip(s, 0, 1)) * np.clip((tip - s) / 0.18, 0, 1) * (s >= 0) * (s <= 1) * top
        co = V0.copy()
        co[:, 0] += sg * w / 2 * np.exp(-np.maximum(ad - w / 2, 0) / 0.004)
        endramp = np.clip((L / 2 - zz) / 0.008, 0, 1)                    # end cap stays planar: depth ramps in over 8 mm
        co[:, 1] -= depth * endramp * (1 - 0.6 * np.clip(s, 0, 1)) * np.clip(w / wmax * 2.5, 0, 1) * np.clip(1 - ad / (1.4 * cell), 0, 1) ** 0.8 * top
        kb = ob.shape_key_add(name=f"c{f:03d}", from_mix=False); kb.data.foreach_set("co", co.ravel()); keys.append((f, kb))
    fl = [f for f, _ in keys]
    for f, kb in keys:
        for ff, v in ((f - 1, 0.0), (f, 1.0), (f + 1, 0.0)):
            if ff > fl[-1]:
                v = 1.0 if f == fl[-1] else 0.0
            kb.value = v; kb.keyframe_insert("value", frame=ff)
    wf = wmax * (1 - 0.65 * np.clip(s, 0, 1)) * (s >= 0) * (s <= 1) * top
    att = me.attributes.new("crack", "FLOAT", "POINT")
    att.data.foreach_set("value", (np.clip(1 - ad / np.maximum(wf / 2 + cell, 1e-6), 0, 1) * (wf > 0)).astype(np.float32))


CAM_C_CLOSE = [(115, (2.10, -0.80, 2.45), (1.0, -0.40, 2.15), 40), (190, (2.085, -0.792, 2.447), (1.0, -0.40, 2.15), 40)]


def shot_C():
    """Wet beam already IN a structure (simple garden frame, no RIVON parts) dries in a time-lapse: colour/gloss change,
    a drying check opens along the top, the beam twists visibly against the straight dry neighbour; sun sweeps."""
    # Round 4: bright warm afternoon at a Polish single-family house; the terrace frame is being built next to it.
    sun(5.6, 30, 330, color=srgb(255, 214, 168), angle=1.2)
    world("brick_factory_01", 0.5, rot_deg=110, sky=dict(sky_type="NISHITA", sun_elevation=math.radians(30), sun_rotation=math.radians(240),
                                                          altitude=150.0, air_density=1.0, dust_density=1.5, _strength=0.16, sun_disc=False))
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), mown_lawn_c(), bevel=0)
    polish_house("c_house", -3.45 - 4.5, 0.3, 90.0, W=12.0, D=9.0,
                 openings=[(-4.0, 0.9, 1.4, 1.5), (3.8, 0.9, 1.4, 1.5), (-3.0, 3.35, 1.5, 1.45), (0.0, 3.35, 1.5, 1.45), (3.0, 3.35, 1.5, 1.45)],
                 door=(0.0, 0.02, 3.2, 2.3), downpipes=(1.9,), furnish=True)
    # close the horizon: neighbour fence + trees + a neighbour's house behind the hedge
    neighbourhood(fences=[((-12.0, 11.0), (16.0, 11.0)), ((16.0, 11.0), (16.0, -12.0))],
                  trees=[(-6.0, 14.0, 1.2), (1.5, 15.5, 1.1), (8.0, 13.5, 1.25), (13.0, 16.0, 1.1), (19.0, 6.0, 1.2), (19.5, -4.0, 1.1), (4.0, -5.5, 1.1)],
                  houses=[(-1.0, 21.0, 0.0)])
    # round 9: varied lawn with blades in patches + soft worn/creeping edge at the gravel and mulch beds; hedges and
    # hydrangeas from scanned leaf sprigs (Poly Haven shrub_04) instead of leaf cards
    lawn_grass_c(-3.2, 6.7, -2.6, 3.45, 2400.0, 71)
    sprig_hedge("c_hedge", (-3.0, 3.8), (7.0, 3.8), height=1.7, depth=0.8, density=125, seed=31)
    sprig_hedge("c_hedge2", (7.0, 3.8), (7.0, -6.0), height=1.7, depth=0.8, density=125, seed=32)
    flw = [plain("c_fl_a", srgb(236, 230, 216), rough=0.7), plain("c_fl_b", srgb(220, 190, 204), rough=0.7)]
    for k in range(5):
        sprig_ball(f"c_hydr_{k}", (-1.8 + 1.7 * k, 3.05, 0.1), 0.42, density=170, flowers=[flw[k % 2]], seed=40 + k)
    try:
        tr = import_ph_model("island_tree_02", loc=(0, 0, -100))
        for k, (x, y, sc) in enumerate(((9.5, 6.0, 1.2), (-1.0, 9.0, 1.0), (12.0, -2.0, 1.1))):
            instance(tr, (x, y, 0), rot=(0, 0, k * 1.7), scale=sc)
    except Exception as e:
        print("WARN trees C", e)
    rbox("c_terrace", (5.3, 3.4, 0.08), (-0.85, 0.3, -0.03), slabs_mat("slabs_c"), bevel=0.004)
    rbox("c_gravel", (5.9, 4.0, 0.05), (-0.65, 0.3, -0.045), pbr("gravel_c", "gravel_floor_02", scale=1.2, val=1.15, bump=0.8), bevel=0)
    rbox("c_curb", (0.06, 3.5, 0.10), (1.85, 0.3, -0.02), plain("curb", srgb(170, 168, 162), 0.8, noise_bump=0.4), bevel=0.004)
    m_dry = wood("pine_c_dry", seed=0.27)
    m = wood("pine_c", seed=0.33)
    T = NT(m); b = T.b
    wet = T.n("ShaderNodeValue"); wet.name = "WET"
    src = base_src(m)
    wcol = T.mix(1.0, src, srgb(132, 122, 110), "MULTIPLY")        # wet pine: darker, a touch greyer, not orange lacquer
    hs = T.n("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.82; hs.inputs["Value"].default_value = 0.80; T.l(wcol, hs.inputs["Color"])
    tc = T.n("ShaderNodeTexCoord"); pn = T.noise(tc.outputs["Object"], 7.0, 3.0, 0.6)
    local = T.math("MULTIPLY_ADD", pn.outputs["Fac"], 0.7, T.math("SUBTRACT", T.math("MULTIPLY", wet.outputs[0], 1.6), 0.5))
    wl = T.maprange(local, 0.25, 0.55)
    col = T.mix(wl, src, hs.outputs[0])
    ca = T.n("ShaderNodeAttribute"); ca.attribute_name = "crack"
    crk = T.n("ShaderNodeValue"); crk.name = "CRACK"
    cmask = T.math("MULTIPLY", T.maprange(ca.outputs["Fac"], 0.05, 0.5), crk.outputs[0])
    col = T.mix(cmask, col, srgb(40, 24, 12))
    T.l(col, b.inputs["Base Color"])
    rsrc = b.inputs["Roughness"].links[0].from_socket
    T.l(T.mixf(wl, rsrc, 0.34), b.inputs["Roughness"])
    T.l(T.math("MULTIPLY", wl, 0.25), b.inputs["Coat Weight"]); b.inputs["Coat Roughness"].default_value = 0.2
    # timing synced to the voice (shot frames): drying f15-110, twist f100-140 ("skrecic" f118-134), check f145-170 ("pekniec" f153-172)
    for f, v in ((1, 1.0), (15, 1.0), (110, 0.0)):
        wet.outputs[0].default_value = v; wet.outputs[0].keyframe_insert("default_value", frame=f)
    for f, v in ((1, 0.0), (150, 0.0), (170, 1.0)):
        crk.outputs[0].default_value = v; crk.outputs[0].keyframe_insert("default_value", frame=f)
    # timber frame under construction (no connectors): 6 posts on concrete pads, three beam lines resting on the
    # posts, 45-degree knee braces; the wet hero beam is the middle line, dry straight neighbours on both sides
    zt = 2.2
    pad = plain("c_pad", srgb(168, 164, 156), rough=0.85, noise_bump=0.6, col_var=0.15, noise_scale=40)
    for x in (-1.0, 1.0):
        for y in (-0.6, 0.0, 0.6):
            rbox(f"c_pad_{x}_{y}", (0.26, 0.26, 0.06), (x, y, 0.03), pad, bevel=0.006)
            rbox(f"c_pack_{x}_{y}", (0.1, 0.1, 0.01), (x, y, 0.065), plain("epdm", srgb(26, 26, 28), 0.8), bevel=0.001)   # 10 mm EPDM packer
            beam(f"c_post_{x}_{y}", zt - 0.07, (x, y, 0.07 + (zt - 0.07) / 2), m_dry, rot=(0, 0, 0))
            for sx in ((1,) if x < 0 else (-1,)):   # knee braces 70x70 toward the span, ends cut flush to post / beam
                knee_brace(f"c_brace_{x}_{y}_{sx}", x + sx * BEAM / 2, sx, y, zt, m_dry)
    Lb = 2.6
    beam("c_ref", Lb, (0.0, 0.0, zt + BEAM / 2), m_dry)          # straight, already dry neighbours
    beam("c_ref2", Lb, (0.0, 0.6, zt + BEAM / 2), wood("pine_c_dry2", seed=0.71))
    # material for the next bay stacked on the terrace
    for k in range(4):
        beam(f"c_stack_{k}", 3.0, (-0.6, -1.25 + 0.1 * k, 0.05 + 0.022 + BEAM / 2), m_dry, w=BEAM, r=0.002)
    for xb in (-1.7, 0.5):
        beam(f"c_stack_bear_{xb}", 0.5, (xb, -1.1, 0.05 + 0.011), m_dry, rot=(math.radians(90), 0, 0), w=0.022, h=0.06, r=0.001)
    # hero (wet) beam = nearest line; dense top face; local +Z = world +X (free end toward the camera), local +Y = up
    me_c = beam_mesh("beam_c", Lb, n_top=96, n_len=int(260 * Lb), r=0.0022)
    ob = bpy.data.objects.new("beam_c", me_c); FL.link(ob, COL); me_c.materials.append(m)
    ob.rotation_euler = (math.radians(90), 0, math.radians(90))
    end_check(ob, Lb, range(CHECK_C["run"][0], CHECK_C["open"][1] + 1))
    # twist 16 deg total (+-8 deg at the free ends; visualisation, mark "wizualizacja" in the edit) f100-140
    tw = ob.modifiers.new("twist", "SIMPLE_DEFORM"); tw.deform_method = "TWIST"; tw.deform_axis = "Z"
    for f, v in ((1, 0.0), (100, 0.0), (140, 16.0)):
        tw.angle = math.radians(v); tw.keyframe_insert("angle", frame=f)
    # it rocks on the posts: lift by the corner drop at the posts (6.2 deg there -> h*(cos+sin-1) = 4.8 mm, use 5.2 mm)
    for f, dz in ((1, 0.0), (100, 0.0), (140, 0.0052)):
        ob.location = (0.0, -0.6, zt + BEAM / 2 + dz); ob.keyframe_insert("location", frame=f)
    sl = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"][0]
    r0 = sl.rotation_euler.copy(); sl.keyframe_insert("rotation_euler", frame=1)
    sl.rotation_euler = (r0.x, r0.y, r0.z + math.radians(36)); sl.keyframe_insert("rotation_euler", frame=190)
    S.frame_start, S.frame_end = 1, 190
    top = zt + BEAM
    # wide 3/4 while it dries, then a soft push-in onto the free end (end face >= 200 px wide at 1080, kept in y 800-1100),
    # the straight dry neighbour stays in frame as the reference; hold through the check
    camera([(1, (2.20, -1.65, top + 0.95), (0.70, -0.32, top - 0.10), 35), (70, (2.12, -1.58, top + 0.90), (0.70, -0.32, top - 0.10), 35)] + CAM_C_CLOSE,
           fstop=6.3)


def shot_D():
    top_z = workshop()
    area("key", (-0.6, -0.9, 1.5), (0, 0, 1.2), 140, 1.0, srgb(255, 232, 205))
    area("fill", (0.9, -0.9, 1.2), (0, 0, 1.2), 60, 1.4)
    area("bar_glint", (0.5, -0.6, 1.9), (0.03, 0, 1.31), 60, 0.4, srgb(255, 244, 230), size_y=1.2)   # streak along the steel bar
    m = wood("pine_d", seed=0.58)
    Hb = 0.45
    beam("beam_d", Hb, (0.0, 0.0, top_z + Hb / 2), m, rot=(0, 0, math.radians(0)))
    bench_props(top_z, exclude_x=(-0.3, 0.3))
    cal, slide = calipers(A.lcd or "94.0", BEAM + 0.035)
    cal.location = (-BEAM / 2, -0.0, top_z + Hb + 0.010)
    for f, gap in ((1, BEAM + 0.030), (50, BEAM + 0.0), (92, BEAM + 0.0)):
        slide.location = (gap, 0, 0); slide.keyframe_insert("location", frame=f)
    S.frame_start, S.frame_end = 1, 92
    tb = top_z + Hb
    camera([(1, (0.13, -0.62, tb + 0.24), (0.035, 0.0, tb - 0.012), 50), (50, (0.12, -0.50, tb + 0.19), (0.045, 0.0, tb - 0.008), 50),
            (92, (0.11, -0.34, tb + 0.11), (0.06, 0.0, tb - 0.002), 50)], fstop=5.6)
    return cal, slide


def shot_E():
    top_z = workshop()
    area("key", (-0.5, -1.1, 1.7), (0.25, -0.05, 1.0), 170, 1.4, srgb(255, 232, 205))
    area("rim", (0.9, 0.9, 1.5), (0.2, -0.05, 1.0), 110, 0.8, srgb(248, 248, 250))          # neutral rim on the metal
    area("fill", (1.3, -0.6, 1.0), (0.2, -0.05, 1.0), 50, 1.6, srgb(246, 248, 252))
    area("top_strip", (0.25, -0.05, 1.7), (0.25, -0.05, 1.0), 60, 1.4, srgb(250, 250, 252), size_y=0.25)
    tro = trojak(neutral=True); tro.location = (0, 0, top_z + 0.100)      # lower socket (z -100..0) stands on the bench
    pal_e = dict(PINE); pal_e["knot"] = PINE["late"]
    m = wood("pine_e", pal_e, seed=0.27)
    yc, zc = -0.050, top_z + 0.100 + 0.050
    L = 0.50
    end_seat = 0.0025 + 0.0005
    # far end of the beam rests on an offcut + 9 mm ply shim on the bench (beam bottom at bench + 103 mm) -> stable
    off_m = wood("pine_off", seed=0.81)
    beam("support_block", 0.18, (0.44, yc, top_z + BEAM / 2), off_m, rot=(math.radians(90), 0, 0))
    rbox("shim", (0.11, 0.16, 0.0088), (0.44, yc, top_z + BEAM + 0.0044), pbr("ply_shim", "plywood", scale=0.6, bump=0.2), bevel=0.0008)
    b = beam("beam_e", L, (end_seat + L / 2 + 0.36, yc, zc), m)
    for f, xe in ((1, 0.36), (80, 0.012), (95, 0.0), (140, 0.0)):    # slows down over the last ~12 mm, seats, holds
        b.location = (end_seat + xe + L / 2, yc, zc); b.keyframe_insert("location", frame=f)
    sawdust(0.35, -0.22, top_z, 0.5, 0.35, n=900, seed=8, size=0.0011)
    bench_props(top_z, exclude_x=(-0.45, 1.2), shavings=False)
    # garden outside the workshop window (the camera sees it through the glass in the bokeh): hedge, trees, neighbour house
    leaf_hedge("e_hedge", (-6.0, 6.0), (4.0, 6.0), height=2.1, depth=0.9, density=500, seed=81)
    neighbourhood(trees=[(-3.5, 8.5, 1.2), (0.5, 10.0, 1.3), (-7.0, 11.0, 1.1), (3.0, 7.5, 0.9)], houses=[(-2.0, 17.0, 0.0)])
    gl = area("gap_glint", (0.55, -0.35, top_z + 0.42), (0.30, -0.05, top_z + 0.15), 25, 0.25, srgb(250, 250, 252))   # thin highlight on the arm mouth edge
    gl.visible_glossy = True
    S.frame_start, S.frame_end = 1, 146
    camera([(1, (0.80, -0.86, top_z + 0.33), (0.18, -0.04, top_z + 0.10), 50), (95, (0.56, -0.72, top_z + 0.27), (0.18, -0.06, top_z + 0.11), 44),
            (146, (0.468, -0.678, top_z + 0.239), (0.15, -0.06, top_z + 0.10), 40)], fstop=5.6)


def treated(name, depth, pith, heart_r, sapwood=True, side_tint=0.6, seed=0.0, cols=(srgb(100, 112, 64), srgb(124, 114, 62)),
            rag_range=(0.45, 1.4), lum_range=(0.5, 1.12), drips=False, end_lum=1.0):
    """Pine section. Treated zone on the cut (end) face = all sapwood (r > heart_r, ragged, 2-4 mm transition) for the
    pressure sample, or a ragged skin of ~depth from the faces for the dip sample. Treated colour: green-olive with
    blotchy value (+-10 %), a hint of copper, wood structure kept. Side faces: side_tint amount of the same colour."""
    palF = dict(PINE); palF["heart"] = srgb(222, 184, 150)          # warm pinkish-brown pine core, same on both samples
    palF["end_early"] = srgb(222, 196, 154); palF["end_late"] = srgb(204, 168, 120)   # soft early/late bands, no hairlines
    m = wood(name, palF, ring_w=0.0050, seed=seed, pith=pith, heart_r=heart_r if heart_r else 0.026, checks=False, end_dust=False, saw_marks=0.45)
    T = NT(m); b = T.b
    tc = T.n("ShaderNodeTexCoord"); sp = T.n("ShaderNodeSeparateXYZ"); T.l(tc.outputs["Object"], sp.inputs[0])
    sn = T.n("ShaderNodeSeparateXYZ"); T.l(tc.outputs["Normal"], sn.inputs[0])
    endmask = T.maprange(T.math("ABSOLUTE", sn.outputs[2]), 0.6, 0.85)
    # irregular heartwood outline for this sample only (lobes following the rings), material-local edit
    hn_ = T.N["HEART"]; src_h = hn_.inputs[0].links[0].from_socket
    lob = T.noise(tc.outputs["Object"], 13.0, 2.0, 0.55)
    T.l(T.math("MULTIPLY_ADD", T.math("SUBTRACT", lob.outputs["Fac"], 0.5), 0.022, src_h), hn_.inputs[0])
    x, y, z = sp.outputs
    ax = T.math("ABSOLUTE", x); ay = T.math("ABSOLUTE", y)
    edge = T.math("SUBTRACT", BEAM / 2, T.math("MAXIMUM", ax, ay))
    n1 = T.noise(tc.outputs["Object"], 70.0, 4.0, 0.65); n2 = T.noise(tc.outputs["Object"], 14.0, 3.0, 0.5)
    rag = T.maprange(T.math("MULTIPLY_ADD", n1.outputs["Fac"], 0.6, T.math("MULTIPLY", n2.outputs["Fac"], 0.4)), 0.3, 0.7, rag_range[0], rag_range[1])
    skin = T.maprange(T.math("SUBTRACT", edge, T.math("MULTIPLY", rag, depth)), 0.0006, -0.0006)
    if sapwood:          # treated = everything that is not heartwood (same mask the wood shader uses for the core colour)
        tz = T.math("MAXIMUM", T.math("SUBTRACT", 1.0, T.N["HEART"].outputs[0]), skin)
    elif False:
        dx = T.math("SUBTRACT", x, pith[0]); dy = T.math("SUBTRACT", y, pith[1])
        rr_ = T.vmath("LENGTH", T.comb(dx, dy), (0, 0, 0)).outputs["Value"]
        n3 = T.noise(tc.outputs["Object"], 40.0, 4.0, 0.6)
        n4 = T.noise(tc.outputs["Object"], 9.0, 2.0, 0.5)
        rr_ = T.math("MULTIPLY_ADD", T.math("SUBTRACT", n3.outputs["Fac"], 0.5), 0.008, rr_)
        rr_ = T.math("MULTIPLY_ADD", T.math("SUBTRACT", n4.outputs["Fac"], 0.5), 0.016, rr_)
        sap = T.maprange(T.math("SUBTRACT", rr_, heart_r), -0.0015, 0.0015)
        tz = T.math("MAXIMUM", sap, skin)
    else:
        tz = skin
    tz = T.math("MAXIMUM", T.math("MULTIPLY", tz, endmask), T.math("MULTIPLY", T.math("SUBTRACT", 1.0, endmask), side_tint))
    src = base_src(m)
    bwn = T.n("ShaderNodeRGBToBW"); T.l(src, bwn.inputs[0])
    lum = T.maprange(bwn.outputs[0], 0.15, 0.7, lum_range[0], lum_range[1])
    blot = T.noise(tc.outputs["Object"], 25.0, 4.0, 0.6)
    tcol = T.mix(T.maprange(blot.outputs["Fac"], 0.35, 0.65), cols[0], cols[1])   # green-olive .. olive-brown
    vn = T.noise(tc.outputs["Object"], 11.0, 3.0, 0.6)                              # +-10 % value, uneven uptake
    lum = T.math("MULTIPLY", lum, T.maprange(vn.outputs["Fac"], 0.3, 0.7, 0.88, 1.12))
    if end_lum != 1.0:   # bright end grain would bleach the rim: match the rim to the green of the sides
        lum = T.math("MULTIPLY", lum, T.mixf(endmask, 1.0, end_lum))
    if drips:   # dipped piece: vertical runs / drips on the side faces
        mp_ = T.n("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (60.0, 60.0, 2.5); T.l(tc.outputs["Object"], mp_.inputs[0])
        dn_ = T.noise(mp_.outputs[0], 1.0, 3.0, 0.6)
        lum = T.math("MULTIPLY", lum, T.mixf(endmask, T.maprange(dn_.outputs["Fac"], 0.35, 0.7, 0.86, 1.1), 1.0))
    cop = T.noise(tc.outputs["Object"], 9.0, 2.0, 0.5)
    tcol = T.mix(T.maprange(cop.outputs["Fac"], 0.6, 0.75, 0.0, 0.35), tcol, srgb(150, 112, 70))         # copper hint
    tint = T.mix(1.0, tcol, T.comb(lum, lum, lum), "MULTIPLY")
    col = T.mix(tz, src, tint)
    T.l(col, b.inputs["Base Color"])
    return m


def mono_rings(m, cx, cy, ring_w, ecc_amt=0.25, ecc_dir=0.0, seed=0.0):
    """Replace the end-grain ring phase of wood() material m by one that grows strictly with the radius at every angle
    (rings are closed curves that can never fold, cross or overhang): radius x eccentric growth (rings narrower toward
    ecc_dir, wider opposite), + a smooth angle-only offset (+-1.5 mm, <= 0.1 mm/deg, faded in from the pith) + about
    +-0.5 mm fine irregularity; ring widths vary per year via a monotonic warp of the ring index (same recipe as the
    shot-A hero end, round 8). Ring centre (pith) = (cx, cy) in object coordinates."""
    T_ = NT(m)
    hits = [nd for nd in T_.N if nd.type == "MATH" and nd.operation == "FRACT" and nd.inputs[0].links
            and nd.inputs[0].links[0].from_node.type == "MATH" and nd.inputs[0].links[0].from_node.operation == "DIVIDE"]
    assert len(hits) == 1, len(hits)
    tcn = T_.n("ShaderNodeTexCoord"); sp_ = T_.n("ShaderNodeSeparateXYZ"); T_.l(tcn.outputs["Object"], sp_.inputs[0])
    ddx = T_.math("SUBTRACT", sp_.outputs[0], cx); ddy = T_.math("SUBTRACT", sp_.outputs[1], cy)
    rad = T_.vmath("LENGTH", T_.comb(ddx, ddy), (0, 0, 0)).outputs["Value"]
    ang = T_.math("ARCTAN2", ddy, ddx)
    ecc = T_.math("MULTIPLY_ADD", T_.math("COSINE", T_.math("SUBTRACT", ang, ecc_dir)), ecc_amt, 1.0)
    ph0 = 6.2832 * seed
    aoff = T_.math("MULTIPLY", T_.math("SINE", T_.math("MULTIPLY_ADD", ang, 2.0, 0.7 + ph0)), 0.0010)
    aoff = T_.math("MULTIPLY_ADD", T_.math("SINE", T_.math("MULTIPLY_ADD", ang, 3.0, 2.1 + ph0)), 0.0005, aoff)
    aoff = T_.math("MULTIPLY_ADD", T_.math("SINE", T_.math("MULTIPLY_ADD", ang, 5.0, 0.4 + ph0)), 0.00025, aoff)
    fade = T_.math("DIVIDE", rad, T_.math("ADD", rad, 0.010))
    fn_ = T_.noise(tcn.outputs["Object"], 35.0, 2.0, 0.5)
    dd = T_.math("MULTIPLY", rad, ecc)
    dd = T_.math("MULTIPLY_ADD", aoff, fade, dd)
    dd = T_.math("MULTIPLY_ADD", T_.math("SUBTRACT", fn_.outputs["Fac"], 0.5), 0.0020, dd)
    u = T_.math("DIVIDE", dd, ring_w)
    ph_ = T_.math("MULTIPLY_ADD", T_.math("SINE", T_.math("MULTIPLY_ADD", u, 6.2832 / 7.3, 1.3 + ph0)), 0.35, u)
    ph_ = T_.math("MULTIPLY_ADD", T_.math("SINE", T_.math("MULTIPLY_ADD", u, 6.2832 / 3.1, 0.4 + ph0)), 0.12, ph_)
    T_.l(ph_, hits[0].inputs[0])
    return m


def shot_F():
    """Two 220 mm pine sections standing, cut faces up, 3/4 from above (~38 deg); raking warm light across the cut
    faces; slow 10 deg orbit; focus pulls from the pressure-treated to the dip-treated sample at ~f80 ("A jesli tak...")."""
    top_z = workshop(sun_az=150, sun_elev=16, sun_e=3.5)
    area("rake", (-0.75, 0.15, top_z + 0.40), (0.0, 0.0, top_z + 0.2), 300, 0.35, srgb(255, 222, 176))  # ~15 deg, harder: rings read
    area("fill", (0.6, -0.8, 1.6), (0, 0, 1.0), 45, 1.4)
    H = 0.22
    mp = treated("pine_press", 0.0035, pith=(0.014, -0.009), heart_r=0.024, sapwood=True, side_tint=1.0, seed=0.11,
                 cols=(srgb(96, 112, 60), srgb(128, 116, 60)), lum_range=(0.48, 1.15))
    # round 9: rings no longer a regular target. Ring centre 6 mm off the core centre toward the +x/-y edge, rings
    # narrower on that side (eccentric growth): the 24 mm ring then still coincides with the (unchanged) heartwood /
    # treated-zone outline, which stays exactly as before (it uses the core distance, not the ring phase).
    mono_rings(mp, 0.014 + 0.006 * math.cos(-0.5), -0.009 + 0.006 * math.sin(-0.5), 0.0050, ecc_amt=0.25, ecc_dir=-0.5, seed=0.3)
    # dipped piece: the SAME thin tint on all four sides as on the 3.5 +- 0.5 mm rim of the cut face (lighter green)
    md = treated("pine_dip", 0.0035, pith=(0.075, -0.085), heart_r=0.05, sapwood=False, side_tint=1.0, seed=0.63,
                 cols=(srgb(138, 150, 96), srgb(150, 146, 92)), rag_range=(0.72, 1.28), lum_range=(0.62, 1.1), drips=True, end_lum=0.6)
    secs = {}
    for name, m, x, rz in (("press", mp, -0.085, 8), ("dip", md, 0.085, -5)):
        secs[name] = beam(f"sec_{name}", H, (x, 0.0, top_z + H / 2), m, rot=(0, 0, math.radians(rz)), r=0.0025)
    # fine sawdust: replace the bench's generic flakes with fine warm dust + a few flakes and two small shavings
    for o in [o for o in bpy.data.objects if o.name.startswith("sawdust") and o.location.z == 0.0 and abs(o.data.vertices[0].co.z - top_z) < 0.01]:
        bpy.data.objects.remove(o, do_unlink=True)
    dm_ = [plain("dust_a", srgb(226, 194, 146), rough=0.95), plain("dust_b", srgb(204, 168, 118), rough=0.95)]
    sawdust(0.0, 0.02, top_z, 0.42, 0.22, n=1700, seed=13, size=0.00045, mat=dm_[0])
    sawdust(0.02, 0.0, top_z, 0.36, 0.2, n=260, seed=14, size=0.0011, mat=dm_[1])
    sh_m = plain("shaving_f", srgb(232, 202, 156), rough=0.55)
    shaving("shav_f0", (0.26, 0.10, top_z), 2.4, sh_m, width=0.02, seed=7)
    shaving("shav_f1", (-0.27, 0.13, top_z), 0.9, sh_m, width=0.018, seed=9)
    FL.cyl("pencil", 0.0035, 0.17, (0.20, -0.14, top_z + 0.0035), plain("pencil_m", srgb(206, 150, 40), 0.5), COL, seg=6, rot=(0, math.radians(90), math.radians(28)))
    bench_props(top_z, exclude_x=(-0.4, 0.45), shavings=False)
    S.frame_start, S.frame_end = 1, 220
    top = top_z + H
    cam = camera([(1, (-0.17, -0.47, top + 0.36), (0.0, 0.01, top - 0.03), 42), (220, (0.108, -0.501, top + 0.339), (0.0, 0.01, top - 0.03), 42)], fstop=4.0)
    foc = cam.data.dof.focus_object
    for f, x in ((1, -0.085), (72, -0.085), (96, 0.085), (220, 0.085)):
        foc.location = (x, 0.0, top - 0.005); foc.keyframe_insert("location", frame=f)


def _fcurves_of(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    out = list(getattr(act, "fcurves", []) or [])
    if not out:
        for layer in getattr(act, "layers", []):
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out += list(cb.fcurves)
    return out


def bake_soft_landing(ids, J, end):
    """Re-time the tail of a camera move: frames <= J keep the existing eased curve exactly (evaluated as ease_all
    would make it); after J every channel keeps its velocity and lets it die away with a cosine profile, reaching rest
    at `end` - a long, soft deceleration instead of a hard brake followed by a separate drift."""
    for idb in ids:
        fcs = _fcurves_of(idb)
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()
        vals = {(fc.data_path, fc.array_index): [fc.evaluate(f) for f in range(1, end + 1)] for fc in fcs}
        for fc in fcs:
            old = vals[(fc.data_path, fc.array_index)]
            v0 = old[J - 1] - old[J - 2]
            n = end - J
            new = old[:J]
            acc = old[J - 1]
            for i in range(1, n + 1):
                acc += v0 * 0.5 * (1 + math.cos(math.pi * i / n))
                new.append(acc)
            while len(fc.keyframe_points):
                fc.keyframe_points.remove(fc.keyframe_points[0])
            fc.keyframe_points.add(len(new))
            for f, v in enumerate(new, start=1):
                kp = fc.keyframe_points[f - 1]; kp.co = (f, v); kp.interpolation = "BEZIER"
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()


G_LAND = 125            # shot G: frames 1..125 unchanged; from 126 the move decelerates softly to rest at 165


def shot_G():
    """Closing beauty: the validated film pergola (exact STEP Stopa / Trojak 3D / Mocowanie belek 2, timber, wood screws
    seated in every hole; roof sheets removed - owner rule) as a terrace pergola at a modern Polish single-family house,
    warm low golden sun. Start close on the corner Trojak (logo to the camera), slow pull-back revealing the whole
    pergola big in frame; lower third = calm terrace slabs / mown lawn for the logo."""
    golden_sun(5.6, 14.0, 300.0)        # low golden sun from front-right: no sun sheen on the logo face at f1, facade lit
    rbox("lawn", (600, 600, 0.02), (0, 0, -0.07), mown_lawn(), bevel=0)
    root = FL.build_pergola("PERGOLA")
    for o in [o for o in bpy.data.objects if o.name.startswith("SHEET_")]:
        bpy.data.objects.remove(o, do_unlink=True)
    pc = powder_coat(neutral=2); pine = wood("pine_g", seed=0.61)
    for o in bpy.data.collections["PERGOLA"].all_objects:
        if o.type != "MESH":
            continue
        for i, ms in enumerate(o.material_slots):
            if ms.material and ms.material.name.startswith("RIVON_black_powder_coat"):
                ms.material = pc
            elif ms.material and ms.material.name.startswith("pine_planed"):
                ms.material = pine
    polish_house("g_house", 0.3, 5.45 + 4.5, 0.0, W=12.5, D=9.0,
                 openings=[(-4.4, 0.9, 1.4, 1.5), (4.6, 0.9, 1.6, 1.5), (-3.8, 3.35, 1.5, 1.45), (0.0, 3.35, 2.4, 1.45), (3.8, 3.35, 1.5, 1.45)],
                 door=(-0.3, 0.02, 4.0, 2.3), furnish=True)
    # close the horizon: neighbours' fences, tree belts and a neighbour roofline behind the hedges
    neighbourhood(fences=[((-12.0, -16.0), (-12.0, 18.0)), ((13.0, 18.0), (13.0, -16.0))],
                  trees=[(-14.5, -6.0, 1.2), (-15.0, 3.0, 1.3), (-14.0, 12.0, 1.1), (-17.5, -13.0, 1.2), (15.5, -8.0, 1.2), (16.0, 2.0, 1.1),
                         (15.0, 11.0, 1.3), (-4.0, 22.0, 1.2), (6.0, 23.0, 1.1), (-9.5, 16.0, 1.5), (10.5, 15.0, 1.5)],
                  houses=[(-24.0, 4.0, -90.0), (24.0, -2.0, 90.0)])
    # real grass blades near the camera path (never on the terrace, never in the logo zone)
    lawn_grass(0.0, -6.3, 4.6, 2.5, 0, 94, avoid=[(0.0, 0.9, 2.45, 4.75)], density=1800.0)   # foreground lawn below the terrace / logo zone
    lawn_grass(-4.3, -1.0, 1.9, 5.0, 0, 93, avoid=[(0.0, 0.9, 2.45, 4.75)], density=900.0)
    rbox("g_terrace", (4.6, 9.2, 0.08), (0.0, 0.9, -0.03), slabs_mat("slabs_g"), bevel=0.004)
    rbox("g_edge", (4.76, 9.36, 0.06), (0.0, 0.9, -0.04), plain("g_edge_m", srgb(150, 148, 144), 0.8, noise_bump=0.4), bevel=0.003)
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
        print("WARN trees G", e)
    gf = area("g_fill", (0.6, -6.5, 2.2), (-1.7, -2.95, 2.4), 500, 2.5, srgb(246, 244, 240))     # soft neutral bounce on the logo face
    gf.visible_glossy = False                        # no light-panel reflection in the terrace door glass
    S.frame_start, S.frame_end = 1, 165
    c = Vector((-1.70, -2.95, 2.55))                 # corner C1 (Trojak, logo face -Y)
    camera([(1, (-0.85, -4.05, 2.12), tuple(c + Vector((0.12, 0.0, -0.18))), 38),
            (145, (0.5, -8.5, 1.1), (0.0, 0.0, 1.6), 24),
            (165, (0.497, -8.47, 1.1), (0.0, 0.0, 1.6), 24)], fstop=5.6)          # end pose: all 4 posts in frame, then a near-hold drift (<0.5 %)
    bake_soft_landing([S.camera, S.camera.data, S.camera.data.dof.focus_object], G_LAND, 165)


SHOTS = {"A": shot_A, "A0": shot_A0, "B": shot_B, "C": shot_C, "D": shot_D, "E": shot_E, "F": shot_F, "G": shot_G}
_XM = HERE / "xmas_shots.py"                      # xmas series shots (PLAN_XMAS.md); share every helper above
exec(compile(_XM.read_text(), str(_XM), "exec"))
_A5 = HERE / "a05_shots.py"                       # RVN-0005 Akademia shots (only for --shot A05_*: they retune the PINE palette)
if A.shot.startswith("A05"):
    exec(compile(_A5.read_text(), str(_A5), "exec"))
SHOTS.update(XSHOTS)
res = SHOTS[A.shot]()
ease_all()
if A.shot in XBAKED:          # per-frame baked camera path: keep it exactly as computed (no re-easing between frames)
    for idb in (S.camera, S.camera.data, S.camera.data.dof.focus_object):
        for fc_ in _fcurves_of(idb):
            for kp in fc_.keyframe_points:
                kp.interpolation = "LINEAR"
    for c_ in XCUTS.get(A.shot, ()):               # hard cuts: hold the outgoing pose until the half-frame key (no blur smear)
        for idb in (S.camera, S.camera.data, S.camera.data.dof.focus_object):
            for fc_ in _fcurves_of(idb):
                for kp in fc_.keyframe_points:
                    if abs(kp.co.x - (c_ - 1)) < 1e-3:
                        kp.interpolation = "CONSTANT"
    for nm_ in XLIN:                               # per-frame keyed rigid parts (X16): exact linear hand-over between frames
        for fc_ in _fcurves_of(bpy.data.objects[nm_]):
            for kp in fc_.keyframe_points:
                kp.interpolation = "LINEAR"
    for ob_ in bpy.data.objects:                  # visibility switches stay switches (ease_all made them Bezier)
        for fc_ in _fcurves_of(ob_):
            if fc_.data_path in ("hide_render", "hide_viewport"):
                for kp in fc_.keyframe_points:
                    kp.interpolation = "CONSTANT"
if A.tags and A.shot in XTAGS:
    XTAGS[A.shot](A.tags); sys.exit(0)
if A.shot in ("A", "C"):      # per-frame shape-key states of the crack / dust: exact linear hand-over between frames
    for nm in (("hero_beam", "crack_dust") if A.shot == "A" else ("beam_c",)):
        sk_ = bpy.data.objects[nm].data.shape_keys
        if sk_ and sk_.animation_data and sk_.animation_data.action:
            act = sk_.animation_data.action
            fcs = list(getattr(act, "fcurves", []) or [])
            if not fcs:
                for layer in getattr(act, "layers", []):
                    for strip in layer.strips:
                        for cb in strip.channelbags:
                            fcs += list(cb.fcurves)
            for fc_ in fcs:
                for kp in fc_.keyframe_points:
                    kp.interpolation = "LINEAR"

if A.tags:
    # Tag anchor points for the edit (shot F): screen position at 1080x1920 (y from top) for every frame.
    #  press: a point on the treated green sapwood of the top face, between the core edge and the front-left corner
    #  dip:   a point on the dip rim, centred on the front edge of the top face, 1.5 mm in from the edge
    import json
    from bpy_extras.object_utils import world_to_camera_view
    S.render.resolution_x, S.render.resolution_y = 1080, 1920
    pts = {}
    for nm, loc in (("press", (-0.029, -0.036)), ("dip", (0.0, -BEAM / 2 + 0.0015))):
        ob = bpy.data.objects["sec_" + nm]
        zt_ = max(v.co.z for v in ob.data.vertices)
        pts[nm] = (ob, Vector((loc[0], loc[1], zt_)))
    out = {k: [] for k in pts}
    for f in range(1, S.frame_end + 1):
        S.frame_set(f)
        for k, (ob, lp) in pts.items():
            co = world_to_camera_view(S, S.camera, ob.matrix_world @ lp)
            out[k].append([round(co.x * 1080, 1), round((1 - co.y) * 1920, 1)])
    Path(A.tags).write_text(json.dumps(out))
    print("TAGS written", A.tags, {k: (v[0], v[-1]) for k, v in out.items()})
    sys.exit(0)

# calipers: the LCD follows the jaw (one digit set per frame, keyed visibility - render-farm safe, no handlers)
if A.shot == "D":
    cal, slide = res
    for o in [o for o in bpy.data.objects if o.name.startswith("cal_digits")]:
        bpy.data.objects.remove(o, do_unlink=True)
    on, off = bpy.data.materials["lcd_on"], bpy.data.materials["lcd_off"]
    final = A.lcd or "94.0"
    sets = {}
    for f in range(S.frame_start, S.frame_end + 1):
        S.frame_set(f)
        gap = slide.location.x * 1000.0
        txt = final if abs(gap - BEAM * 1000.0) < 0.05 else f"{gap:.1f}"
        sets.setdefault(txt, []).append(f)
    for txt, frames in sets.items():
        objs = seven_seg("cal_digits", txt, 0.0088, (0.0490, -0.0122, 0.0060), (math.radians(90), 0, 0), on, off, parent=slide)[0]
        for o in objs:
            for f in range(S.frame_start, S.frame_end + 1):
                o.hide_render = f not in frames; o.keyframe_insert("hide_render", frame=f)


# ------------------------------------------------------------------ render settings
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = A.spp
S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = A.adaptive; S.cycles.adaptive_min_samples = A.min_spp
S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"
if A.hq_denoise:
    S.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"; S.cycles.denoising_prefilter = "ACCURATE"
    try:
        S.cycles.denoising_quality = "HIGH"
    except Exception:
        pass
S.cycles.max_bounces = 6; S.cycles.diffuse_bounces = 3; S.cycles.glossy_bounces = 3; S.cycles.transmission_bounces = 2
S.cycles.transparent_max_bounces = 4; S.cycles.volume_bounces = 0
S.cycles.caustics_reflective = False; S.cycles.caustics_refractive = False
S.cycles.sample_clamp_indirect = 6.0; S.cycles.blur_glossy = 0.8
S.render.use_persistent_data = True
for _k, _v in globals().get("XCYC", {}).get(A.shot, {}).items():      # per-shot Cycles overrides (xmas_shots XCYC)
    setattr(S.cycles, _k, _v)
S.render.fps = 30
S.render.resolution_x, S.render.resolution_y = A.w, A.h
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
S.view_settings.exposure = {"A0": -0.45, "A": -0.35, "B": -0.6, "C": 0.45, "D": -0.2, "E": -0.2, "F": -0.3, "G": 0.1, **XEXPO}[A.shot] + EXPOSURE
S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 94
Path(A.out).mkdir(parents=True, exist_ok=True)
if A.still:
    S.frame_set(A.start); S.render.filepath = f"{A.out}/{A.shot}_{A.start:04d}.jpg"; bpy.ops.render.render(write_still=True)
else:
    S.frame_start, S.frame_end = A.start, A.end; S.render.filepath = f"{A.out}/f_####"; bpy.ops.render.render(animation=True)
