"""RIVON weekly series - episode generator (pure Python, no Blender).
python3 episodes.py N            -> writes specs/epNNN.json for episode N (1-based) and prints it
python3 episodes.py --list 30    -> prints the plan of the first 30 episodes

Three genres rotate (owner choice: a mix):  1 montaz (MBD-style assembly in the studio), 2 zastosowanie (finished pergola in use),
3 makro (one RIVON joint up close + exploded view).  Each genre has several cuts; look / paving / timber tone / sun side rotate
on a different cycle, so neighbouring weeks never look alike.  All camera moves come from the validated shot library below."""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FPS, END_LEN = 30, 75                     # 2.5 s end card (composed in post from the last frame)
LOOKS = ["blekit", "zlota", "cumulus", "poranek"]
PADS = ["kostka", "deska", "granit", "beton"]
WOODS = ["modrzew", "sosna", "termo"]

# ---------------------------------------------------------------- shot library: name -> (clock0, clock1, camera keys, orbit deg)
# keys: [[u, cam loc, target, lens mm, f-stop or None], [u, ...]]  (validated on control frames - nothing clips into geometry)
L = {
    "kit":          (0, 66, [[0, [6.9, -5.9, 4.9], [3.7, -0.9, -0.25], 30, None], [1, [5.7, -4.7, 3.0], [3.7, -1.2, -0.25], 30, None]], 6),
    "bases_low":    (66, 118, [[0, [3.70, -3.90, -0.15], [3.10, -2.85, -0.17], 30, 2.8], [1, [3.45, -4.20, -0.13], [3.10, -2.55, -0.17], 30, 2.8]], 0),
    "footing":      (118, 212, [[0, [-2.82, -3.46, 0.54], [-1.72, -2.95, 0.15], 70, 2.8], [1, [-2.70, -3.84, 0.56], [-1.72, -2.95, 0.30], 58, 2.8]], 4),
    "macro":        (212, 244, [[0, [-2.02, -3.32, 0.10], [-1.70, -2.95, 0.10], 40, 2.8], [1, [-2.12, -3.22, 0.15], [-1.70, -2.95, 0.12], 40, 2.8]], 10),
    "up_post":      (244, 288, [[0, [-1.46, -2.68, 1.85], [-1.70, -2.95, 3.10], 18, None], [1, [-1.48, -2.71, 1.98], [-1.70, -2.95, 3.10], 18, None]], 14),
    "corner":       (288, 386, [[0, [-1.25, -3.82, 3.00], [-1.70, -2.95, 2.50], 24, None], [1, [-0.98, -4.02, 3.04], [-1.65, -2.95, 2.50], 24, None]], 4),
    "lower":        (394, 432, [[0, [-1.10, -3.62, 2.30], [-1.70, -2.95, 2.75], 30, 3.5], [1, [-1.18, -3.54, 2.44], [-1.70, -2.95, 2.62], 30, 3.5]], 6),
    "mocow_top":    (432, 560, [[0, [-0.35, -2.75, 4.75], [-1.62, -0.6, 2.55], 30, None], [1, [0.05, -2.35, 4.85], [-1.62, 0.3, 2.55], 30, None]], 0),
    "rafter_first": (618, 680, [[0, [-0.45, -4.45, 3.55], [-0.70, -2.30, 2.60], 24, None], [1, [-0.20, -4.20, 3.45], [-0.70, -2.10, 2.60], 24, None]], 4),
    "rafters":      (680, 746, [[0, [-2.10, -3.55, 2.98], [-0.6, -0.5, 2.45], 24, None], [1, [-1.95, -3.28, 2.95], [-0.6, -0.2, 2.45], 24, None]], 0),
    # new for the series
    "posts_wide":   (236, 300, [[0, [4.6, -6.6, 1.0], [0.0, -0.6, 0.9], 24, None], [1, [4.2, -6.2, 1.1], [0.0, -0.6, 1.0], 24, None]], 10),
    "beams_fly":    (226, 292, [[0, [5.2, -7.8, 2.2], [-0.4, -1.2, 2.2], 24, None], [1, [4.6, -7.2, 2.5], [-0.4, -1.2, 2.3], 24, None]], 6),
    "trojak_macro": (404, 446, [[0, [-2.25, -3.55, 2.25], [-1.70, -2.95, 2.52], 45, 2.8], [1, [-2.32, -3.45, 2.32], [-1.70, -2.95, 2.54], 45, 2.8]], 8),
    "mocow_macro":  (498, 578, [[0, [-1.15, -1.55, 2.42], [-1.66, -0.96, 2.50], 40, 3.2], [1, [-1.20, -1.30, 2.44], [-1.66, -0.72, 2.50], 40, 3.2]], 0),
    "lamele_drop":  (748, 850, [[0, [-3.6, -6.4, 5.4], [0.0, -0.6, 2.5], 26, None], [1, [-3.0, -6.0, 5.0], [0.0, -0.4, 2.5], 26, None]], 8),
    "worm_up":      (850, 960, [[0, [0.25, -1.2, 0.35], [0.0, 0.6, 2.8], 16, None], [1, [0.15, -0.6, 0.35], [0.0, 1.2, 2.8], 16, None]], 20),
    "hero_wide":    (960, 960, [[0, [6.2, -7.6, 3.4], [0.0, 0.0, 1.4], 28, None], [1, [6.2, -7.6, 3.4], [0.0, 0.0, 1.4], 28, None]], 24),
    "timelapse":    (40, 960, [[0, [7.4, -9.6, 4.6], [0.0, 0.2, 1.2], 26, None], [1, [6.6, -8.8, 3.8], [0.0, 0.2, 1.3], 26, None]], 34),
    "stopa_land":   (129, 151, [[0, [-2.05, -3.45, 0.16], [-1.70, -2.95, 0.06], 55, 2.4], [1, [-2.00, -3.40, 0.14], [-1.70, -2.95, 0.06], 55, 2.4]], 6),
    "nuts":         (144, 178, [[0, [-2.05, -3.30, 0.10], [-1.70, -2.95, 0.01], 50, 2.8], [1, [-2.00, -3.36, 0.09], [-1.70, -2.95, 0.01], 50, 2.8]], 10),
    "post_drop":    (188, 214, [[0, [-2.6, -3.9, 0.30], [-1.70, -2.95, 0.45], 32, 4.0], [1, [-2.5, -3.8, 0.32], [-1.70, -2.95, 0.40], 32, 4.0]], 4),
    "crane_c1":     (960, 960, [[0, [-2.35, -3.65, 0.25], [-1.70, -2.95, 0.15], 35, 4.0], [1, [-2.45, -3.75, 2.75], [-1.70, -2.95, 2.55], 35, 4.0]], 0),
    "ex_stopa":     (246, 246, [[0, [-2.25, -3.58, 0.46], [-1.70, -2.95, 0.28], 40, 5.6], [1, [-2.25, -3.58, 0.46], [-1.70, -2.95, 0.28], 40, 5.6]], 44),
    "ex_corner":    (600, 600, [[0, [-2.55, -4.05, 3.25], [-1.70, -2.95, 2.45], 30, 5.6], [1, [-2.55, -4.05, 3.25], [-1.70, -2.95, 2.45], 30, 5.6]], 36),
    "ex_mocow":     (750, 750, [[0, [-0.95, -1.95, 3.05], [-1.66, -0.96, 2.55], 32, 5.6], [1, [-0.95, -1.95, 3.05], [-1.66, -0.96, 2.55], 32, 5.6]], 30),
    "ex_column":    (960, 960, [[0, [-4.3, -5.9, 1.9], [-1.70, -2.95, 1.65], 24, None], [1, [-4.3, -5.9, 1.9], [-1.70, -2.95, 1.65], 24, None]], 40),
}
# finished pergola, wide moves for 'zastosowanie' (props / car come in around it)
L.update({
    "use_front":    (960, 960, [[0, [0.6, -9.4, 1.5], [0.0, 0.0, 1.3], 24, None], [1, [0.3, -8.2, 1.4], [0.0, 0.0, 1.3], 24, None]], 10),
    "use_side":     (960, 960, [[0, [7.4, 2.6, 1.2], [0.0, 0.4, 1.2], 26, None], [1, [6.6, 1.2, 1.3], [0.0, 0.0, 1.2], 26, None]], 12),
    "use_inside":   (960, 960, [[0, [1.10, -2.2, 1.55], [-0.6, 1.6, 1.4], 18, None], [1, [1.05, -1.2, 1.55], [-0.6, 2.4, 1.5], 18, None]], 8),
    "use_hero":     (960, 960, [[0, [6.0, -8.2, 4.4], [0.0, 0.0, 1.1], 26, None], [1, [6.0, -8.2, 4.4], [0.0, 0.0, 1.1], 26, None]], 30),
})

