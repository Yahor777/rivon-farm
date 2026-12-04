"""RIVON v2 camera language (owner 04.12.2026: brighter light, no look-alike episodes, interesting angles, close-ups AND wide
shots, but no "operator with shaky hands").  Pure Python, no Blender.

Each shot is filmed with a different *rig*, like a real commercial crew would: drone (top-down / fly-in), jib-crane, dolly,
slider, long telephoto from far away, macro with rack focus, low "worm" wide.  The engine plays the keys as a smooth spline,
speed curve per shot, no shake (only a slow drone float of a few cm).

Coordinates: pergola at the origin, posts (+-1.70, +-2.95), top 2.60, footing top 0.00, floor -0.25; the flat-pack kit lies at
x 3..5.8, y -3.3..0.6.  az = direction from the target to the camera (deg, 0 = +x, -90 = -y).
python3 cine.py pilot_studio | pilot_garden   -> writes specs/<id>.json
"""
import json, math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FPS, END_LEN = 30, 75


def _p(t, r, az, h):
    a = math.radians(az)
    return [round(t[0] + r * math.cos(a), 3), round(t[1] + r * math.sin(a), 3), round(h, 3)]


def _l(a, b, u):
    return a + (b - a) * u


def _lv(a, b, u):
    return [round(_l(x, y, u), 3) for x, y in zip(a, b)]


def arc(t0, t1, r0, r1, az0, az1, h0, h1, lens0, lens1=None, fs=None, n=5):
    """general move around a (moving) target: orbit / crane / push-in / pull-out are special cases"""
    lens1 = lens0 if lens1 is None else lens1; keys = []
    for i in range(n):
        u = i / (n - 1); t = _lv(t0, t1, u)
        keys.append([round(u, 3), _p(t, _l(r0, r1, u), _l(az0, az1, u), _l(h0, h1, u)), t, round(_l(lens0, lens1, u), 2), fs])
    return keys


def line(c0, c1, t0, t1, lens0, lens1=None, fs=None):
    """slider / dolly / truck: straight camera line, target line"""
    lens1 = lens0 if lens1 is None else lens1
    return [[0, c0, t0, lens0, fs], [1, c1, t1, lens1, fs]]


def topdown(t, h0, h1, lens, dx=0.0, dy=0.0):
    """drone straight down (the frame's up = +y, turned by 'spin'), slow descent"""
    return [[0, [t[0] + dx, t[1] + dy - 0.001, h0], [t[0], t[1], t[2]], lens, None],
            [1, [t[0] - dx, t[1] - dy - 0.001, h1], [t[0], t[1], t[2]], lens, None]]


C1_FOOT, C1_TOP, KIT = [-1.70, -2.95, 0.02], [-1.70, -2.95, 2.50], [4.40, -1.30, -0.25]

