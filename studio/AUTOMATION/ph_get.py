"""Fetch Poly Haven (CC0) assets listed in an assets.txt into a local cache (run before Blender on the farm).

python3 ph_get.py <assets.txt> <cache_dir>

assets.txt: one asset per line, "<type> <polyhaven_id> <resolution>", '#' starts a comment.
  texture <id> 2k  -> <cache>/tex/<id>_<res>_diff.jpg, _rough.jpg, _nor.jpg (OpenGL normal)
  hdri    <id> 1k  -> <cache>/hdri/<id>_<res>.hdr
  model   <id> 1k  -> <cache>/models/<id>_<res>/<id>_<res>.gltf (+ .bin and textures/ as referenced)
Files already present (non-empty) are skipped, so the cache can be reused between jobs."""
import json, os, sys, time, urllib.request, concurrent.futures as cf
from pathlib import Path

UA = {"User-Agent": "rivon-studio/1.0 (render farm; CC0 assets)"}


def get_json(u):
    for t in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
        except Exception as e:
            err = e; time.sleep(2 * (t + 1))
    raise RuntimeError(f"{u}: {err}")


def fetch(u, p):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists() and p.stat().st_size > 0:
        return
    tmp = p.with_suffix(p.suffix + ".part")
    for t in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=300) as r, open(tmp, "wb") as f:
                f.write(r.read())
            tmp.replace(p); return
        except Exception as e:
            err = e; time.sleep(2 * (t + 1))
    raise RuntimeError(f"{u}: {err}")


def jobs_for(kind, pid, res, out):
    f = get_json(f"https://api.polyhaven.com/files/{pid}")
    if kind == "texture":
        j = []
        for key, suf in (("Diffuse", "diff"), ("Rough", "rough"), ("nor_gl", "nor")):
            if key in f:
                j.append((f[key][res]["jpg"]["url"], out / "tex" / f"{pid}_{res}_{suf}.jpg"))
        return j
    if kind == "hdri":
        return [(f["hdri"][res]["hdr"]["url"], out / "hdri" / f"{pid}_{res}.hdr")]
    if kind == "model":
        g = f["gltf"][res]["gltf"]; d = out / "models" / f"{pid}_{res}"
        return [(g["url"], d / f"{pid}_{res}.gltf")] + [(v["url"], d / k) for k, v in g.get("include", {}).items()]
    raise ValueError(f"unknown asset type {kind!r}")


def main():
    lst, out = Path(sys.argv[1]), Path(sys.argv[2] if len(sys.argv) > 2 else os.environ.get("PH_CACHE", "/home/claude/ph_cache"))
    items = []
    for line in lst.read_text().splitlines():
        line = line.split("#")[0].strip()
        if line:
            kind, pid, res = line.split()[:3]; items.append((kind, pid, res))
    with cf.ThreadPoolExecutor(6) as ex:
        jobs = [j for js in ex.map(lambda it: jobs_for(it[0], it[1], it[2], out), items) for j in js]
        list(ex.map(lambda j: fetch(*j), jobs))
    print(f"ph_get: {len(items)} assets, {len(jobs)} files -> {out}")


if __name__ == "__main__":
    main()
