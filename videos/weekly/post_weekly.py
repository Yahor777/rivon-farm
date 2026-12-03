"""Frames -> finished MP4 for one episode: photographic finish (vignette, +saturation, fine grain), no on-screen text
during the film (owner rule), RIVON end card over the blurred last frame, sound track, cover image.
python3 post_weekly.py SPEC FRAMES_DIR OUT.mp4 [--audio wav] [--cover cover.jpg]"""
import os, sys, json, subprocess, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
POST = os.path.join(HERE, "..", "rivon_film", "post"); FD = os.path.join(POST, "fonts")
_m = Image.open(os.path.join(POST, "rivon_logo.png")).convert("L")
LOGO = _m.crop(_m.point(lambda v: 255 if v > 40 else 0).getbbox())
_ip = os.path.join(POST, "logo_icon.png")
ICON = Image.open(_ip).convert("L") if os.path.exists(_ip) else None

HEAD = {   # end-card headline per cut (Polish, factual - no claims we cannot back up)
    "fundament": "Mocna podstawa pergoli", "rama": "Narożniki bez spawania", "dach": "Krokwie na swoim miejscu",
    "calosc": "Zbuduj własną pergolę", "carport": "Wiata na auto na łącznikach RIVON", "jadalnia": "Jadalnia pod własnym dachem",
    "relaks": "Twoje miejsce do odpoczynku", "grill": "Kącik grillowy na lata", "stopa": "Stal ocynkowana, malowana proszkowo",
    "trojak": "Trzy belki w jednym węźle", "mocowanie": "Krokiew wchodzi w uchwyt", "wezel": "Cały węzeł RIVON",
}


def font(name, px): return ImageFont.truetype(os.path.join(FD, name), int(px))


def film(img, f):
    a = np.asarray(img.convert("RGB")).astype(np.float32) / 255.0
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    lum = (a @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    a = np.clip(lum + (a - lum) * 1.15, 0, 1)
    a *= (1 - 0.15 * np.clip(r - 0.35, 0, None) ** 1.6)[..., None]
    a = np.clip(a + np.random.default_rng(f).normal(0, 0.006, (h, w, 1)).astype(np.float32), 0, 1)
    return Image.fromarray((a * 255 + 0.5).astype(np.uint8)).convert("RGBA")


def _mask(base, m, cx, cy, width, alpha, color=(255, 255, 255)):
    mm = m.resize((int(width), int(width * m.height / m.width)), Image.LANCZOS)
    lay = Image.new("RGBA", mm.size, color + (0,)); lay.putalpha(mm.point(lambda v: int(v * alpha)))
    base.alpha_composite(lay, (int(cx - mm.width / 2), int(cy - mm.height / 2)))


def end_card(base, t, head):
    w, h = base.size
    e = lambda a, d=14: max(0.0, min(1.0, (t - a) / d))
    base = Image.alpha_composite(base, Image.new("RGBA", base.size, (9, 10, 12, int(205 * e(0, 16)))))
    if ICON is not None:
        _mask(base, ICON, w / 2, h * 0.30 + (1 - e(4)) * h * 0.015, w * 0.20, e(4))
    _mask(base, LOGO, w / 2, h * 0.405 + (1 - e(8)) * h * 0.015, w * 0.64, e(8))
    d = ImageDraw.Draw(base)
    def ctext(txt, fn, col, y, al, maxw=0.9):
        if al <= 0: return
        while d.textlength(txt, font=fn) > w * maxw and fn.size > 10:
            fn = ImageFont.truetype(fn.path, fn.size - 2)
        bb = d.textbbox((0, 0), txt, font=fn)
        d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], y - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=fn, fill=col + (int(255 * al),))
    ctext("Łączniki do konstrukcji drewnianych", font("Inter-Light.otf", w * 0.042), (225, 225, 225), h * 0.475, e(14))
    ctext(head, font("Jost.ttf", w * 0.066), (255, 255, 255), h * 0.585, e(22))
    al = e(30)
    if al > 0:
        fn = font("Jost.ttf", w * 0.056); txt = "Zapytaj o zestaw"
        bb = d.textbbox((0, 0), txt, font=fn); bw, bh = bb[2] - bb[0], bb[3] - bb[1]
        px, py = w * 0.07, w * 0.035; cy = h * 0.675 + (1 - al) * h * 0.01
        lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((w / 2 - bw / 2 - px, cy - bh / 2 - py, w / 2 + bw / 2 + px, cy + bh / 2 + py), radius=int(bh / 2 + py), fill=(222, 178, 104, int(255 * al)))
        dl.text((w / 2 - bw / 2 - bb[0], cy - bh / 2 - bb[1]), txt, font=fn, fill=(18, 18, 20, int(255 * al)))
        base = Image.alpha_composite(base, lay); d = ImageDraw.Draw(base)
    ctext("Napisz do nas na Facebooku lub Instagramie", font("Inter-Light.otf", w * 0.034), (200, 200, 200), h * 0.745, e(38))
    return base


def frame_path(src, f):
    for ext in (".jpg", ".png"):
        p = os.path.join(src, f"f{f:04d}{ext}")
        if os.path.exists(p): return p
    raise FileNotFoundError(f"missing frame {f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--audio", default=""); ap.add_argument("--cover", default="")
    a = ap.parse_args(); S = json.load(open(a.spec)); end0, nf = S["end0"], S["nf"]; head = HEAD.get(S["variant"], "Zbuduj własną pergolę")
    missing = [f for f in range(end0) if not any(os.path.exists(os.path.join(a.src, f"f{f:04d}{x}")) for x in (".jpg", ".png"))]
    if missing:
        sys.exit(f"MISSING {len(missing)} frames: {missing[:20]}")
    tmp = a.out + "_frames"; os.makedirs(tmp, exist_ok=True)
    last = Image.open(frame_path(a.src, end0 - 1)).convert("RGB")
    for f in range(nf):
        if f < end0:
            im = film(Image.open(frame_path(a.src, f)), f)
        else:
            t = f - end0
            im = film(last.filter(ImageFilter.GaussianBlur(radius=last.width * 0.012 * min(1, t / 10))), f)
            im = end_card(im, t, head)
        im.convert("RGB").save(os.path.join(tmp, f"{f:04d}.png"))
    if a.cover:     # cover: the hero frame of the last shot, clean (no text)
        film(Image.open(frame_path(a.src, max(0, end0 - 20))), 0).convert("RGB").save(a.cover, quality=92)
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(tmp, "%04d.png")]
    if a.audio: cmd += ["-i", a.audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "veryfast", "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    print("wrote", a.out)
