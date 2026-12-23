#!/usr/bin/env python3
"""RVN-0018 foley bed (no voice, no music): garden ambience (Moodist, Pixabay/CC0) + the beam sliding into the
Trojak 3D arm (synthesised friction: planed wood on plywood shim, then wood in the steel sleeve) + the seat
(Kenney CC0 wood impact + a short dull steel ring) at the frame the beam seats. Frames from xmas_shots.py X18.

usage: foley_x18.py --moodist DIR --sfx videos/weekly/sfx --out bed.wav [--dur 16.5]
"""
import argparse, os, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR, FPS = 48000, 30
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ambience_bed import load as load_loop


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)


def load_ogg(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    return x / (np.abs(x).max() + 1e-9)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--moodist", required=True); a.add_argument("--sfx", required=True); a.add_argument("--out", required=True)
    a.add_argument("--dur", type=float, default=16.5)
    a.add_argument("--slide-db", type=float, default=-33.0); a.add_argument("--click-db", type=float, default=-4.0)
    a.add_argument("--stems", action="store_true"); a.add_argument("--hit-drive", type=float, default=0.0)
    a.add_argument("--amb-plr", type=float, default=9.0, help="peak-to-RMS cap of the bed before the knock, dB")
    a.add_argument("--slide", default="62:290:304", help="start:slow:seat frames of the beam move")
    o = a.parse_args()
    rng = np.random.default_rng(18)
    n = int(o.dur * SR); t = np.arange(n) / SR
    snd = os.path.join(o.moodist, "public", "sounds")
    f0, f1, f2 = map(int, o.slide.split(":"))
    t0, t1, t2 = f0 / FPS, f1 / FPS, f2 / FPS
    birds = load_loop(os.path.join(snd, "animals", "birds.mp3"), o.dur, 22.0, 0) * 10 ** (-24 / 20)
    # final QA r1: a chirp at f298-300 read as an early knock -> birds dip 9 dB around the seat (t2 -0.35 s .. +0.35 s)
    # final QA r2: a chirp at f298-300 still peaked 5 dB under the knock -> deeper (-16 dB) and wider dip, fully down from -0.40 s
    dip = np.clip(1 - np.abs(t - t2) / 0.60, 0, 1); dip = 0.5 - 0.5 * np.cos(np.pi * np.clip(dip * 2.4, 0, 1))
    birds *= (1 - (1 - 10 ** (-16 / 20)) * dip)[:, None]
    bed = birds + load_loop(os.path.join(snd, "nature", "wind-in-trees.mp3"), o.dur, 11.0, 0) * 10 ** (-30 / 20)
    # beam speed envelope: eased start, eased stop at t1, creep to the seat at t2 (same shape as the Bezier keys)
    v = np.zeros(n)
    m = (t >= t0) & (t < t1); u = (t[m] - t0) / (t1 - t0); v[m] = np.sin(np.pi * u) ** 0.8
    m2 = (t >= t1) & (t < t2); v[m2] = 0.06 * np.clip(1 - (t[m2] - t1) / (0.5 * (t2 - t1)), 0, 1)   # near-quiet for the last frames before the knock
    # the end enters the steel sleeve at ~0.30 of the move (mouth reached); inside: brighter, tighter friction
    inside = np.clip((t - (t0 + 0.30 * (t1 - t0))) / 0.15, 0, 1)
    noise = rng.standard_normal(n)
    grain = 1 + 0.35 * np.sin(2 * np.pi * (7 + 3 * v) * t + rng.uniform(0, 6)) * rng.uniform(0.6, 1.0)   # fibre chatter
    dull = bp(noise, 180, 1400) * 0.9
    bright = bp(noise, 900, 4200) * 0.55 + bp(noise, 250, 700) * 0.35
    slide = ((1 - inside) * dull + inside * bright) * v * grain
    slide = slide / (np.sqrt(np.mean(slide[v > 0.2] ** 2)) + 1e-9) * 10 ** (o.slide_db / 20)    # final QA r2: -33 (was -28.5; after loudnorm the slide matched the knock); final QA r1: slide 4.5 dB lower again (review r1: slide 4 dB under, the seat knock is the hit
    bed += np.stack([slide, np.roll(slide, 14)], 1)
    # final QA r2: after loudnorm to -14 LUFS the limiter squashed every peak to -2 dBFS, so bird chirps and the slide
    # peaked as high as the knock. Lookahead-limit the bed (ambience + slide) to a fixed peak-to-RMS ratio, so that after
    # normalisation only the knock reaches the ceiling.
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    bed = sosfilt(butter(2, 35, "high", fs=SR, output="sos"), bed, axis=0)          # sub-35 Hz rumble only eats headroom
    hush = np.clip(1 - np.abs(t - (t2 - 0.16)) / 0.30, 0, 1); hush = 0.5 - 0.5 * np.cos(np.pi * np.clip(hush * 1.8, 0, 1))
    bed *= (1 - (1 - 10 ** (-7 / 20)) * hush)[:, None]                               # a breath of quiet just before the seat
    env = maximum_filter1d(np.abs(bed).max(1), int(0.006 * SR))
    thr = np.sqrt(np.mean(bed[int(2 * SR):] ** 2)) * 10 ** (o.amb_plr / 20)
    g = np.minimum(1.0, thr / (env + 1e-12)); g = -maximum_filter1d(-g, int(0.012 * SR)); g = uniform_filter1d(g, int(0.010 * SR))
    bed *= g[:, None]
    # seat: wood heavy impact (low-passed body) + quiet short dull steel ring
    i = int(t2 * SR)
    w = load_ogg(os.path.join(o.sfx, "impact_wood_heavy_001.ogg")); w = sosfilt(butter(2, 2500, "low", fs=SR, output="sos"), w)
    s = load_ogg(os.path.join(o.sfx, "impact_metal_light_002.ogg")); s = s[: int(0.25 * SR)] * np.linspace(1, 0, min(len(s), int(0.25 * SR)))
    # final QA r2: the knock's energy sat below 200 Hz (lost on a phone speaker) -> trim the sub, add the impact's own
    # 1-4 kHz attack (first 60 ms) so the seat reads on small speakers, a few dB above the slide after loudnorm
    w = sosfilt(butter(2, 110, "high", fs=SR, output="sos"), w)
    ck = bp(w, 1000, 4000, 2); kk = int(0.06 * SR); ck[kk:] = 0; ck[:kk] *= np.linspace(1, 0, kk) ** 1.5
    ck = ck / (np.abs(ck).max() + 1e-9) * 10 ** (o.click_db / 20)
    hit = np.zeros_like(bed)
    for x, g in ((w, -2.5), (s, -22.0), (ck, 0.0)):
        L = min(len(x), n - i); hit[i:i + L] += (x[:L] * 10 ** (g / 20))[:, None]
    if o.hit_drive > 0:      # REWORK: soft-clip the seat so it carries more energy per peak (it is mixed after the bed limiter)
        pk = np.abs(hit).max(); hit = np.tanh(hit / pk * o.hit_drive) / np.tanh(o.hit_drive) * pk
    fade = np.ones(n); k = int(0.3 * SR); fade[:k] = np.linspace(0, 1, k); fade[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
    bed *= fade[:, None]
    if o.stems:              # REWORK: separate stems -> mix_stems.py puts the knock (and S1) after the bed's loudness/limiter stage
        sc = max(np.abs(bed).max(), np.abs(hit).max()) / 0.8
        sf.write(o.out.replace(".wav", "_bed.wav"), (bed / sc).astype(np.float32), SR, subtype="PCM_24")
        sf.write(o.out.replace(".wav", "_hit.wav"), (hit / sc).astype(np.float32), SR, subtype="PCM_24")
    bed = bed + hit; bed /= max(1.0, np.abs(bed).max() / 0.8)
    sf.write(o.out, bed.astype(np.float32), SR, subtype="PCM_24")
    print("foley", o.out, f"seat at {t2:.2f}s")


if __name__ == "__main__":
    main()
