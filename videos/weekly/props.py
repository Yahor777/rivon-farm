"""Props for the 'zastosowanie' episodes: what the finished RIVON pergola is used for.
Furniture comes from the film's prop library (film_props, merged meshes) and is dropped into place piece by piece,
MBD-style; the carport gets the owner-supplied Dodge RAM 1500 that drives in under the pergola.
Pergola clear interior: x +-1.62, y +-2.9; paving top at z = -0.10."""
import math
import numpy as np
import bpy, mathutils
from mathutils import Vector, Matrix, Quaternion
import film_lib as FL
import film_props as P

PAD_TOP = -0.10


class Prop:
    def __init__(self, root, t0, h=1.6, spin=0.0):
        self.root, self.t0, self.h, self.spin = root, t0, h, spin
        self.M0 = root.matrix_world.copy()


def _group(coll, name, loc, rot, build):
    g = P.G(coll, name, (0, 0, 0), 0.0); build(g); obs = g.flush()
    root = bpy.data.objects.new(f"PROP_{name}", None); coll.objects.link(root)
    for o in obs:
        o.parent = root
    root.location = (loc[0], loc[1], PAD_TOP); root.rotation_mode = "QUATERNION"
    root.rotation_quaternion = Quaternion((0, 0, 1), rot)
    return root


def build(kind, t0):
    """-> dict(props=[Prop], car=root or None).  t0 = film frame when the first piece starts to fall."""
    coll = FL.collection("PROPS"); props = []; car = None
    def add(name, loc, rot, fn, dt, h=1.4):
        r = _group(coll, name, loc, rot, fn); bpy.context.view_layer.update(); props.append(Prop(r, t0 + dt, h))
    if kind == "jadalnia":
        add("table", (0, 0), 0.0, lambda g: P.trestle_table(g, 0, 0, 2.2, 0.92, along="y", top="teak"), 0)
        add("bench_l", (-0.78, 0), 0.0, lambda g: P.bench(g, 0, 0, 2.0, along="y", mat="teak"), 6)
        add("bench_r", (0.78, 0), 0.0, lambda g: P.bench(g, 0, 0, 2.0, along="y", mat="teak"), 9)
        def tableware(g):
            for y in (-0.7, 0.0, 0.7):
                for x, side in ((-0.26, -1), (0.26, 1)):
                    P.plate(g, x, y, 0.76); P.cup(g, x + 0.13 * side * -1, y + 0.18, 0.76)
            P.bowl(g, 0, -0.35, 0.76, 0.15, "lemon", 2); P.bowl(g, 0, 0.35, 0.76, 0.13, "bread", 3)
        add("tableware", (0, 0), 0.0, tableware, 16, h=0.6)
    elif kind == "relaks":
        add("rug", (0.0, 0.2), 0.0, lambda g: g.box((0, 0, 0.006), (2.4, 3.0, 0.012), "cream"), 0, h=0.8)
        add("sofa", (0.0, -1.05), 0.0, lambda g: P.sofa(g, 0, 0, 3, 0.0, seat="cream", frame="graphite", cushions=("terra", "teal")), 5)
        add("coffee", (0.0, 0.25), 0.0, lambda g: P.coffee_table(g, 0, 0, 1.1, 0.65, 0.38, "teak"), 9)
        add("arm_l", (-0.75, 1.55), math.pi, lambda g: P.armchair(g, 0, 0, 0.0, seat="cream", frame="graphite"), 12)
        add("arm_r", (0.75, 1.55), math.pi, lambda g: P.armchair(g, 0, 0, 0.0, seat="cream", frame="graphite"), 14)
        def deco(g):
            P.cup(g, -0.25, 0.1, 0.38); P.cup(g, -0.1, 0.18, 0.38); P.bowl(g, 0.25, 0.0, 0.38, 0.13, "lemon", 5)
        add("deco", (0.0, 0.25), 0.0, deco, 18, h=0.5)
    elif kind == "grill":
        add("grill", (1.05, 2.15), 0.0, lambda g: P.kettle_grill(g, 0, 0), 0)
        add("table", (-0.15, -0.55), 0.0, lambda g: P.trestle_table(g, 0, 0, 1.8, 0.9, along="y", top="teak"), 4)
        for j, (x, y, r) in enumerate(((-0.75, -1.1, math.pi / 2), (-0.75, 0.0, math.pi / 2), (0.45, -1.1, -math.pi / 2), (0.45, 0.0, -math.pi / 2))):
            add(f"chair{j}", (x, y), 0.0, (lambda xx, yy, rr: (lambda g: P.dining_chair(g, 0, 0, rr)))(x, y, r), 8 + 3 * j)
        def tableware(g):
            for y in (-0.9, -0.2):
                P.plate(g, -0.38, y, 0.76); P.plate(g, 0.08, y, 0.76)
            P.bowl(g, -0.15, 0.45, 0.76, 0.16, "meat", 1)
        add("tableware", (-0.15, -0.55), 0.0, tableware, 22, h=0.6)
    elif kind == "carport":
        car = import_ram(coll)
    for p in props:
        p.root.matrix_world = p.M0
    return dict(props=props, car=car)


