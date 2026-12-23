#!/usr/bin/env python3
"""RVN-0016 foley (no voice, no music): garden ambience (Moodist, Pixabay/CC0) + synthesised friction for the parts
sliding in the air (Trojak 3D onto the beam ends, end beams into the sockets) + soft whooshes on the join and the drop
+ Kenney CC0 impacts on every real contact: halves meet, frame seats on the posts, hangers seat, rafter wave, screws.
Frames = X16_T in SCENES/akademia_wood/xmas_shots.py. Writes two stems for mix_stems.py: <out>_bed.wav, <out>_hit.wav.

usage: foley_x16.py --moodist DIR --sfx videos/weekly/sfx --out bed.wav [--dur 15.0]
"""
import argparse, os, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR, FPS = 48000, 30
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ambience_bed import load as load_loop
import sfx_wood

T = dict(troj=(-25, 60), ends=(55, 115), join=(105, 170), drop=(165, 235), troj_scr=(236, 262),
         mocow=(228, 285), side_scr=(286, 310), raft0=282, raft_dur=58, raft_step=2.0, up_scr=(360, 384))


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)


def load_ogg(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    return x / (np.abs(x).max() + 1e-9)


def smooth_v(t, a, b):
    """speed envelope of a smoothstep move a..b (frames) -> 0..1"""
    u = np.clip((t * FPS - a) / (b - a), 0, 1)
    return (6 * u * (1 - u)) / 1.5


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--moodist", required=True); a.add_argument("--sfx", required=True); a.add_argument("--out", required=True)
    a.add_argument("--dur", type=float, default=15.0)
    a.add_argument("--slide-db", type=float, default=-31.0); a.add_argument("--whoosh-db", type=float, default=-24.0)
    a.add_argument("--amb-plr", type=float, default=9.0)
    o = a.parse_args()
    rng = np.random.default_rng(16)
    n = int(o.dur * SR); t = np.arange(n) / SR
    snd = os.path.join(o.moodist, "public", "sounds")
    seat = T["drop"][1] / FPS
    birds = load_loop(os.path.join(snd, "animals", "birds.mp3"), o.dur, 31.0, 0) * 10 ** (-25 / 20)
    dip = np.clip(1 - np.abs(t - seat) / 0.6, 0, 1); dip = 0.5 - 0.5 * np.cos(np.pi * np.clip(dip * 2.4, 0, 1))
    birds *= (1 - (1 - 10 ** (-14 / 20)) * dip)[:, None]
    bed = birds + load_loop(os.path.join(snd, "nature", "wind-in-trees.mp3"), o.dur, 7.0, 0) * 10 ** (-30 / 20)
    # friction: steel sleeve over planed wood (Trojak), then wood into the steel socket (end beams)
    noise = rng.standard_normal(n)
    v1 = smooth_v(t, *T["troj"]); v2 = smooth_v(t, *T["ends"])
    grain = 1 + 0.35 * np.sin(2 * np.pi * 9 * t + 1.3)
    s1 = (bp(noise, 900, 4200) * 0.55 + bp(noise, 250, 700) * 0.35) * v1 * grain
    s2 = (bp(noise, 180, 1400) * 0.9) * v2 * grain
    sl = s1 + s2
    sl = sl / (np.sqrt(np.mean(sl[(v1 + v2) > 0.3] ** 2)) + 1e-9) * 10 ** (o.slide_db / 20)
    bed += np.stack([sl, np.roll(sl, 14)], 1)
    w = np.zeros(n)
    for f0, f1 in (T["join"], T["drop"], (T["raft0"], T["raft0"] + T["raft_dur"] + 20)):
        sfx_wood.whoosh(f0 / FPS, f1 / FPS, w)
    w = w / (np.sqrt(np.mean(w[np.abs(w) > 1e-6] ** 2)) + 1e-9) * 10 ** (o.whoosh_db / 20)
    bed += np.stack([w, np.roll(w, 18)], 1)
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    bed = sosfilt(butter(2, 35, "high", fs=SR, output="sos"), bed, axis=0)
    hush = np.clip(1 - np.abs(t - (seat - 0.16)) / 0.30, 0, 1); hush = 0.5 - 0.5 * np.cos(np.pi * np.clip(hush * 1.8, 0, 1))
    bed *= (1 - (1 - 10 ** (-6 / 20)) * hush)[:, None]
    env = maximum_filter1d(np.abs(bed).max(1), int(0.006 * SR))
    thr = np.sqrt(np.mean(bed[int(1 * SR):] ** 2)) * 10 ** (o.amb_plr / 20)
    g = np.minimum(1.0, thr / (env + 1e-12)); g = -maximum_filter1d(-g, int(0.012 * SR)); g = uniform_filter1d(g, int(0.010 * SR))
    bed *= g[:, None]
    # impacts
    S = lambda nm: load_ogg(os.path.join(o.sfx, nm + ".ogg"))
    lp = lambda x, f: sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)
    hpf = lambda x, f: sosfilt(butter(2, f, "high", fs=SR, output="sos"), x)
    hit = np.zeros((n, 2))

    def put(x, frame, db, pan=0.0):
        i = int(frame / FPS * SR)
        if i >= n:
            return
        L = min(len(x), n - i); g_ = 10 ** (db / 20)
        hit[i:i + L, 0] += x[:L] * g_ * (1 - max(0, pan)); hit[i:i + L, 1] += x[:L] * g_ * (1 + min(0, pan))

    def attack(x, db_=-4.0):          # 1-4 kHz attack of the impact (first 60 ms): reads on a phone speaker
        ck = bp(x, 1000, 4000); kk = int(0.06 * SR); ck[kk:] = 0; ck[:kk] *= np.linspace(1, 0, kk) ** 1.5
        return ck / (np.abs(ck).max() + 1e-9) * 10 ** (db_ / 20)

    # Trojak arrives on the beam ends (4 soft steel taps, slightly spread), end beams bottom out in the sockets
    for k, fr in enumerate((T["troj"][1] - 3, T["troj"][1] - 1, T["troj"][1], T["troj"][1] + 2)):
        put(hpf(S("impact_plate_light_00%d" % (k % 4)), 300), fr, -20, pan=(-0.3, 0.3, -0.15, 0.15)[k])
    put(lp(S("impact_wood_medium_002"), 3000), T["ends"][1] - 1, -14)
    # halves meet
    w1 = hpf(lp(S("impact_wood_heavy_002"), 2600), 110); put(w1, T["join"][1] - 1, -9); put(attack(w1, -10), T["join"][1] - 1, 0)
    # the whole frame seats on the four posts: THE hit
    w2 = hpf(lp(S("impact_wood_heavy_001"), 2500), 110)
    put(w2, T["drop"][1] - 1, -2.5); put(attack(w2, -4), T["drop"][1] - 1, 0)
    mh = S("impact_metal_heavy_002")[: int(0.3 * SR)]; put(mh * np.linspace(1, 0, len(mh)), T["drop"][1] - 1, -20)
    # screws into Trojak
    a_, b_ = T["troj_scr"]
    for k in range(10):
        put(hpf(S("impact_metal_light_00%d" % (k % 5)), 600), a_ + 8 + k * (b_ - a_ - 8) / 9, -24 + rng.uniform(-2, 1), pan=rng.uniform(-0.4, 0.4))
    # 22 hangers seat together (a short cluster of plate taps)
    for k in range(6):
        put(hpf(S("impact_plate_light_00%d" % (k % 5)), 300), T["mocow"][1] - 2 + k * 0.7, -15 - k, pan=rng.uniform(-0.5, 0.5))
    a_, b_ = T["side_scr"]
    for k in range(12):
        put(hpf(S("impact_metal_light_00%d" % (k % 5)), 600), a_ + 8 + k * (b_ - a_ - 8) / 11, -26 + rng.uniform(-2, 1), pan=rng.uniform(-0.4, 0.4))
    # rafter wave: 11 wooden knocks into the hangers, panned left->right
    for i in range(11):
        fr = T["raft0"] + T["raft_step"] * i + T["raft_dur"] - 1
        x = hpf(lp(S("impact_wood_medium_00%d" % (i % 5)), 3200), 120)
        put(x, fr, -12 + 0.25 * i, pan=-0.6 + 0.12 * i)
    put(attack(x, -12), T["raft0"] + T["raft_step"] * 10 + T["raft_dur"] - 1, 0)
    a_, b_ = T["up_scr"]
    for k in range(12):
        put(hpf(S("impact_metal_light_00%d" % (k % 5)), 600), a_ + 8 + k * (b_ - a_ - 8) / 11, -27 + rng.uniform(-2, 1), pan=rng.uniform(-0.4, 0.4))
    fade = np.ones(n); k = int(0.25 * SR); fade[:k] = np.linspace(0, 1, k); fade[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
    bed *= fade[:, None]
    sc = max(np.abs(bed).max(), np.abs(hit).max()) / 0.8
    sf.write(o.out.replace(".wav", "_bed.wav"), (bed / sc).astype(np.float32), SR, subtype="PCM_24")
    sf.write(o.out.replace(".wav", "_hit.wav"), (hit / sc).astype(np.float32), SR, subtype="PCM_24")
    print("foley x16", o.out, f"seat at {seat:.2f}s")


if __name__ == "__main__":
    main()
