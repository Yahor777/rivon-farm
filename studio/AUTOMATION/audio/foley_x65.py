#!/usr/bin/env python3
"""RVN-0065 «Cały rok pod pergolą» (Motion, no voice): one garden, four seasons on hard cuts (f101 / f201 / f301).
Each season has its own natural ambience (Moodist; sounds under the Pixabay Content License / CC0 per the repo README), switched exactly on the picture
cuts with a 3-frame (0.1 s) equal-power crossfade:
  winter 0-3.333 s  : snow-muffled wind (LP 2.2 kHz) + distant crows
  spring 3.333-6.667: birds + a little wind in the leaves
  summer 6.667-10.0 : crickets + soft bees (far) + wind in the leaves
  autumn 10.0-15.0  : wind in the trees (leaves rustle) + wind, a distant crow
Output = sfx bed; then build_mix.py (silent voice) adds S1 at the logo and normalises to -14 LUFS.

usage: foley_x65.py --moodist DIR --out bed.wav [--dur 15.0]
"""
import argparse, os, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ambience_bed import load

CUTS = (100 / 30.0, 200 / 30.0, 300 / 30.0)        # first frame of a season = f101/f201/f301 -> t = (f-1)/30


def lp(x, f):
    return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x, axis=0)


def bp(x, a, b):
    return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x, axis=0)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--moodist", required=True); a.add_argument("--out", required=True); a.add_argument("--dur", type=float, default=15.0)
    o = a.parse_args()
    rng = np.random.default_rng(65); n = int(o.dur * SR); D = o.dur
    snd = os.path.join(o.moodist, "public", "sounds")
    L = lambda p, off: load(os.path.join(snd, p), D, off, 65)
    g = lambda db: 10 ** (db / 20)
    winter = lp(L("nature/wind.mp3", rng.uniform(5, 40)), 2200) * g(-24) + bp(L("animals/crows.mp3", rng.uniform(3, 30)), 300, 5000) * g(-31)
    spring = L("animals/birds.mp3", rng.uniform(3, 40)) * g(-28) + L("nature/wind-in-trees.mp3", rng.uniform(5, 30)) * g(-37)     # pre-final P1-4: seasons within ~3 LU
    summer = (L("animals/crickets.mp3", rng.uniform(3, 30)) * g(-25.5) + bp(L("animals/beehive.mp3", rng.uniform(3, 30)), 200, 3000) * g(-35.5)
              + L("nature/wind-in-trees.mp3", rng.uniform(30, 60)) * g(-29.5))
    autumn = (L("nature/wind-in-trees.mp3", rng.uniform(60, 90)) * g(-19.5) + lp(L("nature/wind.mp3", rng.uniform(40, 80)), 3000) * g(-26.5)
              + bp(L("animals/crows.mp3", rng.uniform(30, 60)), 300, 5000) * g(-33))
    layers = [winter, spring, summer, autumn]
    t = np.arange(n) / SR; xf = 0.1
    bed = np.zeros((n, 2))
    edges = [0.0, *CUTS, D + 1]
    for k, lay in enumerate(layers):
        w = np.ones(n)
        if k > 0:
            u = np.clip((t - edges[k]) / xf, 0, 1); w *= np.sin(u * np.pi / 2)            # fade in over the 0.1 s after the cut
        if k < 3:
            u = np.clip((t - edges[k + 1]) / xf, 0, 1); w *= np.cos(u * np.pi / 2)        # fade out over the 0.1 s after the next cut
        bed += lay * w[:, None]
    fade = np.ones(n); k = int(0.1 * SR)          # final QA r1: 3-frame fade-in (the hook moves from frame 1)
    fade[:k] = np.linspace(0, 1, k); fade[-int(0.8 * SR):] = np.linspace(1, 0, int(0.8 * SR))
    bed *= fade[:, None]; bed /= max(1.0, np.abs(bed).max() / 0.7)
    sf.write(o.out, bed.astype(np.float32), SR, subtype="PCM_24")
    print("bed", o.out, f"{D:.2f}s")


if __name__ == "__main__":
    main()