# ---------------------------------------------------------------- cuts: list of (shot, seconds)  [+ explode finale on the last shot]
CUTS = {
    ("montaz", "fundament"): dict(title="Fundament i słupy", cut=[("kit", 2.2), ("bases_low", 1.8), ("footing", 3.8), ("macro", 2.2), ("post_drop", 1.6), ("up_post", 1.5), ("posts_wide", 2.6)]),
    ("montaz", "rama"):      dict(title="Rama górna bez spawania", cut=[("beams_fly", 2.8), ("corner", 3.4), ("lower", 2.0), ("trojak_macro", 2.4), ("hero_wide", 3.2)], roof="none"),
    ("montaz", "dach"):      dict(title="Krokwie i lamele", cut=[("mocow_top", 3.4), ("mocow_macro", 2.4), ("rafter_first", 2.2), ("rafters", 2.0), ("lamele_drop", 3.0), ("worm_up", 2.8)]),
    ("montaz", "calosc"):    dict(title="Cała pergola", cut=[("kit", 1.6), ("footing", 2.0), ("up_post", 1.1), ("corner", 2.0), ("lower", 1.2), ("mocow_top", 2.0), ("rafters", 2.0), ("lamele_drop", 2.0), ("hero_wide", 3.2)]),
    ("makro", "stopa"):      dict(title="Stopa z bliska", hide=["BEAM", "TROJAK", "MOCOW", "RAFTER"], cut=[("stopa_land", 2.6), ("nuts", 2.6), ("post_drop", 2.2), ("macro", 2.8), ("ex_stopa", 4.6)],
                                  explode=dict(move={"POST_C1": [0, 0, 0.62]}, parts=["STOPA_C1"], amp=1.6)),
    ("makro", "trojak"):     dict(title="Trojak 3D z bliska", cut=[("corner", 3.0), ("lower", 2.0), ("trojak_macro", 3.0), ("ex_corner", 5.0)], roof="none",
                                  explode=dict(move={"TROJAK": [0, 0, 0.42], "BEAM": [0, 0, 0.42], "MOCOW": [0, 0, 0.42]}, parts=["TROJAK_C1", "TROJAK_C2", "TROJAK_C3", "TROJAK_C4"], amp=1.5)),
    ("makro", "mocowanie"):  dict(title="Mocowanie belek z bliska", cut=[("mocow_macro", 3.0), ("rafter_first", 2.4), ("rafters", 2.0), ("ex_mocow", 5.0)], roof="none",
                                  explode=dict(move={"RAFTER_3": [0, 0, 0.40]}, parts=["MOCOW_L_3", "MOCOW_R_3"], amp=1.4)),
    ("makro", "wezel"):      dict(title="Cały węzeł RIVON", cut=[("crane_c1", 4.0), ("ex_column", 5.4)], roof="none", hide=["MOCOW", "RAFTER"],
                                  explode=dict(move={"TROJAK": [0, 0, 0.70], "BEAM": [0, 0, 0.70], "POST_C1": [0, 0, 0.30]}, parts=["STOPA_C1", "TROJAK_C1", "TROJAK_C2", "TROJAK_C3", "TROJAK_C4"], amp=1.4)),
    ("zastosowanie", "carport"):  dict(title="Wiata na auto", props="carport", cut=[("timelapse", 4.5), ("use_front", 3.0), ("use_side", 3.0), ("use_hero", 3.6)]),
    ("zastosowanie", "jadalnia"): dict(title="Jadalnia w ogrodzie", props="jadalnia", cut=[("timelapse", 4.5), ("use_inside", 3.0), ("use_side", 3.0), ("use_hero", 3.6)]),
    ("zastosowanie", "relaks"):   dict(title="Strefa relaksu", props="relaks", cut=[("timelapse", 4.5), ("use_front", 3.0), ("use_inside", 3.0), ("use_hero", 3.6)]),
    ("zastosowanie", "grill"):    dict(title="Kącik grillowy", props="grill", cut=[("timelapse", 4.5), ("use_side", 3.0), ("use_inside", 3.0), ("use_hero", 3.6)]),
}
ORDER = {"montaz": ["fundament", "rama", "dach", "calosc"], "zastosowanie": ["carport", "jadalnia", "relaks", "grill"], "makro": ["stopa", "trojak", "mocowanie", "wezel"]}
GENRES = ["montaz", "zastosowanie", "makro"]


