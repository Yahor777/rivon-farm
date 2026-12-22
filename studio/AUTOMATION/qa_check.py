#!/usr/bin/env python3
"""Technical QA of a finished video (PRODUCTION_MANUAL §6): ffprobe, black/freeze detect, loudness (EBU R128),
contact sheet + frames at given points, camera-motion profile (optical flow on textured pixels only).

usage: qa_check.py video.mp4 --out DIR [--frames 1,120,240] [--fps 30]
Writes DIR/qa_tech.json, DIR/sheet.jpg (every 0.5 s), DIR/f_<n>.jpg and prints a short summary.
"""
import argparse, json, re, subprocess
from pathlib import Path


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main():
    a = argparse.ArgumentParser(); a.add_argument("video"); a.add_argument("--out", required=True)
    a.add_argument("--frames", default=""); a.add_argument("--fps", type=float, default=30.0)
    o = a.parse_args(); out = Path(o.out); out.mkdir(parents=True, exist_ok=True)
    r = {}
    p = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", o.video]).stdout)
    v = [s for s in p["streams"] if s["codec_type"] == "video"][0]; au = [s for s in p["streams"] if s["codec_type"] == "audio"]
    r["video"] = dict(codec=v["codec_name"], profile=v.get("profile"), w=v["width"], h=v["height"], fps=v["r_frame_rate"], pix=v.get("pix_fmt"),
                      frames=int(v.get("nb_frames", 0)), dur=float(p["format"]["duration"]), color=v.get("color_space"))
    r["audio"] = dict(codec=au[0]["codec_name"], sr=au[0]["sample_rate"], ch=au[0]["channels"], br=au[0].get("bit_rate")) if au else None
    e = run(["ffmpeg", "-hide_banner", "-nostats", "-i", o.video, "-vf", "blackdetect=d=0.1:pix_th=0.06,freezedetect=n=0.001:d=0.5", "-an", "-f", "null", "-"]).stderr
    r["black"] = re.findall(r"black_start:(\S+) black_end:(\S+)", e)
    r["freeze"] = re.findall(r"freeze_start: (\S+)", e)
    if au:
        e = run(["ffmpeg", "-hide_banner", "-nostats", "-i", o.video, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
        s = e[e.rfind("Summary:"):]
        g = lambda k: float(re.search(k + r":\s+(-?[\d.]+)", s).group(1))
        r["loud"] = dict(I=g("I"), LRA=g("LRA"), TP=g("Peak"))
    run(["ffmpeg", "-v", "error", "-y", "-i", o.video, "-vf", f"fps=2,scale=216:384,tile=8x{max(1, int(r['video']['dur'] * 2 / 8) + 1)}", "-frames:v", "1", str(out / "sheet.jpg")])
    for f in [int(x) for x in o.frames.split(",") if x.strip()]:
        run(["ffmpeg", "-v", "error", "-y", "-i", o.video, "-vf", f"select=eq(n\\,{f - 1})", "-vsync", "0", "-frames:v", "1", str(out / f"f_{f:04d}.jpg")])
    try:
        import cv2, numpy as np
        cap = cv2.VideoCapture(o.video); prev = None; sp = []
        while True:
            ok, fr = cap.read()
            if not ok: break
            gimg = cv2.cvtColor(cv2.resize(fr, (270, 480)), cv2.COLOR_BGR2GRAY)
            if prev is not None:
                fl = cv2.calcOpticalFlowFarneback(prev, gimg, None, 0.5, 3, 15, 3, 5, 1.2, 0)
                m = np.hypot(cv2.Sobel(prev, cv2.CV_32F, 1, 0), cv2.Sobel(prev, cv2.CV_32F, 0, 1)) > 40
                sp.append(float(np.median(np.linalg.norm(fl, axis=2)[m])) if m.sum() > 500 else None)
            prev = gimg
        r["flow_px_per_frame_270w"] = [None if x is None else round(x, 2) for x in sp]
    except ImportError:
        r["flow_px_per_frame_270w"] = "opencv missing"
    (out / "qa_tech.json").write_text(json.dumps(r, indent=1))
    print(json.dumps({k: r[k] for k in ("video", "audio", "black", "freeze", "loud") if k in r}, indent=1))


if __name__ == "__main__":
    main()
