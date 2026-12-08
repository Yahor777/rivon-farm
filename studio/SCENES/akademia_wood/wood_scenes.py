"""RIVON Akademia — timber scenes (RVN-0001 "3 pytania do sprzedawcy drewna" and later wood topics).

blender -b -P wood_scenes.py -- --shot A --start 1 --end 130 --w 1080 --h 1920 --spp 128 --out DIR [--still]
Shots (30 fps):
  A  timber yard: stack of planed beams on bearers, slow push-in to the beam ends
  B  moisture meter: pins press into the side of a beam, LCD shows the reading (--lcd text)
  C  wet → dry: a wet beam dries in time-lapse, a drying check opens along the top, slight twist
  D  digital calipers close on a planed beam section (--lcd text)
  E  beam slides into the arm of the real RIVON Trojak 3D (exact STEP mesh), stops flush
  F  impregnation cutaway: pressure-treated vs dip-treated sections, cut faces up
Geometry of RIVON parts comes only from videos/rivon_film/cad (never edited)."""
import sys, math, argparse
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector, Euler

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "videos" / "rivon_film"))
import film_lib as FL

ap = argparse.ArgumentParser()
ap.add_argument("--shot", required=True); ap.add_argument("--start", type=int, default=1); ap.add_argument("--end", type=int, default=1)
ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=128)
ap.add_argument("--out", required=True); ap.add_argument("--lcd", default=""); ap.add_argument("--still", action="store_true")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
COL = FL.collection("WOOD")
BEAM = 0.094   # planed section of the series model (94 x 94 mm) - fits the Trojak socket in the layout


# ------------------------------------------------------------------ materials
def pine(name, tone=(0.62, 0.40, 0.20), dark=(0.44, 0.25, 0.11)):
    m = FL.mat_pine(); m.name = name
    for n in m.node_tree.nodes:
        if n.type == "VALTORGB" and len(n.color_ramp.elements) == 2 and abs(n.color_ramp.elements[0].position - 0.25) < 1e-3:
            n.color_ramp.elements[0].color = tone + (1,); n.color_ramp.elements[1].color = dark + (1,)
    b = m.node_tree.nodes["Principled BSDF"]
    bump = [n for n in m.node_tree.nodes if n.type == "BUMP"][0]
    bv = m.node_tree.nodes.new("ShaderNodeBevel"); bv.inputs["Radius"].default_value = 0.0018; bv.samples = 8
    m.node_tree.links.new(bv.outputs["Normal"], bump.inputs["Normal"])
    b.inputs["Subsurface Weight"].default_value = 0.04; b.inputs["Subsurface Radius"].default_value = (0.02, 0.008, 0.004)
    return m


