"""Frame renderer for the RIVON weekly series.
blender -b -P render_weekly.py -- --spec specs/ep001.json (--frames 0,10,20 | --start 0 --end 59) --w 1080 --h 1920 --spp 64 --out DIR [--jpg]
Writes f####.png, skips frames that already exist (resumable).  All genres use engine.py."""
import sys, time, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d=None):
    return a[a.index(k) + 1] if k in a else d
spec = json.loads(Path(arg("--spec")).read_text())
W, H, SPP = int(arg("--w", 540)), int(arg("--h", 960)), int(arg("--spp", 32))
out = Path(arg("--out", "out")); out.mkdir(parents=True, exist_ok=True)
frames = [int(x) for x in arg("--frames").split(",")] if "--frames" in a else list(range(int(arg("--start", 0)), int(arg("--end", 0)) + 1))
frames = [f for f in frames if f < spec["end0"]]                     # the end card is composed in post from the last frame
import engine as E
S = E.build(spec, W, H, SPP)
JPG = "--jpg" in a
if JPG:
    st = bpy.context.scene.render.image_settings; st.file_format = "JPEG"; st.quality = 95
for f in frames:
    p = out / f"f{f:04d}.{'jpg' if JPG else 'png'}"
    if p.exists(): print("FRAME", f, "exists"); continue
    t = time.time()
    n = E.apply_frame(S, f)
    bpy.context.scene.render.filepath = str(p); bpy.ops.render.render(write_still=True)
    print("FRAME", f, n, "ok", round(time.time() - t, 1), "s", flush=True)
