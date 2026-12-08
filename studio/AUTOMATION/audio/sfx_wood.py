#!/usr/bin/env python3
"""Synthesised wood sounds for edits (placeholder until recorded CC0 foley is in the library).

crack: dry wood check — accelerating fibre ticks, a main snap, a short low body knock.
whoosh: soft air pass for a fast camera move (band-passed noise, swept).
Times in seconds; output 48 kHz stereo wav.

usage: sfx_wood.py --out a.wav --dur 5 --crack 0.0:0.73 --whoosh 1.2:2.0
"""
import argparse
import numpy as np
from scipy.signal import butter, sosfilt
import soundfile as sf

SR = 48000
rng = np.random.default_rng(11)


def bp(x, lo, hi, order=4):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def tick(n, lo=1500, hi=7000, decay=0.004):
    t = np.arange(n) / SR
    return bp(rng.standard_normal(n), lo, hi) * np.exp(-t / decay)


def body(n, f=150, decay=0.06):
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t / decay) + 0.5 * np.sin(2 * np.pi * f * 2.6 * t) * np.exp(-t / (decay * 0.5))


def crack(t0, t1, out):
    # fibre ticks accelerate towards the snap at t1
    dur = t1 - t0
    times = []
    t = 0.0
    while t < dur:
        times.append(t)
        gap = 0.09 * (1 - t / dur) ** 1.6 + 0.006
        t += gap * rng.uniform(0.6, 1.4)
    for tt in times:
        i = int((t0 + tt) * SR)
        g = 1.0 + 0.6 * (tt / dur) ** 2
        n = int(0.02 * SR)
        s = tick(n) * g
        out[i:i + n] += s[: len(out) - i]
    # main snap
    i = int(t1 * SR)
    n = int(0.25 * SR)
    snap = tick(n, 900, 9000, 0.012) * 1.0 + body(n, 140, 0.05) * 0.45 + tick(n, 200, 1200, 0.03) * 0.5
    out[i:i + n] += snap[: len(out) - i]
    # a couple of after-ticks
    for d in (0.05, 0.11, 0.19):
        j = int((t1 + d) * SR)
        m = int(0.02 * SR)
        out[j:j + m] += tick(m) * 0.12


def whoosh(t0, t1, out):
    n = int((t1 - t0) * SR)
    x = rng.standard_normal(n)
    # sweep: split in blocks with rising then falling band
    y = np.zeros(n)
    B = 2048
    for b in range(0, n, B):
        p = b / n
        c = 300 + 2200 * np.sin(np.pi * p)
        y[b:b + B] = bp(x[b:b + B], c * 0.6, c * 1.6, 2)
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 0.8
    i = int(t0 * SR)
    out[i:i + n] += y * env * 0.18


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--out", required=True)
    a.add_argument("--dur", type=float, required=True)
    a.add_argument("--crack", action="append", default=[])
    a.add_argument("--whoosh", action="append", default=[])
    o = a.parse_args()
    out = np.zeros(int(o.dur * SR))
    for c in o.crack:
        t0, t1 = map(float, c.split(":"))
        crack(t0, t1, out)
    for w in o.whoosh:
        t0, t1 = map(float, w.split(":"))
        whoosh(t0, t1, out)
    out /= max(1e-9, np.abs(out).max())
    out *= 10 ** (-3 / 20)
    st = np.stack([out, np.roll(out, 12)], 1)  # tiny width
    sf.write(o.out, st, SR, subtype="PCM_24")


if __name__ == "__main__":
    main()
