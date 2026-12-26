#!/usr/bin/env python3
"""RVN-0063 foley (Akademia, voice): covered timber yard (Moodist wind-in-trees + birds outside, Pixabay/CC0, low) +
the beam going into the dip bath: lapping liquid while the beam enters (Moodist waves/river band-passed, envelope = entry
speed), a soft surge when it comes up, and synthesised drips (plip) where the drops of X63 hit the surface (same seeds and
timing as shot_X63). Two stems: <out>_bed.wav (duck it under the voice), <out>_hit.wav (drips, added after ducking).
usage: foley_x63.py --moodist DIR --out sfx.wav [--dur 17.0]"""
import argparse, os, sys, math
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR, FPS = 48000, 30
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ambience_bed import load as load_loop
SURF, W = 0.48, 0.094

def e(f, a, b):
    u = min(1.0, max(0.0, (f - a) / (b - a))); return u * u * (3 - 2 * u)

def beam_z(f):
    u = max(0.0, min(1.0, (f + 25.0) / 185.0)); down = 0.20 + 0.88 * (1 - u) ** 1.7
    return down + (0.93 - 0.20) * e(f, 172.0, 240.0)

def emerge():
    for f10 in range(1720, 3000):
        if beam_z(f10 / 10.0) - W / 2 > SURF + 0.002: return f10 / 10.0
    return 300.0

def main():
    a = argparse.ArgumentParser(); a.add_argument("--moodist", required=True); a.add_argument("--out", required=True); a.add_argument("--dur", type=float, default=17.0)
    o = a.parse_args(); n = int(o.dur * SR); t = np.arange(n) / SR; snd = os.path.join(o.moodist, "public", "sounds")
    bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)
    bed = load_loop(os.path.join(snd, "nature", "wind-in-trees.mp3"), o.dur, 5.0, 0) * 10 ** (-33 / 20)
    bed += bp(load_loop(os.path.join(snd, "animals", "birds.mp3"), o.dur, 22.0, 0), 1500, 7000) * 10 ** (-36 / 20)
    room = np.random.default_rng(3).standard_normal((n, 2)); bed += sosfilt(butter(2, 400, "low", fs=SR, output="sos"), room, axis=0) * 10 ** (-48 / 20)
    # lapping: liquid band of the waves loop, envelope = how much beam is crossing the surface x its speed
    lap = bp(load_loop(os.path.join(snd, "nature", "waves.mp3"), o.dur, 3.0, 0), 250, 3500)
    fr = t * FPS; z = np.array([beam_z(f) for f in fr]); v = np.abs(np.gradient(z)) * SR / FPS          # m/frame
    cross = ((z - W / 2 < SURF + 0.03) & (z + W / 2 > SURF - 0.10)).astype(float)
    envl = np.convolve(cross * np.minimum(1.0, v / 0.006), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    after = np.exp(-np.maximum(0, fr - 160) / 45.0) * (fr > 150) * 0.35 + np.exp(-np.maximum(0, fr - emerge()) / 30.0) * (fr > emerge()) * 0.6
    bed += lap * (np.clip(envl, 0, 1) + after)[:, None] * 10 ** (-20 / 20)
    # drips: same RNG and timing as shot_X63 (16 drops, start em+8+11k±3, fall from the beam bottom to the surface)
    rr = np.random.default_rng(631); em = emerge(); hit = np.zeros((n, 2))
    for k in range(16):
        side = k % 4
        if not side: rr.uniform(0.0, 0.003)
        rr.uniform(-0.035, 0.035)
        if side == 3: rr.uniform(0.9, 1.45)
        t0 = em + 8 + 11 * k + rr.uniform(-3, 3)
        zb = beam_z(t0) - W / 2 - 0.0025; tf = math.sqrt(max(0.0, 2 * (zb - SURF) / 9.81)) * FPS
        i = int((t0 + tf) / FPS * SR)
        if i >= n - SR // 4: continue
        L = int(0.09 * SR); tt = np.arange(L) / SR; f0 = 1500 + 300 * ((k * 7) % 5)
        pl = np.sin(2 * np.pi * (f0 * tt - 0.5 * 9000 * tt * tt).clip(0)) * np.exp(-tt / 0.018) + 0.3 * np.random.default_rng(k).standard_normal(L) * np.exp(-tt / 0.004)
        g = 10 ** ((-14 - 2 * (k % 3)) / 20); pan = ((k * 37) % 9 - 4) / 12.0
        hit[i:i + L, 0] += pl * g * (1 - max(0, pan)); hit[i:i + L, 1] += pl * g * (1 + min(0, pan))
    fade = np.ones(n); k = int(0.2 * SR); fade[:k] = np.linspace(0, 1, k); fade[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
    bed *= fade[:, None]; bed = sosfilt(butter(2, 35, "high", fs=SR, output="sos"), bed, axis=0)
    sc = max(1.0, np.abs(bed).max() / 0.8, np.abs(hit).max() / 0.8)
    sf.write(o.out.replace(".wav", "_bed.wav"), (bed / sc).astype(np.float32), SR, subtype="PCM_24")
    sf.write(o.out.replace(".wav", "_hit.wav"), (hit / sc).astype(np.float32), SR, subtype="PCM_24")
    print("foley x63", o.out, "emerge f%.1f" % em)

if __name__ == "__main__":
    main()
