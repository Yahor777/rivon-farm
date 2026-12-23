#!/usr/bin/env python3
"""Stem mix for no-voice Motion/ASMR videos: the bed (ambience + slide) is brought to the loudness target and
limited on its own; the hit stem (impact) and the sound signature are added AFTER that, at fixed peak levels, so the
final limiter never flattens the hit to the level of the bed (RVN-0018 QA r3).

usage: mix_stems.py --bed bed.wav --hit hit.wav --signature S1.wav --sig-at 14.73 --dur 16.5 --out mix.wav
       [--lufs -14] [--hit-peak -2.3] [--sig-peak -3.5]
"""
import argparse, subprocess, json
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import resample_poly

SR = 48000


def load(p, n):
    x, sr = sf.read(p, always_2d=True)
    if sr != SR:
        x = resample_poly(x, SR, sr, axis=0)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    y = np.zeros((n, 2)); y[:min(n, len(x))] = x[:n]
    return y


def true_peak(x):
    return 20 * np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max() + 1e-12)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--bed", required=True); a.add_argument("--hit", required=True); a.add_argument("--signature")
    a.add_argument("--sig-at", type=float, default=0.0); a.add_argument("--dur", type=float, required=True)
    a.add_argument("--out", required=True); a.add_argument("--lufs", type=float, default=-14.0)
    a.add_argument("--hit-peak", type=float, default=-2.3); a.add_argument("--sig-peak", type=float, default=-3.5)
    a.add_argument("--tp", type=float, default=-1.8)
    o = a.parse_args()
    n = int(o.dur * SR)
    bed = load(o.bed, n); hit = load(o.hit, n)
    sig = np.zeros((n, 2))
    if o.signature:
        s = load(o.signature, n); i = int(o.sig_at * SR); sig[i:] = s[:n - i]
        sig = sig / (np.abs(sig).max() + 1e-12) * 10 ** (o.sig_peak / 20)
    meter = pyln.Meter(SR)
    hit = hit / (np.abs(hit).max() + 1e-12) * 10 ** (o.hit_peak / 20)
    g = 1.0
    for _ in range(30):                       # bed gain so that the WHOLE mix hits the target
        m = bed * g + hit + sig
        L = meter.integrated_loudness(m)
        if abs(L - o.lufs) < 0.02:
            break
        g *= 10 ** ((o.lufs - L) / 20)
    bedg = bed * g
    # bed-only peak limiter at the true-peak ceiling (no effect on the hit, added afterwards)
    lim = 10 ** ((o.tp - 0.3) / 20)
    pk = np.abs(bedg).max(1)
    gain = np.minimum(1.0, lim / (pk + 1e-12))
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    gain = uniform_filter1d(minimum_filter1d(gain, int(0.012 * SR)), int(0.008 * SR))
    m = bedg * gain[:, None] + hit + sig
    tp = true_peak(m)
    if tp > o.tp:
        m *= 10 ** ((o.tp - tp) / 20)
    sf.write(o.out, m.astype(np.float32), SR, subtype="PCM_24")
    print(json.dumps({"out": o.out, "I": round(meter.integrated_loudness(m), 2), "TP": round(true_peak(m), 2), "bed_gain_db": round(20 * np.log10(g), 2)}))


if __name__ == "__main__":
    main()
