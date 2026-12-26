#!/usr/bin/env python3
"""RVN-0064 «Pierwszy śnieg na pergoli» (Motion, no voice): winter garden after a snowfall. Moodist wind (soft, low-passed:
snow muffles), a little wind in the firs, two distant crows, a very soft synth whoosh on the crane move (sfx_wood.whoosh,
owner-approved 09.12). Output = sfx bed; then build_mix.py (silent voice) adds S1 at the logo and normalises to -14 LUFS.

usage: foley_x64.py --moodist DIR --out bed.wav [--dur 15.0]
"""
import argparse, os, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ambience_bed import load


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--moodist", required=True); a.add_argument("--out", required=True); a.add_argument("--dur", type=float, default=15.0)
    a.add_argument("--wind-db", type=float, default=-25.0); a.add_argument("--trees-db", type=float, default=-31.0)
    a.add_argument("--crows-db", type=float, default=-31.0); a.add_argument("--whoosh-db", type=float, default=-31.0)   # QA r1 P2: whoosh was ~6 LU over S1
    o = a.parse_args()
    rng = np.random.default_rng(64); n = int(o.dur * SR)
    snd = os.path.join(o.moodist, "public", "sounds")
    wind = load(os.path.join(snd, "nature", "wind.mp3"), o.dur, rng.uniform(5, 40), 64)
    wind = sosfilt(butter(2, 2200, "low", fs=SR, output="sos"), wind, axis=0)          # snow-muffled
    wind /= np.sqrt(np.mean(wind ** 2))
    trees = load(os.path.join(snd, "nature", "wind-in-trees.mp3"), o.dur, rng.uniform(5, 30), 64)
    crows = load(os.path.join(snd, "animals", "crows.mp3"), o.dur, rng.uniform(3, 30), 64)
    crows = sosfilt(butter(2, [300, 5000], "band", fs=SR, output="sos"), crows, axis=0)   # distance
    bed = wind * 10 ** (o.wind_db / 20) + trees * 10 ** (o.trees_db / 20) + crows * 10 ** (o.crows_db / 20)
    import sfx_wood
    w = np.zeros(n); sfx_wood.whoosh(4.2, 9.4, w)                                         # crane up/back f126-282
    if np.abs(w).max() > 0:
        w = w / np.sqrt(np.mean(w[np.abs(w) > 1e-6] ** 2)) * 10 ** (o.whoosh_db / 20)
        bed += np.stack([w, np.roll(w, 18)], 1)
    fade = np.ones(n); k = int(0.25 * SR); fade[:k] = np.linspace(0, 1, k); fade[-int(0.8 * SR):] = np.linspace(1, 0, int(0.8 * SR))
    bed *= fade[:, None]; bed /= max(1.0, np.abs(bed).max() / 0.7)
    sf.write(o.out, bed.astype(np.float32), SR, subtype="PCM_24")
    print("bed", o.out, f"{o.dur:.2f}s")


if __name__ == "__main__":
    main()