# shot = (clock0, clock1, keys, opts)   opts -> shot[7] (curve, up, spin, roll, float, focus, sun)
SHOTS = {
    # --- studio pilot: "Cała pergola" filmed with 11 different set-ups
    "kit_drone_top":   (0, 62, topdown(KIT, 7.2, 6.0, 35), dict(curve="out", up=(0, 1, 0), spin=14, float=0.02, sun=150)),
    "stopa_macro":     (122, 150, arc(C1_FOOT, [-1.70, -2.95, 0.10], 0.95, 0.80, -128, -112, 0.26, 0.20, 85, 85, 2.4), dict(curve="out", sun=150)),
    "nuts_rack":       (146, 178, line([-2.22, -3.42, 0.52], [-2.14, -3.38, 0.46], [-1.72, -2.97, 0.00], [-1.72, -2.97, 0.00], 60, 60, 3.5),
                        dict(curve="out", sun=140)),
    "posts_tele":      (196, 250, line([-7.2, -14.0, 0.55], [-6.4, -14.3, 0.60], [-1.6, -2.6, 1.20], [-1.4, -2.5, 1.25], 120, 120),
                        dict(curve="lin", sun=150)),
    "post_crane":      (244, 300, arc([-1.70, -2.95, 0.5], C1_TOP, 1.75, 1.95, -152, -140, 0.45, 3.05, 30, 30), dict(curve="io", sun=150)),
    "corner_orbit":    (300, 392, arc(C1_TOP, C1_TOP, 2.3, 2.1, -62, -12, 3.35, 3.15, 28, 30), dict(curve="lin", sun=145)),
    "lift_worm":       (392, 436, line([-2.75, -4.25, -0.05], [-2.65, -4.05, -0.02], [-0.4, -0.9, 2.3], [-0.5, -1.0, 2.4], 16, 16),
                        dict(curve="io", sun=160)),
    "mocow_drone_top": (436, 500, topdown([0.0, 0.0, 2.6], 10.6, 9.4, 30), dict(curve="lin", up=(0, 1, 0), spin=-22, float=0.03, sun=150)),
"mocow_slider":    (500, 576, line([-1.15, -1.55, 2.42], [-1.20, -1.25, 2.44], [-1.66, -0.96, 2.50], [-1.66, -0.66, 2.50], 45, 45, 3.2),
                        dict(curve="lin", sun=120)),
    "rafters_tele":    (636, 748, line([-1.8, -15.5, 3.0], [1.4, -15.5, 3.1], [-0.3, 0.0, 2.35], [0.3, 0.0, 2.4], 80, 80),
                        dict(curve="lin", sun=150)),
    "lamele_crane":    (748, 856, arc([0.0, 0.0, 1.6], [0.0, 0.0, 2.2], 6.6, 5.6, -46, -24, 1.0, 5.8, 24, 24), dict(curve="io", sun=150)),
    "hero_low":        (960, 960, arc([0.0, 0.0, 1.5], [0.0, 0.0, 1.4], 9.2, 8.4, -64, -36, 0.55, 0.75, 26, 26), dict(curve="io", sun=150)),
    # --- garden pilot: "Trojak 3D" on a yard (podworko), close-ups and far shots
    "est_drone":       (250, 330, arc(C1_TOP, C1_TOP, 15.0, 6.2, -70, -58, 9.5, 4.4, 24, 26), dict(curve="out", float=0.04, roll=2.5, sun=150)),
    "join_tele":       (330, 392, line([-9.8, -13.0, 1.6], [-8.6, -13.6, 1.7], [-1.2, -2.4, 2.25], [-1.0, -2.2, 2.3], 90, 90), dict(curve="lin", sun=150)),
    "lift_side":       (392, 418, arc(C1_TOP, C1_TOP, 1.35, 1.25, -168, -150, 2.25, 2.35, 35, 35, 3.2), dict(curve="io", sun=140)),
    "trojak_rack":     (416, 446, line([-2.18, -3.52, 2.30], [-2.24, -3.42, 2.34], [-1.70, -2.95, 2.52], [-1.70, -2.95, 2.54], 70, 70, 2.4),
                        dict(curve="lin", focus=[[-1.62, -3.05, 2.45], [-1.76, -2.86, 2.55], 0.2, 0.8], sun=130)),
    "corner_top":      (446, 470, topdown([-1.70, -2.95, 2.6], 4.6, 3.9, 35), dict(curve="io", up=(1, 1, 0), spin=18, sun=150)),
    "ex_corner_crane": (600, 600, arc([-1.70, -2.95, 2.62], [-1.70, -2.95, 2.70], 2.0, 1.75, -112, -52, 2.35, 3.15, 32, 32, 5.6), dict(curve="io", sun=150)),
}

CUTS = {
    "pilot_studio": dict(id="pv003", title="Cała pergola", genre="montaz", variant="calosc", look="blekit", pad="granit", wood="modrzew",
                         roof="lamele", env=dict(kind="willa", seed=3301), cut=[("kit_drone_top", 1.5), ("stopa_macro", 1.2), ("nuts_rack", 1.3), ("posts_tele", 1.8), ("post_crane", 1.6),
                                            ("corner_orbit", 2.2), ("lift_worm", 1.3), ("mocow_drone_top", 1.6), ("mocow_slider", 1.5),
                                            ("rafters_tele", 1.8), ("lamele_crane", 2.2), ("hero_low", 2.4)]),
    "pilot_garden": dict(id="pv004", title="Trojak 3D z bliska · podwórko", genre="makro", variant="trojak", look="cumulus", pad="granit",
                         wood="sosna", roof="none", env=dict(kind="podworko", seed=2202),
                         cut=[("est_drone", 2.6), ("join_tele", 2.0), ("lift_side", 1.5), ("trojak_rack", 1.9), ("corner_top", 1.3), ("ex_corner_crane", 5.0)],
                         explode=dict(move={"TROJAK": [0, 0, 0.42], "BEAM": [0, 0, 0.42], "MOCOW": [0, 0, 0.42]},
                                      parts=["TROJAK_C1", "TROJAK_C2", "TROJAK_C3", "TROJAK_C4"], amp=1.5)),
}


def make(name):
    C = CUTS[name]; shots, f = [], 0
    for sname, sec in C["cut"]:
        c0, c1, keys, opts = SHOTS[sname]
        nf = int(round(sec * FPS)); shots.append([sname, f, f + nf, c0, c1, keys, 0, opts]); f += nf
    spec = dict(id=C["id"], n=0, v=2, genre=C["genre"], variant=C["variant"], title=C["title"], look=C["look"], pad=C["pad"], wood=C["wood"],
                roof=C["roof"], props=C.get("props"), hide=C.get("hide", []), shots=shots, end0=f, nf=f + END_LEN, fps=FPS)
    if C.get("env"): spec["env"] = C["env"]
    if C.get("exp_adj"): spec["exp_adj"] = C["exp_adj"]
    if C.get("explode"):
        last = shots[-1]; ex = dict(C["explode"]); ex["f0"] = last[1] + 6; ex["f1"] = last[2] - 4; spec["explode"] = ex
    return spec


if __name__ == "__main__":
    for name in sys.argv[1:]:
        s = make(name); p = HERE / "specs" / f"{s['id']}.json"; p.write_text(json.dumps(s, indent=1, ensure_ascii=False)); print(p, s["nf"] / FPS, "s")