def wet_dry(m, key_frames):
    """Darker, glossier when wet; animated value 'WET' (1 → 0) on a Value node."""
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N["Principled BSDF"]
    wet = N.new("ShaderNodeValue"); wet.name = "WET"
    src = b.inputs["Base Color"].links[0].from_socket
    mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    L(wet.outputs[0], mul.inputs[0]); L(src, mul.inputs[6]); mul.inputs[7].default_value = (0.52, 0.48, 0.44, 1)
    L(mul.outputs[2], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.62; rr.inputs["To Max"].default_value = 0.30
    L(wet.outputs[0], rr.inputs["Value"]); L(rr.outputs["Result"], b.inputs["Roughness"])
    for f, v in key_frames:
        wet.outputs[0].default_value = v; wet.outputs[0].keyframe_insert("default_value", frame=f)
    return wet


def check_crack(m, open_keys, length_axis="Z"):
    """Drying check along the top face: dark, slightly recessed line whose width animates. Object space."""
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 9.0; noise.inputs["Detail"].default_value = 6
    L(tc.outputs["Object"], noise.inputs["Vector"])
    wob = N.new("ShaderNodeMath"); wob.operation = "MULTIPLY_ADD"; wob.inputs[1].default_value = 0.006; wob.inputs[2].default_value = -0.003
    L(noise.outputs["Fac"], wob.inputs[0])
    off = N.new("ShaderNodeMath"); off.operation = "ADD"; L(sep.outputs["X"], off.inputs[0]); L(wob.outputs[0], off.inputs[1])
    ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L(off.outputs[0], ab.inputs[0])
    width = N.new("ShaderNodeValue"); width.name = "CRACK"
    top = N.new("ShaderNodeMath"); top.operation = "GREATER_THAN"; top.inputs[1].default_value = BEAM / 2 - 0.002; L(sep.outputs["Y"], top.inputs[0])
    lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; L(ab.outputs[0], lt.inputs[0]); L(width.outputs[0], lt.inputs[1])
    # crack fades out toward both beam ends (checks rarely run the full length)
    endf = N.new("ShaderNodeMapRange"); endf.inputs["From Min"].default_value = 0.42; endf.inputs["From Max"].default_value = 0.30
    absz = N.new("ShaderNodeMath"); absz.operation = "ABSOLUTE"; L(sep.outputs["Z"], absz.inputs[0]); L(absz.outputs[0], endf.inputs["Value"])
    mask = N.new("ShaderNodeMath"); mask.operation = "MULTIPLY"; L(lt.outputs[0], mask.inputs[0]); L(top.outputs[0], mask.inputs[1])
    mask2 = N.new("ShaderNodeMath"); mask2.operation = "MULTIPLY"; L(mask.outputs[0], mask2.inputs[0]); L(endf.outputs["Result"], mask2.inputs[1])
    dark = N.new("ShaderNodeMix"); dark.data_type = "RGBA"; L(mask2.outputs[0], dark.inputs[0])
    L(b.inputs["Base Color"].links[0].from_socket, dark.inputs[6]); dark.inputs[7].default_value = (0.03, 0.018, 0.01, 1)
    L(dark.outputs[2], b.inputs["Base Color"])
    bump = [n for n in N if n.type == "BUMP"][0]
    h = N.new("ShaderNodeMath"); h.operation = "MULTIPLY_ADD"; h.inputs[1].default_value = -1.0
    L(mask2.outputs[0], h.inputs[0]); L(bump.inputs["Height"].links[0].from_socket, h.inputs[2]); L(h.outputs[0], bump.inputs["Height"])
    for f, v in open_keys:
        width.outputs[0].default_value = v; width.outputs[0].keyframe_insert("default_value", frame=f)


def impregnated(m, depth, color=(0.36, 0.42, 0.20)):
    """Cut face shows the treated zone: tint within `depth` of the outer surface (object XY), ragged edge."""
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    ax = N.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"; L(sep.outputs["X"], ax.inputs[0])
    ay = N.new("ShaderNodeMath"); ay.operation = "ABSOLUTE"; L(sep.outputs["Y"], ay.inputs[0])
    mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; L(ax.outputs[0], mx.inputs[0]); L(ay.outputs[0], mx.inputs[1])
    edge = N.new("ShaderNodeMath"); edge.operation = "SUBTRACT"; edge.inputs[0].default_value = BEAM / 2; L(mx.outputs[0], edge.inputs[1])
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 60; noise.inputs["Detail"].default_value = 4
    L(tc.outputs["Object"], noise.inputs["Vector"])
    rag = N.new("ShaderNodeMath"); rag.operation = "MULTIPLY_ADD"; rag.inputs[1].default_value = depth * 0.35; rag.inputs[2].default_value = depth * 0.82
    L(noise.outputs["Fac"], rag.inputs[0])
    sm = N.new("ShaderNodeMapRange"); sm.inputs["From Min"].default_value = 0.0; sm.inputs["To Min"].default_value = 1.0; sm.inputs["To Max"].default_value = 0.0
    L(edge.outputs[0], sm.inputs["Value"]); L(rag.outputs[0], sm.inputs["From Max"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 0.5; L(sm.outputs["Result"], pw.inputs[0])
    L(pw.outputs[0], mix.inputs[0]); L(b.inputs["Base Color"].links[0].from_socket, mix.inputs[6]); mix.inputs[7].default_value = color + (1,)
    L(mix.outputs[2], b.inputs["Base Color"])


def dark_plastic(name, col=(0.035, 0.037, 0.04), rough=0.42):
    m = FL.simple(name, col + (1,), rough=rough)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 900
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.06
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def steel_brushed(name):
    m = FL.simple(name, (0.62, 0.63, 0.64, 1), rough=0.28, metal=1.0)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2, 600, 600)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = 0.22; r.inputs["To Max"].default_value = 0.34
    nt.links.new(n.outputs["Fac"], r.inputs["Value"]); nt.links.new(r.outputs["Result"], b.inputs["Roughness"])
    return m


def lcd_mat():
    m = FL.simple("lcd", (0.50, 0.56, 0.46, 1), rough=0.25)
    return m


def text_obj(name, s, size, loc, rot, mat, coll, extrude=0.0):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = extrude
    for fp in ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if Path(fp).exists():
            cu.font = bpy.data.fonts.load(fp); break
    ob = bpy.data.objects.new(name, cu); ob.location = loc; ob.rotation_euler = rot; ob.data.materials.append(mat); FL.link(ob, coll)
    return ob


def beam(name, length, loc, mat, rot=(0, math.radians(90), 0), bevel=0.0025):
    """Long axis = object Z (so end grain rings come out right), rotated to lie along world X by default."""
    ob = FL.box(name, (BEAM, BEAM, length), loc, mat, COL, bevel=bevel)
    ob.rotation_euler = rot
    return ob


# ------------------------------------------------------------------ environment
def world_daylight(strength=1.0, sun_elev=28, sun_rot=-35):
    w = bpy.data.worlds.new("sky"); S.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "NISHITA"
    except Exception:
        pass
    for attr, val in (("sun_elevation", math.radians(sun_elev)), ("sun_rotation", math.radians(sun_rot)), ("altitude", 300.0), ("air_density", 1.4), ("dust_density", 2.0)):
        if hasattr(sky, attr):
            setattr(sky, attr, val)
    nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.22 * strength
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.2 * strength; sun.angle = math.radians(1.5); sun.color = (1.0, 0.88, 0.74)
    so = bpy.data.objects.new("sun", sun); so.rotation_euler = (math.radians(90 - sun_elev), 0, math.radians(sun_rot + 180)); FL.link(so, COL)


def area(name, loc, target, energy, size, color=(1.0, 0.9, 0.8)):
    L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.size = size; L.color = color
    o = bpy.data.objects.new(name, L); o.location = loc; FL.link(o, COL)
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o


def ground_gravel():
    m = FL.simple("gravel", (0.33, 0.31, 0.28, 1), rough=0.9)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 140
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color = (0.22, 0.2, 0.18, 1); rp.color_ramp.elements[1].color = (0.46, 0.43, 0.39, 1)
    nt.links.new(vo.outputs["Distance"], rp.inputs[0]); nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.8
    nt.links.new(vo.outputs["Distance"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); g = bpy.context.active_object; g.data.materials.append(m); FL.link(g, COL)


def workbench(top_z=0.85):
    """Oiled beech workbench top + soft background: carpentry workshop feel, warm."""
    top = FL.box("bench", (1.8, 0.9, 0.06), (0, 0, top_z - 0.03), pine("beech", (0.66, 0.46, 0.27), (0.55, 0.36, 0.2)), COL, bevel=0.004)
    top.rotation_euler = (0, 0, 0)
    wall = FL.box("wall", (6, 0.1, 4), (0, 2.6, 2), FL.simple("plaster", (0.80, 0.76, 0.70, 1), rough=0.85), COL, bevel=0)
    floor = FL.box("floor", (12, 12, 0.02), (0, 0, -0.01), FL.simple("concrete", (0.42, 0.40, 0.37, 1), rough=0.8), COL, bevel=0)
    return top


def camera(keys, lens=50, fstop=4.0, focus=None):
    cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); FL.link(cam, COL); S.camera = cam
    cam.data.lens = lens; cam.data.sensor_width = 36
    if focus is not None:
        cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop
        foc = bpy.data.objects.new("FOCUS", None); FL.link(foc, COL); cam.data.dof.focus_object = foc
    for f, loc, tgt in keys:
        cam.location = loc; cam.keyframe_insert("location", frame=f)
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.keyframe_insert("rotation_euler", frame=f)
        if focus is not None:
            foc.location = tgt; foc.keyframe_insert("location", frame=f)
    ease_all()
    return cam


def ease_all():
    """Soft camera ease (brand: cubic-bezier(.45,0,.2,1)) — Bezier keys with auto-clamped handles, no linear moves."""
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if not ad or not ad.action:
            continue
        for fc in getattr(ad.action, "fcurves", []) or []:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


# ------------------------------------------------------------------ shots
def shot_A():
    world_daylight(1.0, 24, -60); ground_gravel()
    m = pine("pine_yard")
    # stack: 5 layers x 6 beams on bearers, under a simple timber shed roof (shade + warm bounce)
    for layer in range(5):
        for i in range(6):
            x = (i - 2.5) * (BEAM + 0.012); z = 0.12 + layer * (BEAM + 0.025) + BEAM / 2
            ln = 4.0 + 0.04 * ((i * 7 + layer * 3) % 5)
            b = beam(f"stack_{layer}_{i}", ln, (x, ln / 2 - 0.02 * ((i + layer) % 3), z), m, rot=(math.radians(-90), 0, 0))
        for j, y in enumerate((0.3, 1.9, 3.5)):
            FL.box(f"bearer_{layer}_{j}", (0.75, 0.04, 0.025), (0, y, 0.12 + layer * (BEAM + 0.025) - 0.0125 + (0.0 if layer else -0.05)), m, COL, bevel=0.002)
    for k, x in enumerate((-2.2, 2.2)):
        for y in (-0.5, 5.0):
            FL.box(f"shed_post_{k}_{y}", (0.12, 0.12, 3.2), (x, y, 1.6), m, COL, bevel=0.004)
    FL.box("shed_roof", (5.2, 6.4, 0.06), (0, 2.25, 3.25), FL.simple("roof", (0.18, 0.17, 0.16, 1), rough=0.7), COL, bevel=0.0)
    for i in range(3):                      # second stack behind (out of focus depth)
        for j in range(4):
            beam(f"back_{i}_{j}", 4.0, (3.2 + j * 0.11, 2.0, 0.17 + i * 0.12), m, rot=(math.radians(-90), 0, 0))
    S.frame_start, S.frame_end = 1, 130
    camera([(1, (0.55, -1.45, 0.62), (0.0, 0.0, 0.42)), (130, (0.30, -0.78, 0.50), (0.0, 0.0, 0.40))], lens=40, fstop=2.8, focus=True)


def shot_B():
    workbench(); world_daylight(0.6, 30, 20)
    area("key", (-0.9, -0.9, 1.7), (0, 0, 0.85), 260, 1.2)
    area("rim", (1.2, 0.8, 1.2), (0, 0, 0.9), 120, 0.6, (1.0, 0.82, 0.62))
    m = pine("pine_b"); bm = beam("beam_b", 1.2, (0.0, 0.0, 0.85 + BEAM / 2), m)
    # pin-type moisture meter: body, LCD, two steel pins; pins press 6 mm into the beam's top face
    meter = bpy.data.objects.new("METER", None); FL.link(meter, COL)
    pl = dark_plastic("meter_body"); grip = dark_plastic("meter_grip", (0.09, 0.10, 0.11), 0.7)
    body = FL.box("m_body", (0.068, 0.030, 0.165), (0, 0, 0.11), pl, COL, bevel=0.009); body.parent = meter
    g = FL.box("m_grip", (0.071, 0.032, 0.06), (0, 0, 0.16), grip, COL, bevel=0.01); g.parent = meter
    scr = FL.box("m_lcd", (0.046, 0.002, 0.034), (0, -0.0152, 0.085), lcd_mat(), COL, bevel=0.002); scr.parent = meter
    txt = text_obj("m_txt", A.lcd or "--", 0.013, (0, -0.0164, 0.085), (math.radians(90), 0, 0), FL.simple("seg", (0.02, 0.03, 0.02, 1), rough=0.5), COL)
    txt.parent = meter
    lab = text_obj("m_lab", "%", 0.006, (0.017, -0.0164, 0.075), (math.radians(90), 0, 0), FL.simple("seg2", (0.02, 0.03, 0.02, 1)), COL); lab.parent = meter
    st = steel_brushed("pins")
    for x in (-0.012, 0.012):
        p = FL.cyl(f"pin_{x}", 0.0011, 0.014, (x, 0, 0.022), st, COL, seg=16); p.parent = meter
        cap = FL.cyl(f"pincap_{x}", 0.004, 0.006, (x, 0, 0.031), grip, COL, seg=24); cap.parent = meter
    top = 0.85 + BEAM
    for f, z in ((1, top + 0.06), (40, top - 0.006 + 0.0), (80, top - 0.006)):
        meter.location = (0.05, 0.0, z - 0.015); meter.keyframe_insert("location", frame=f)
    meter.rotation_euler = (0, math.radians(-8), 0)
    S.frame_start, S.frame_end = 1, 80
    camera([(1, (0.30, -0.33, top + 0.13), (0.05, 0.0, top + 0.06)), (80, (0.24, -0.27, top + 0.10), (0.05, 0.0, top + 0.06))], lens=85, fstop=4.0, focus=True)


def shot_C():
    workbench(); world_daylight(0.6, 30, 20)
    area("key", (-1.0, -0.8, 1.8), (0, 0, 0.85), 240, 1.2); area("rim", (1.1, 1.0, 1.3), (0, 0, 0.9), 140, 0.6, (1.0, 0.82, 0.62))
    m = pine("pine_c"); wet_dry(m, [(1, 1.0), (40, 1.0), (140, 0.0)]); check_crack(m, [(1, 0.0), (70, 0.0), (150, 0.0018)])
    b = beam("beam_c", 1.0, (0.0, 0.0, 0.85 + BEAM / 2), m)
    tw = b.modifiers.new("twist", "SIMPLE_DEFORM"); tw.deform_method = "TWIST"; tw.deform_axis = "Z"
    tw.angle = 0.0; tw.keyframe_insert("angle", frame=70); tw.angle = math.radians(5); tw.keyframe_insert("angle", frame=160)
    sub = b.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 0
    b.modifiers.move(1, 0)
    bm = b.data
    import bmesh
    bmm = bmesh.new(); bmm.from_mesh(bm); bmesh.ops.subdivide_edges(bmm, edges=[e for e in bmm.edges if abs((e.verts[0].co - e.verts[1].co).z) > 0.5], cuts=40); bmm.to_mesh(bm); bmm.free()
    S.frame_start, S.frame_end = 1, 165
    top = 0.85 + BEAM
    camera([(1, (0.62, -0.55, top + 0.32), (0.10, 0.0, top - 0.02)), (165, (0.40, -0.50, top + 0.24), (0.05, 0.0, top - 0.02))], lens=50, fstop=5.6, focus=True)


def shot_D():
    workbench(); world_daylight(0.6, 30, 20)
    area("key", (-0.8, -0.9, 1.6), (0, 0, 0.9), 240, 1.0); area("rim", (1.0, 0.9, 1.2), (0, 0, 0.9), 140, 0.5, (1.0, 0.82, 0.62))
    m = pine("pine_d")
    # beam standing up, cut face toward camera; calipers close horizontally across the section
    b = beam("beam_d", 0.6, (0.0, 0.0, 0.85 + 0.30), m, rot=(0, 0, 0))
    st = steel_brushed("cal_steel"); pl = dark_plastic("cal_body")
    cal = bpy.data.objects.new("CAL", None); FL.link(cal, COL)
    z0 = 0.85 + 0.60 - 0.04
    bar = FL.box("cal_bar", (0.30, 0.0035, 0.016), (0.10, -0.075, z0), st, COL, bevel=0.0006); bar.parent = cal
    fj = FL.box("cal_fixed", (0.008, 0.0035, 0.05), (-BEAM / 2 - 0.004, -0.075, z0 - 0.02), st, COL, bevel=0.0005); fj.parent = cal
    slide = bpy.data.objects.new("SLIDE", None); FL.link(slide, COL); slide.parent = cal
    sj = FL.box("cal_jaw", (0.008, 0.0035, 0.05), (0, -0.075, z0 - 0.02), st, COL, bevel=0.0005); sj.parent = slide
    hs = FL.box("cal_house", (0.07, 0.012, 0.03), (0.035, -0.081, z0 + 0.004), pl, COL, bevel=0.003); hs.parent = slide
    scr = FL.box("cal_lcd", (0.040, 0.001, 0.014), (0.035, -0.0875, z0 + 0.006), lcd_mat(), COL, bevel=0.001); scr.parent = slide
    tx = text_obj("cal_txt", A.lcd or "--", 0.0075, (0.035, -0.0882, z0 + 0.006), (math.radians(90), 0, 0), FL.simple("seg3", (0.02, 0.03, 0.02, 1)), COL); tx.parent = slide
    # the beam faces sit at x = +-0.047; jaws close from +0.075 to touching
    for f, x in ((1, BEAM / 2 + 0.035), (60, BEAM / 2 + 0.004), (90, BEAM / 2 + 0.004)):
        slide.location = (x, 0, 0); slide.keyframe_insert("location", frame=f)
    cal.location = (0, 0.075 - 0.0, 0)
    S.frame_start, S.frame_end = 1, 90
    camera([(1, (0.08, -0.42, z0 + 0.16), (0.02, 0.0, z0 - 0.01)), (90, (0.05, -0.34, z0 + 0.13), (0.02, 0.0, z0 - 0.01))], lens=70, fstop=5.6, focus=True)


def shot_E():
    workbench(); world_daylight(0.7, 30, 20)
    area("key", (-1.0, -1.0, 1.8), (0, 0, 0.95), 300, 1.2); area("rim", (1.2, 1.0, 1.4), (0, 0, 1.0), 160, 0.6, (1.0, 0.82, 0.62))
    # exact Trojak 3D mesh (three STEP bodies), black powder coat
    V, F, off = [], [], 0
    for fn in ("Trojak_3D_s0", "Trojak_3D_s1", "Trojak_3D_s2"):
        v, f = FL.read_stl(str(REPO / "videos/rivon_film/cad" / f"{fn}.stl")); V.append(v); F.append(f + off); off += len(v)
    V = np.vstack(V) * 0.001; F = np.vstack(F)
    V[:, 1] *= -1; V[:, 2] *= -1                 # layout orientation diag(1,-1,-1): post socket down, beam arms up
    me = FL.mesh_from_arrays("TROJAK", V, F); tro = bpy.data.objects.new("TROJAK", me); FL.link(tro, COL)
    tro.data.materials.append(FL.mat_steel())
    bv = tro.modifiers.new("bv", "BEVEL"); bv.width = 0.0008; bv.segments = 2; bv.limit_method = "ANGLE"
    tro.location = (0, 0, 0.85 + 0.1)          # lower cube sits on the bench
    # arm along +X spans x 0..0.300, z 0.95+0..0.1; beam axis along X at the arm centre
    m = pine("pine_e")
    yc, zc = -0.05, 0.95 + 0.05                # arm channel centre after the layout flip
    b = beam("beam_e", 1.1, (1.10, yc, zc), m)
    for f, xc in ((1, 1.10), (70, 0.556), (130, 0.556)):   # beam end travels from 0.25 m outside to the corner wall
        b.location = (xc, yc, zc); b.keyframe_insert("location", frame=f)
    S.frame_start, S.frame_end = 1, 130
    camera([(1, (0.95, -0.62, 1.24), (0.28, -0.05, 1.0)), (130, (0.80, -0.55, 1.18), (0.22, -0.05, 1.0))], lens=50, fstop=5.6, focus=True)


def shot_F():
    workbench(); world_daylight(0.6, 30, 20)
    area("key", (-0.7, -0.9, 1.7), (0, 0, 0.9), 260, 1.0); area("rim", (1.0, 0.9, 1.2), (0, 0, 0.9), 140, 0.5, (1.0, 0.82, 0.62))
    mp = pine("pine_press"); impregnated(mp, 0.022)
    md = pine("pine_dip"); impregnated(md, 0.0025)
    for name, m, x in (("press", mp, -0.085), ("dip", md, 0.085)):
        beam(f"sec_{name}", 0.18, (x, 0, 0.85 + 0.09), m, rot=(0, 0, math.radians(4 if x < 0 else -3)))
    S.frame_start, S.frame_end = 1, 218
    top = 0.85 + 0.18
    camera([(1, (-0.18, -0.36, top + 0.30), (0.0, 0.0, top)), (218, (0.12, -0.34, top + 0.28), (0.0, 0.0, top))], lens=60, fstop=8, focus=True)


{"A": shot_A, "B": shot_B, "C": shot_C, "D": shot_D, "E": shot_E, "F": shot_F}[A.shot]()

# ------------------------------------------------------------------ render settings
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = A.spp; S.cycles.use_denoising = True
S.cycles.max_bounces = 8; S.render.fps = 30
S.render.resolution_x, S.render.resolution_y = A.w, A.h
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Base Contrast"
S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 94
Path(A.out).mkdir(parents=True, exist_ok=True)
if A.still:
    S.frame_set(A.start); S.render.filepath = f"{A.out}/{A.shot}_{A.start:04d}.jpg"; bpy.ops.render.render(write_still=True)
else:
    S.frame_start, S.frame_end = A.start, A.end; S.render.filepath = f"{A.out}/f_####"; bpy.ops.render.render(animation=True)