KINDS = ["ogrod", "podworko", "dzialka"]
STUDIO_ORDER = [("montaz", "fundament"), ("zastosowanie", "carport"), ("makro", "stopa"), ("montaz", "rama"), ("zastosowanie", "jadalnia"),
                ("makro", "trojak"), ("montaz", "dach"), ("zastosowanie", "relaks"), ("makro", "mocowanie"), ("montaz", "calosc"),
                ("zastosowanie", "grill"), ("makro", "wezel")]
GARDEN_CUTS = [("montaz", "calosc"), ("zastosowanie", "relaks"), ("makro", "stopa"), ("montaz", "fundament"), ("zastosowanie", "jadalnia"),
               ("makro", "trojak"), ("montaz", "rama"), ("zastosowanie", "grill"), ("makro", "mocowanie"), ("montaz", "dach"), ("makro", "wezel")]
FIRST_DAILY = 4                    # from ep004 on (owner, 03.12.2026): 3 videos EVERY DAY - 1 studio (MBD style) + 2 outdoors


def plan(n):
    """-> (genre, variant, env or None, rotation index for looks)"""
    if n < FIRST_DAILY:                                  # the first weekly-cycle episodes (already delivered)
        i = n - 1; genre = GENRES[i % 3]; return genre, ORDER[genre][(i // 3) % 4], None, i
    k = n - FIRST_DAILY; day, slot = divmod(k, 3)
    if slot == 0:
        g, v = STUDIO_ORDER[(day + 3) % 12]              # continue after ep001-003
        return g, v, None, day * 3
    j = day * 2 + slot - 1                               # outdoor counter
    g, v = GARDEN_CUTS[(j * 5) % len(GARDEN_CUTS)]       # stride 5 over 11 cuts: every cut, well mixed
    return g, v, dict(kind=KINDS[j % 3], seed=1000 + n), j + day


def make(n):
    """episode n (1-based) -> spec dict"""
    genre, variant, env, r = plan(n)
    C = CUTS[(genre, variant)]
    g = GENRES.index(genre); lap = r // 12
    look = LOOKS[(r + g + lap) % 4]
    pad = PADS[(r + 3 * g + lap) % 4]
    if variant == "carport" and pad == "deska": pad = "kostka"
    wood = WOODS[(r + g) % 3]
    sun_flip = -1 if lap % 2 else 1
    shots, f = [], 0
    for name, sec in C["cut"]:
        c0, c1, keys, orb = L[name]
        nf = int(round(sec * FPS)); shots.append([name, f, f + nf, c0, c1, keys, orb * sun_flip]); f += nf
    title = C["title"] + ({"ogrod": " · ogród", "podworko": " · podwórko", "dzialka": " · działka"}[env["kind"]] if env else "")
    spec = dict(id=f"ep{n:03d}", n=n, genre=genre, variant=variant, title=title, look=look, pad=pad, wood=wood,
                roof=C.get("roof", "lamele"), props=C.get("props"), hide=C.get("hide", []), shots=shots, end0=f, nf=f + END_LEN, fps=FPS)
    if env: spec["env"] = env
    if C.get("props"):
        spec["props_t0"] = 108
        if C["props"] == "carport":                 # the truck appears on the cut to the front view and drives in
            spec["car_t"] = [shots[1][1], shots[1][1] + 80]
    if sun_flip < 0:
        spec["sun_az"] = -{"blekit": 40, "zlota": 55, "cumulus": -35, "poranek": -60}[look]
    if "explode" in C:
        last = shots[-1]; ex = dict(C["explode"]); ex["f0"] = last[1] + 6; ex["f1"] = last[2] - 4; spec["explode"] = ex
    return spec


if __name__ == "__main__":
    if sys.argv[1] == "--list":
        for n in range(1, int(sys.argv[2]) + 1):
            s = make(n); print(f'{s["id"]}  {s["genre"]:12s} {s["variant"]:10s} {(s.get("env") or {}).get("kind", "studio"):9s} {s["look"]:8s} {s["pad"]:7s} {s["wood"]:8s} {s["nf"] / FPS:5.1f}s  {s["title"]}')
    else:
        n = int(sys.argv[1]); s = make(n)
        p = HERE / "specs" / f"{s['id']}.json"; p.parent.mkdir(exist_ok=True); p.write_text(json.dumps(s, indent=1, ensure_ascii=False))
        print(p)
