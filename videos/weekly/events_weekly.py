"""Sound-event list (film frames) for one episode: every part landing / screw seating / slat / prop / exploded-view move / cut.
blender -b -P events_weekly.py -- --spec specs/ep001.json --out events.json   (builds the scene at 32x32, renders nothing)"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
a = sys.argv[sys.argv.index("--") + 1:]
spec = json.loads(Path(a[a.index("--spec") + 1]).read_text()); out = a[a.index("--out") + 1]
import engine as E

S = E.build(spec, 32, 32, 1)


def kind_of(k):
    for p, kd in (("STOPA", "STOPA"), ("POST", "POST"), ("TROJAK", "TROJAK"), ("BEAM", "BEAM"), ("MOCOW", "MOCOW"), ("RAFTER", "RAFTER"),
                  ("SCREW", "SCREW"), ("NUT", "NUT"), ("WASH", "WASH")):
        if k.startswith(p): return kd
    return None


times = []                                  # (clock time, kind, id)
for k, it in S["items"].items():
    kd = kind_of(k)
    if kd is None: continue
    if it.kit is not None and it.kit_land >= 0:
        times.append((it.kit_land, "KIT_" + ("WOOD" if kd in ("POST", "BEAM", "RAFTER") else "METAL"), k))
    if it.seat >= 0:
        times.append((it.seat, kd, k))
for g, (a0, b0) in E.GROUP_T.items():
    times.append((b0, "JOIN" if g == "join" else "LOWER", g))
if S["roof"] == "lamele":
    for o in S["lamele"]:
        times.append((o["t0"] + E.LAM_DUR * 0.8, "SLAT", o.name))

ev = []
for i, sh in enumerate(S["shots"]):
    name, f0, f1, c0, c1 = sh[:5]
    if i > 0: ev.append(dict(f=f0, kind="CUT", id=name))
    if f1 <= f0: continue
    for t, kd, k in times:
        lo, hi = min(c0, c1), max(c0, c1)
        if c1 == c0 or not (lo <= t <= hi): continue
        f = f0 + (t - c0) / (c1 - c0) * (f1 - f0)
        if f0 <= f < f1: ev.append(dict(f=round(f, 2), kind=kd, id=k, rate=(c1 - c0) / max(1, f1 - f0)))
if S.get("explode"):
    x = S["explode"]; d = x["f1"] - x["f0"]
    ev += [dict(f=x["f0"], kind="EX_OUT", id="explode"), dict(f=x["f0"] + 0.96 * d, kind="EX_IN", id="explode")]
if S.get("props"):
    for p in S["props"]["props"]:
        ev.append(dict(f=p.t0 + 16, kind="PROP", id=p.root.name))
    if S["props"]["car"]:
        ev.append(dict(f=S["car_t"][0], kind="CAR_IN", id="car", f1=S["car_t"][1]))
ev.sort(key=lambda e: e["f"])
Path(out).write_text(json.dumps(dict(id=spec["id"], end0=spec["end0"], nf=spec["nf"], genre=spec["genre"], events=ev), indent=0))
print("EVENTS", len(ev), "->", out)