def pose(PR, f):
    for p in PR["props"]:
        u = (f - p.t0) / 16.0
        vis = u >= 0
        k = 1 - (1 - max(0.0, min(1.0, u))) ** 2.4
        M = Matrix.Translation((0, 0, p.h * (1 - k))) @ p.M0
        p.root.matrix_world = M
        for o in p.root.children:
            o.hide_render = o.hide_viewport = not vis


# ------------------------------------------------------------------------------------------------ carport: Dodge RAM 1500
BODY_WHITE = ("Material_6", "Material_16")
GLASS = ("Material_2",)
RIMS = ("Material_9", "Material_17", "Material_27", "Material_29", "Material_30", "Material_12")


def import_ram(coll):
    """Owner-supplied Dodge RAM 1500 (geometry untouched), gloss black.  Body merged into one mesh for speed;
    the four wheels are found by position and get their own pivots so they roll while the truck drives in."""
    from pathlib import Path
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(Path(FL.HERE) / "ram.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    for m in {ms.material for o in new if o.type == "MESH" for ms in o.material_slots if ms.material}:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None: continue
        if m.name in BODY_WHITE:
            b.inputs["Base Color"].default_value = (0.004, 0.004, 0.005, 1); b.inputs["Metallic"].default_value = 0.2
            b.inputs["Roughness"].default_value = 0.28; b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.03
        elif m.name in GLASS:
            b.inputs["Base Color"].default_value = (0.01, 0.014, 0.018, 1); b.inputs["Roughness"].default_value = 0.04
            b.inputs["Specular IOR Level"].default_value = 1.0
        elif m.name in RIMS:
            b.inputs["Metallic"].default_value = 0.9; b.inputs["Roughness"].default_value = 0.32
        else:
            b.inputs["Roughness"].default_value = 0.55
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == "MESH"]
    # wheels: parts low and wide (|x| > 0.72, top below 0.9 m), clustered front/rear along y
    def bb(o):
        v = [o.matrix_world @ Vector(c) for c in o.bound_box]
        return Vector([min(p[i] for p in v) for i in range(3)]), Vector([max(p[i] for p in v) for i in range(3)])
    wheel = {}
    for o in meshes:
        lo, hi = bb(o); c = (lo + hi) / 2
        if hi.z < 0.95 and abs(c.x) > 0.72 and (hi - lo).length < 1.1:
            key = ("R" if c.x > 0 else "L") + ("F" if c.y > 0 else "B"); wheel.setdefault(key, []).append(o)
    wheel_ids = {id(o) for obs in wheel.values() for o in obs}
    body_list = [o for o in meshes if id(o) not in wheel_ids]
    empties = [o.name for o in new if o.type != "MESH"]
    root = bpy.data.objects.new("CAR_ROOT", None); coll.objects.link(root)
    def join(obs, name):
        obs = [o for o in obs if o.type == "MESH"]
        if not obs: return None
        bpy.ops.object.select_all(action="DESELECT")
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); j = bpy.context.view_layer.objects.active
        j.name = name; return j
    wheels = {}
    for key, obs in wheel.items():
        j = join(obs, f"CAR_WHEEL_{key}")
        lo, hi = bb(j); c = (lo + hi) / 2
        piv = bpy.data.objects.new(f"CAR_PIVOT_{key}", None); coll.objects.link(piv); piv.location = (c.x, c.y, c.z); piv.parent = root
        bpy.context.view_layer.update()
        mw = j.matrix_world.copy(); j.parent = piv; j.matrix_world = mw
        wheels[key] = (piv, (hi.z - lo.z) / 2)
    for nm in empties:                                   # flatten the SketchUp hierarchy before joining
        o = bpy.data.objects.get(nm)
        if o is None: continue
        for c in list(o.children):
            mw = c.matrix_world.copy(); c.parent = None; c.matrix_world = mw
    body = join(body_list, "CAR_BODY")
    mw = body.matrix_world.copy(); body.parent = root; body.matrix_world = mw
    for nm in empties:
        o = bpy.data.objects.get(nm)
        if o is not None: bpy.data.objects.remove(o, do_unlink=True)
    for o in [body] + [w[0] for w in wheels.values()] + [c for w in wheels.values() for c in w[0].children]:
        for c in list(o.users_collection): c.objects.unlink(o)
        coll.objects.link(o)
    root["wheels"] = list(wheels.keys())
    return dict(root=root, wheels=wheels)


def pose_car(car, f, t0, t1, y_from, y_to, z=PAD_TOP):
    """Drive in along -Y (front first) and brake to a stop under the pergola; wheels roll with the distance travelled."""
    if car is None: return
    u = max(0.0, min(1.0, (f - t0) / (t1 - t0)))
    k = 1 - (1 - u) ** 2.2                            # decelerating
    y = y_from + (y_to - y_from) * k
    car["root"].location = (0.0, y, z); car["root"].rotation_mode = "QUATERNION"
    car["root"].rotation_quaternion = Quaternion((0, 0, 1), 0.0)            # model front faces -Y: drives in forwards, grille to the camera
    dist = abs(y - y_from)
    for key, (piv, r) in car["wheels"].items():
        piv.rotation_mode = "XYZ"; piv.rotation_euler = (dist / max(r, 0.2), 0, 0)
