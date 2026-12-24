#!/usr/bin/env python3
"""RVN-0002 foley «Słup, dwie belki, Trojak 3D» (no voice, no music): winter garden ambience (Moodist: wind in bare trees,
distant crows, a few birds) + Kenney CC0 impacts on every real contact at corner C1 - steel sleeve sliding over planed wood
(Trojak onto the long beam, macro), a soft steel seat; the end beam sliding into the second sleeve and butting against the
long beam's inner face (wood on wood); the frame coming down, the post top entering the lower sleeve (THE hit).
The other three corners do the same off-frame: quieter. Frames = X02_T in SCENES/akademia_wood/xmas_shots.py.
Writes two stems for mix_stems.py: <out>_bed.wav, <out>_hit.wav.

usage: foley_x02.py --moodist DIR --sfx videos/weekly/sfx --out bed.wav [--dur 15.0]
"""
import argparse, os, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR, FPS = 48000, 30
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ambience_bed import load as load_loop
from foley_x06 import bp, load_ogg, smooth_v
import sfx_wood

T = dict(troj=(-15, 60), join=(64, 146), drop=(176, 250), cuts=(76, 166, 271))     # = X02_T in xmas_shots.py (pre-final r1)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--moodist", required=True); a.add_argument("--sfx", required=True); a.add_argument("--out", required=True)
    a.add_argument("--dur", type=float, default=15.0)
    a.add_argument("--slide-db", type=float, default=-27.0); a.add_argument("--whoosh-db", type=float, default=-22.0)
    a.add_argument("--amb-plr", type=float, default=9.0)
    o = a.parse_args()
    rng = np.random.default_rng(2)
    n = int(o.dur * SR); t = np.arange(n) / SR
    snd = os.path.join(o.moodist, "public", "sounds")
    seat = T["drop"][1] / FPS
    bed = load_loop(os.path.join(snd, "nature", "wind-in-trees.mp3"), o.dur, 3.0, 0) * 10 ** (-24 / 20)
    bed += load_loop(os.path.join(snd, "nature", "wind.mp3"), o.dur, 11.0, 0) * 10 ** (-34 / 20)
    bed += load_loop(os.path.join(snd, "animals", "crows.mp3"), o.dur, 4.0, 0) * 10 ** (-36 / 20)
    birds = load_loop(os.path.join(snd, "animals", "birds.mp3"), o.dur, 47.0, 0) * 10 ** (-33 / 20)
    dip = np.clip(1 - np.abs(t - seat) / 0.6, 0, 1); dip = 0.5 - 0.5 * np.cos(np.pi * np.clip(dip * 2.4, 0, 1))
    bed += birds * (1 - (1 - 10 ** (-14 / 20)) * dip)[:, None]
    # friction: steel sleeve over planed wood (Trojak, macro: close and clear), wood into the steel socket (end beam)
    noise = rng.standard_normal(n)
    v1 = smooth_v(t, *T["troj"]); v2 = smooth_v(t, *T["join"])
    grain = 1 + 0.35 * np.sin(2 * np.pi * 9 * t + 1.3) + 0.15 * np.sin(2 * np.pi * 23 * t)
    s1 = (bp(noise, 900, 4200) * 0.55 + bp(noise, 250, 700) * 0.35) * v1 * grain
    s2 = (bp(noise, 180, 1400) * 0.9) * v2 * grain
    sl = s1 + s2
    sl = sl / (np.sqrt(np.mean(sl[(v1 + v2) > 0.3] ** 2)) + 1e-9) * 10 ** (o.slide_db / 20)
    bed += np.stack([sl, np.roll(sl, 14)], 1)
    w = np.zeros(n)
    sfx_wood.whoosh(T["drop"][0] / FPS, (T["drop"][1] - 4) / FPS, w)
    sfx_wood.whoosh((T["cuts"][2] + 2) / FPS, (T["cuts"][2] + 70) / FPS, w)       # the pull-back starts
    w = w / (np.sqrt(np.mean(w[np.abs(w) > 1e-6] ** 2)) + 1e-9) * 10 ** (o.whoosh_db / 20)
    bed += np.stack([w, np.roll(w, 18)], 1)
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    bed = sosfilt(butter(2, 35, "high", fs=SR, output="sos"), bed, axis=0)
    hush = np.clip(1 - np.abs(t - (seat - 0.16)) / 0.30, 0, 1); hush = 0.5 - 0.5 * np.cos(np.pi * np.clip(hush * 1.8, 0, 1))
    bed *= (1 - (1 - 10 ** (-10 / 20)) * hush)[:, None]                 # final QA r1 D1: deeper hush before THE hit (-6 -> -10 dB)
    tb = (T["join"][1] - 1) / FPS                                        # and a -5 dB dip (0.25 s) under the end-beam butt hit
    h2 = np.clip(1 - np.abs(t - (tb - 0.04)) / 0.25, 0, 1); h2 = 0.5 - 0.5 * np.cos(np.pi * np.clip(h2 * 1.8, 0, 1))
    bed *= (1 - (1 - 10 ** (-5 / 20)) * h2)[:, None]
    env = maximum_filter1d(np.abs(bed).max(1), int(0.006 * SR))
    thr = np.sqrt(np.mean(bed[int(1 * SR):] ** 2)) * 10 ** (o.amb_plr / 20)
    g = np.minimum(1.0, thr / (env + 1e-12)); g = -maximum_filter1d(-g, int(0.012 * SR)); g = uniform_filter1d(g, int(0.010 * SR))
    bed *= g[:, None]
    S = lambda nm: load_ogg(os.path.join(o.sfx, nm + ".ogg"))
    lp = lambda x, f: sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)
    hpf = lambda x, f: sosfilt(butter(2, f, "high", fs=SR, output="sos"), x)
    hit = np.zeros((n, 2))

    def put(x, frame, db, pan=0.0):
        i = int(frame / FPS * SR)
        if i >= n or i < 0:
            return
        L = min(len(x), n - i); g_ = 10 ** (db / 20)
        hit[i:i + L, 0] += x[:L] * g_ * (1 - max(0, pan)); hit[i:i + L, 1] += x[:L] * g_ * (1 + min(0, pan))

    def attack(x, db_=-4.0):
        ck = bp(x, 1000, 4000); kk = int(0.06 * SR); ck[kk:] = 0; ck[:kk] *= np.linspace(1, 0, kk) ** 1.5
        return ck / (np.abs(ck).max() + 1e-9) * 10 ** (db_ / 20)

    # Trojak C1 seats on the beam end (macro, soft steel «tuk»), C2-C4 off-frame a frame or two later, quieter
    f0 = T["troj"][1] - 1
    x = hpf(lp(S("impact_metal_medium_001"), 5000), 180); put(x, f0, -7); put(attack(x, -10), f0, 0)
    put(hpf(lp(S("impact_wood_medium_001"), 2600), 120), f0, -14)
    put(hpf(S("impact_plate_light_000"), 300), f0 + 1, -22, pan=-0.3)          # Trojak C4 seats off-frame (control r1 K5)
    # end beam A butts against the long beam's inner face inside the C1 sleeve (wood on wood), the R half meets
    w1 = hpf(lp(S("impact_wood_heavy_002"), 2600), 110); put(w1, T["join"][1] - 1, -2); put(attack(w1, -6), T["join"][1] - 1, 0)      # final QA r1 D1: the butt hit reads over the bed
    put(hpf(S("impact_plate_light_003"), 400), T["join"][1], -15)
    # the frame comes down: post top into the lower sleeve - THE hit (wood + a short steel ring), 3 corners off-frame
    w2 = hpf(lp(S("impact_wood_heavy_001"), 2500), 100)
    put(w2, T["drop"][1] - 1, -2.0); put(attack(w2, -4), T["drop"][1] - 1, 0)
    mh = S("impact_metal_heavy_002")[: int(0.35 * SR)]; put(mh * np.linspace(1, 0, len(mh)), T["drop"][1] - 1, -17)
    for k, d in enumerate((1, 1, 2)):
        put(hpf(lp(S("impact_wood_heavy_00%d" % ((k + 3) % 5)), 2200), 110), T["drop"][1] - 1 + d, -16, pan=(0.35, -0.3, 0.2)[k])
    fade = np.ones(n); k = int(0.12 * SR); fade[:k] = np.linspace(0, 1, k); fade[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
    bed *= fade[:, None]
    sc = max(np.abs(bed).max(), np.abs(hit).max()) / 0.8
    sf.write(o.out.replace(".wav", "_bed.wav"), (bed / sc).astype(np.float32), SR, subtype="PCM_24")
    sf.write(o.out.replace(".wav", "_hit.wav"), (hit / sc).astype(np.float32), SR, subtype="PCM_24")
    print("foley x02", o.out, f"seat at {seat:.2f}s")


if __name__ == "__main__":
    main()
