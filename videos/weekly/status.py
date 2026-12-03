"""Status of the RIVON weekly series for the scheduled run (pure Python + git + public GitHub API).
python3 status.py            -> JSON: per started episode: done (out/ branch exists), frame branches, last workflow run
python3 status.py            -> also: today (Warsaw), started_today, in_flight
python3 status.py --start N  -> writes specs/epNNN.json + updates state.json (commit + push of main and weekly/epNNN is done by the caller)
"""
import json, subprocess, sys, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = "Yahor777/rivon-farm"
STATE = HERE / "state.json"


def heads():
    out = subprocess.run(["git", "ls-remote", "--heads", f"https://github.com/{REPO}"], capture_output=True, text=True).stdout
    return [l.split("refs/heads/")[1] for l in out.splitlines() if "refs/heads/" in l]


def last_run(branch):
    try:
        u = f"https://api.github.com/repos/{REPO}/actions/runs?branch={branch}&per_page=1"
        r = json.load(urllib.request.urlopen(u, timeout=20))["workflow_runs"]
        if not r: return None
        r = r[0]; jobs = json.load(urllib.request.urlopen(r["jobs_url"] + "?per_page=50", timeout=20))["jobs"]
        return dict(status=r["status"], conclusion=r["conclusion"], started=r["run_started_at"], url=r["html_url"],
                    jobs={j["name"]: (j["status"], j["conclusion"]) for j in jobs if j["name"].startswith(("render", "finalize"))
                          and (j["conclusion"] not in ("success", None) or j["name"].startswith("finalize"))})
    except Exception as e:
        return dict(error=str(e))


if __name__ == "__main__":
    st = json.loads(STATE.read_text())
    if len(sys.argv) > 2 and sys.argv[1] == "--start":
        import episodes
        n = int(sys.argv[2]); s = episodes.make(n)
        (HERE / "specs").mkdir(exist_ok=True); (HERE / "specs" / f"{s['id']}.json").write_text(json.dumps(s, indent=1, ensure_ascii=False))
        import datetime, zoneinfo
        today = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Warsaw")).date().isoformat()
        st["started"][s["id"]] = dict(n=n, genre=s["genre"], variant=s["variant"], title=s["title"], env=(s.get("env") or {}).get("kind", "studio"), date=today)
        st["next"] = max(st["next"], n + 1); STATE.write_text(json.dumps(st, indent=1, ensure_ascii=False))
        print(json.dumps(dict(id=s["id"], run=dict(name=s["id"], spec=f"videos/weekly/specs/{s['id']}.json", parts=20, w=1080, h=1920, spp=64, chunk=4)), ensure_ascii=False))
        sys.exit(0)
    H = heads(); rep = {}
    for ep, info in st["started"].items():
        if ep in st["delivered"]: continue
        rep[ep] = dict(info, done=f"out/{ep}" in H, frame_branches=sum(1 for h in H if h.startswith(f"frames/{ep}-")),
                       run=None if f"out/{ep}" in H else last_run(f"weekly/{ep}"))
    import datetime, zoneinfo
    today = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Warsaw")).date().isoformat()
    started_today = sum(1 for v in st["started"].values() if v.get("date") == today)
    in_flight = sum(1 for v in rep.values() if not v["done"])
    print(json.dumps(dict(next=st["next"], today=today, started_today=started_today, in_flight=in_flight, pending=rep,
                          delivered=len(st["delivered"])), indent=1, ensure_ascii=False))
