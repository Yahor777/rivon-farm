import bpy, sys, math, numpy as np
sys.path.insert(0, "/home/claude/rivon-farm/videos/rivon_film")
import film_lib as F
argv = sys.argv[sys.argv.index("--")+1:]
part, res, f0, f1, spp, out = argv[0], int(argv[1]), int(argv[2]), int(argv[3]), int(argv[4]), argv[5]
NF = int(argv[6]) if len(argv) > 6 else 120
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
files = {"trojak": ["Trojak_3D_s0", "Trojak_3D_s1", "Trojak_3D_s2"], "stopa": ["Stopa_s0"], "mocow": ["Mocowanie_belek_2_s0"]}[part]
V, Fc = [], []; off = 0
for fn in files:
    v, f = F.read_stl(f"/home/claude/rivon-farm/videos/rivon_film/cad/{fn}.stl")
    V.append(v); Fc.append(f + off); off += len(v)
V = np.vstack(V) * 0.001
if part == "trojak": V[:,1] *= -1; V[:,2] *= -1
Fc = np.vstack(Fc)
c = (V.min(0) + V.max(0)) / 2; V -= c
size = float(np.linalg.norm(V.max(0) - V.min(0)))
me = F.mesh_from_arrays("PART", V, Fc)
ob = bpy.data.objects.new("PART", me); sc.collection.objects.link(ob)
for p in ob.data.polygons: p.use_smooth = False
ob.data.materials.append(F.mat_steel())
bv = ob.modifiers.new("bv", "BEVEL"); bv.width = 0.0012; bv.segments = 3; bv.limit_method = "ANGLE"; bv.harden_normals = False
bpy.context.view_layer.objects.active = ob

piv = bpy.data.objects.new("PIV", None); sc.collection.objects.link(piv)
ob.parent = piv
tilt = {"trojak": (0.0, 0.0, 0.0), "stopa": (0, 0, 0), "mocow": (0, 0, 0)}[part]
for fr in range(1, NF + 1):
    t = (fr - 1) / NF
    piv.rotation_euler = (0, 0, 0.35 + 1.25 * math.pi * t)
    piv.keyframe_insert("rotation_euler", frame=fr)
for fc in piv.animation_data.action.fcurves if hasattr(piv.animation_data.action, "fcurves") else []:
    for k in fc.keyframe_points: k.interpolation = "LINEAR"
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 85
d = size * 3.2
cam.location = (0, -d * math.cos(math.radians(24)), d * math.sin(math.radians(24)))
cam.rotation_euler = (math.radians(66), 0, 0)
def area(name, loc, energy, color, sz):
    L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.color = color; L.size = sz
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = loc
    dvec = -np.array(loc); dvec /= np.linalg.norm(dvec)
    import mathutils
    o.rotation_euler = mathutils.Vector(dvec).to_track_quat("-Z", "Y").to_euler()
s = size
area("KEY", (-1.6*s, -1.8*s, 1.9*s), 55*s*s*3.0, (1.0, 0.86, 0.70), 1.4*s)
area("RIM", (2.0*s, 1.6*s, 1.2*s), 420*s*s*3.0, (1.0, 0.62, 0.28), 0.5*s)
area("RIM2", (-2.2*s, 1.4*s, 0.4*s), 260*s*s*3.0, (1.0, 0.72, 0.42), 0.4*s)
area("FILL", (0.6*s, -3.2*s, 0.5*s), 30*s*s*3.0, (1.0, 0.85, 0.66), 1.2*s)
area("TOP", (0, 0, 3.0*s), 120*s*s*3.0, (1.0, 0.92, 0.82), 2.5*s)
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
nt = w.node_tree; bgn = nt.nodes["Background"]
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.7; mr.inputs["From Max"].default_value = 0.9
rp = nt.nodes.new("ShaderNodeValToRGB")
rp.color_ramp.elements[0].color = (0.02, 0.012, 0.008, 1); rp.color_ramp.elements[1].color = (1.0, 0.80, 0.58, 1)
rp.color_ramp.elements[1].position = 0.75
nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
nt.links.new(mr.outputs["Result"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], bgn.inputs[0])
bgn.inputs[1].default_value = 0.85
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = spp
sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = res
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.cycles.max_bounces = 6
sc.frame_start, sc.frame_end = f0, f1
sc.render.filepath = out + "/f_####"
bpy.ops.render.render(animation=True)
