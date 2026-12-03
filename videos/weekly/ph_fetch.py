"""Download the Poly Haven (CC0) assets used by garden.py into ./ph  (models: 1k glTF, textures: 2k jpg).
python3 ph_fetch.py [OUT_DIR]      -- list in ph_assets.txt ("model <name>" / "texture <name>")"""
import json, os, sys, urllib.request, concurrent.futures as cf
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "ph"
UA = {"User-Agent": "rivon-weekly/1.0 (render farm; CC0 assets)"}


def get_json(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))


def fetch(u, p):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists() and p.stat().st_size > 0: return
    for t in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=300) as r, open(p, "wb") as f:
                f.write(r.read()); return
        except Exception as e:
            err = e
    raise RuntimeError(f"{u}: {err}")


jobs = []
for line in (HERE / "ph_assets.txt").read_text().splitlines():
    line = line.split("#")[0].strip()
    if not line: continue
    kind, name = line.split()
    f = get_json(f"https://api.polyhaven.com/files/{name}")
    if kind == "model":
        g = f["gltf"]["1k"]["gltf"]
        jobs.append((g["url"], OUT / name / os.path.basename(g["url"])))
        jobs += [(v["url"], OUT / name / k) for k, v in g.get("include", {}).items()]
    else:
        for key, suf in (("Diffuse", "diff"), ("Rough", "rough"), ("nor_gl", "nor")):
            jobs.append((f[key]["2k"]["jpg"]["url"], OUT / "tex" / f"{name}_{suf}.jpg"))
with cf.ThreadPoolExecutor(8) as ex:
    list(ex.map(lambda j: fetch(*j), jobs))
print("ph assets:", len(jobs), "files ->", OUT)
