#!/usr/bin/env python3
"""RVN-0062 foley (Detail, voice): frosty winter morning ambience (Moodist wind + distant crows, Pixabay/CC0) + the rafter
coming down into Mocowanie belek 2: a short wood-on-steel brush in the last frames of the drop and ONE seat knock (Kenney
CC0 wood + light plate) at the seat frame (X62_SEAT in SCENES/akademia_wood/xmas_shots.py). One sfx bed for build_mix.py.

usage: foley_x62.py --moodist DIR --sfx videos/weekly/sfx --out sfx.wav [--dur 16.0]
"""
import argparse, os, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR, FPS = 48000, 30
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ambience_bed import load as load_loop
from foley_x16 import bp, load_ogg

SEAT = 95          # rafter bottom reaches the hanger saddle (3 mm settle to f106)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--moodist", required=True); a.add_argument("--sfx", required=True); a.add_argument("--out", required=True)
    a.add_argument("--dur", type=float, default=16.0)
    a.add_argument("--wind-db", type=float, default=-27.0); a.add_argument("--crows-db", type=float, default=-33.0)
    a.add_argument("--brush-db", type=float, default=-30.0); a.add_argument("--hit-db", type=float, default=-5.0)
    o = a.parse_args()
    rng = np.random.default_rng(62)
    n = int(o.dur * SR); t = np.arange(n) / SR
    snd = os.path.join(o.moodist, "public", "sounds")
    wind = load_loop(os.path.join(snd, "nature", "wind.mp3"), o.dur, 11.0, 0)
    wind = sosfilt(butter(2, 2500, "low", fs=SR, output="sos"), wind, axis=0) * 10 ** (o.wind_db / 20)
    crows = load_loop(os.path.join(snd, "animals", "crows.mp3"), o.dur, 4.0, 0)
    crows = sosfilt(butter(2, [400, 5000], "band", fs=SR, output="sos"), crows, axis=0) * 10 ** (o.crows_db / 20)
    bed = wind + crows
    # wood brushing the steel side flanges in the last ~0.4 s of the drop
    noise = rng.standard_normal(n)
    env = np.clip((t * FPS - (SEAT - 12)) / 12, 0, 1) * (t * FPS < SEAT)
    br = (bp(noise, 700, 3800) * 0.6 + bp(noise, 200, 600) * 0.4) * env * (1 + 0.3 * np.sin(2 * np.pi * 11 * t))
    br = br / (np.sqrt(np.mean(br[env > 0.3] ** 2)) + 1e-9) * 10 ** (o.brush_db / 20)
    bed += np.stack([br, np.roll(br, 12)], 1)
    S = lambda nm: load_ogg(os.path.join(o.sfx, nm + ".ogg"))
    lp = lambda x, f: sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)
    hp = lambda x, f: sosfilt(butter(2, f, "high", fs=SR, output="sos"), x)
    hit = np.zeros((n, 2))
    def put(x, frame, db, pan=0.0):
        i = int(frame / FPS * SR); L = min(len(x), n - i); g = 10 ** (db / 20)
        hit[i:i + L, 0] += x[:L] * g * (1 - max(0, pan)); hit[i:i + L, 1] += x[:L] * g * (1 + min(0, pan))
    # hush the bed around the knock so it reads
    hush = np.clip(1 - np.abs(t - SEAT / FPS) / 0.35, 0, 1); hush = 0.5 - 0.5 * np.cos(np.pi * hush)
    bed *= (1 - (1 - 10 ** (-6 / 20)) * hush)[:, None]
    put(hp(lp(S("impact_wood_medium_002"), 3200), 110), SEAT, o.hit_db)
    put(hp(S("impact_plate_light_001"), 400), SEAT, o.hit_db - 12, pan=-0.2)
    put(hp(lp(S("impact_wood_medium_004"), 2400), 120), SEAT + 9, o.hit_db - 14)          # 3 mm settle
    fade = np.ones(n); k = int(0.2 * SR); fade[:k] = np.linspace(0, 1, k); fade[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
    bed *= fade[:, None]
    bed = sosfilt(butter(2, 35, "high", fs=SR, output="sos"), bed, axis=0)
    sc = max(1.0, np.abs(bed).max() / 0.8, np.abs(hit).max() / 0.8)
    sf.write(o.out.replace(".wav", "_bed.wav"), (bed / sc).astype(np.float32), SR, subtype="PCM_24")        # ducked under the voice
    sf.write(o.out.replace(".wav", "_hit.wav"), (hit / sc).astype(np.float32), SR, subtype="PCM_24")        # added after the ducking
    print("foley x62", o.out, f"seat at {SEAT / FPS:.2f}s")


if __name__ == "__main__":
    main()
