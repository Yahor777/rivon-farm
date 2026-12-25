#!/usr/bin/env python3
"""RVN-0005 foley (synthesised, like sfx_wood.py - owner-approved synthetic crack/whoosh family, 09.12):
brush strokes on wood (bristle swish, level follows the brush speed of the shot code), bristles on steel (short
scratches), soft airy whoosh for the two x-rays, wood sliding into the steel arm + a soft seat knock.
Event times = a05_shots.py animation (global timeline, storyboard v3). Output: 48 kHz stereo wav.

usage: foley_a05.py --out foley.wav [--dur 26.5]
"""
import argparse
import numpy as np
from scipy.signal import butter, sosfilt
import soundfile as sf

SR = 48000
rng = np.random.default_rng(5)


def bp(x, lo, hi, order=3):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def ease_out(t):
    t = np.clip(t, 0, 1); return 1 - (1 - t) ** 3


def ease(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def speed_env(t, t0, t1, fn):
    """|d/dt fn((t - t0) / (t1 - t0))| normalised to 1 at its peak, 0 outside."""
    u = (t - t0) / (t1 - t0); p = fn(u)
    v = np.abs(np.gradient(p, t)); v[(u < 0) | (u > 1)] = 0
    return v / max(v.max(), 1e-9)


def swish(n, seed):
    """bristles dragged over planed pine: broadband hiss (2-9 kHz) + soft body (300-1400 Hz), grainy (fibre ticks)."""
    r = np.random.default_rng(seed)
    hi = bp(r.standard_normal(n), 2000, 9000)
    lo = bp(r.standard_normal(n), 300, 1400)
    grain = bp(r.standard_normal(n), 8, 40, order=2); grain = 0.65 + 0.35 * grain / (np.abs(grain).max() + 1e-9)
    return (0.7 * hi + 0.45 * lo) * grain


def whoosh(n):
    t = np.linspace(0, 1, n)
    x = rng.standard_normal(n)
    out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):
        f = 500 + 2200 * np.sin(np.pi * t[i])
        out[i:i + seg] = bp(x[i:i + seg], f * 0.6, min(f * 1.6, 20000), order=2)
    return out * np.sin(np.pi * t) ** 2


def knock(n, f=118, decay=0.07):
    t = np.arange(n) / SR
    b = np.sin(2 * np.pi * f * t) * np.exp(-t / decay) + 0.35 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t / (decay * 0.45))
    c = bp(rng.standard_normal(n), 1800, 6500) * np.exp(-t / 0.006) * 0.5         # the steel edge: a dry tick
    return b + c


def place(out, x, t0, gain_db, pan=0.0):
    i = int(t0 * SR); x = x[: max(0, len(out) - i)] * 10 ** (gain_db / 20)
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    out[i:i + len(x), 0] += x * l * 1.41; out[i:i + len(x), 1] += x * r * 1.41


def main():
    a = argparse.ArgumentParser(); a.add_argument("--out", required=True); a.add_argument("--dur", type=float, default=26.5)
    o = a.parse_args()
    N = int(o.dur * SR); out = np.zeros((N, 2)); t = np.arange(N) / SR
    fr = lambda f: (f - 1) / 30.0                                       # global frame -> seconds
    # S1: stroke f1-48 (ease_out), press on the steel mouth f46-58
    e = speed_env(t, fr(1) - 0.10, fr(48), ease_out) ** 0.7
    e = np.convolve(e, np.hanning(960) / np.hanning(960).sum(), "same")
    place(out, swish(N, 1) * e, 0.0, -16, pan=0.15)
    press = np.exp(-((t - fr(52)) / 0.12) ** 2)
    place(out, bp(rng.standard_normal(N), 3000, 10000) * press, 0.0, -22, pan=0.0)
    # x-ray 1 (S1 f148-170) and x-ray 2 (S3 local 70-90 = global 271-291)
    for g0, g1 in ((fr(146), fr(172)), (fr(201 + 68), fr(201 + 92))):
        w = whoosh(int((g1 - g0) * SR)); place(out, w, g0, -24)
    # S3 (global start f202 = local 1): stroke down local 1-40, jiggle on the rim local 44-72 (period ~14 f)
    L3 = 201
    e = speed_env(t, fr(L3 + 1) - 0.05, fr(L3 + 40), ease_out) ** 0.7
    e = np.convolve(e, np.hanning(960) / np.hanning(960).sum(), "same")
    place(out, swish(N, 2) * e, 0.0, -18, pan=-0.1)
    for k in range(3):
        tc = fr(L3 + 47 + 14 * k)
        sc = np.exp(-((t - tc) / 0.06) ** 2) * (0.8 - 0.2 * k)
        place(out, bp(rng.standard_normal(N), 2500, 11000) * sc, 0.0, -21)
    # S4 (global f307 = local 1): long stroke local 1-100, speed (2 - 2u)
    L4 = 306
    e = speed_env(t, fr(L4 + 1) - 0.05, fr(L4 + 100), lambda u: np.clip(u, 0, 1) * (2 - np.clip(u, 0, 1))) ** 0.6
    e = np.convolve(e, np.hanning(1440) / np.hanning(1440).sum(), "same")
    e = e * np.clip((fr(L4 + 61) - t) / 0.04, 0, 1)            # review r1: S4 split, hard cut to S4b (no brush) at local 61
    place(out, swish(N, 3) * e, 0.0, -17, pan=0.2)
    # S5 (global f433): the brush lifts off the end grain (a short last brush-off)
    L5 = 432
    e = np.exp(-((t - fr(L5 + 4)) / 0.10) ** 2)
    place(out, swish(N, 4) * e, 0.0, -23, pan=-0.2)
    # S6 (global f619 = local 1): beam slides local 4-48 (ease^0.6), soft seat at local 48
    L6 = 618
    e = speed_env(t, fr(L6 + 4), fr(L6 + 48), lambda u: ease(u) ** 0.6) ** 0.8
    e = np.convolve(e, np.hanning(960) / np.hanning(960).sum(), "same")
    fric = bp(rng.standard_normal(N), 180, 1600) * (0.75 + 0.25 * bp(rng.standard_normal(N), 15, 60, order=2) / 0.05)
    fric = fric / (np.abs(fric).max() + 1e-9)
    place(out, fric * e, 0.0, -17)
    place(out, knock(int(0.5 * SR)), fr(L6 + 48), -12)
    sf.write(o.out, out.astype(np.float32), SR)
    print("foley", o.out, "peak", round(20 * np.log10(np.abs(out).max() + 1e-9), 1), "dBFS")


if __name__ == "__main__":
    main()
