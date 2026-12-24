#!/usr/bin/env python3
"""RVN-0006 foley «Pergola od zera» (no voice, no music, timelapse): garden ambience (Moodist, Pixabay/CC0) + Kenney CC0
impacts on every real contact - 4 Stopa land on the footings, anchor screws, 4 posts drop into the Stopa, Trojak 3D slide
onto the beams, end beams into the sockets, halves meet, the frame seats on the posts (THE hit), screws, 22 hangers seat,
11 rafters wave, screws, garden chairs + table settle. Synthesised friction for the slides, soft whooshes on the join,
the drop and the rafter wave. Frames = X06_T / X06_FURN in SCENES/akademia_wood/xmas_shots.py.
Writes two stems for mix_stems.py: <out>_bed.wav, <out>_hit.wav.

usage: foley_x06.py --moodist DIR --sfx videos/weekly/sfx --out bed.wav [--dur 15.0]
"""
import argparse, os, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR, FPS = 48000, 30
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ambience_bed import load as load_loop
import sfx_wood

T = dict(stopa0=-2, stopa_step=6, stopa_dur=12, anch=(18, 38), post0=36, post_step=9, post_dur=16, post_scr=(80, 96),
         troj=(98, 128), ends=(124, 152), join=(148, 176), drop=(172, 204), troj_scr=(205, 226),
         mocow0=218, mocow_step=1.6, mocow_dur=14, side_scr=(262, 286), raft0=282, raft_step=5.0, raft_dur=18,
         up_scr=(346, 372), furn=(382, 387, 391))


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
    a.add_argument("--slide-db", type=float, default=-31.0); a.add_argument("--whoosh-db", type=float, default=-21.0)
    a.add_argument("--amb-plr", type=float, default=9.0)
    o = a.parse_args()
    rng = np.random.default_rng(6)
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
    for f0, f1 in ((T["troj"][0] - 8, T["troj"][0] + 8), T["join"], T["drop"], (T["raft0"], T["raft0"] + T["raft_step"] * 10 + T["raft_dur"])):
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
        if i >= n or i < 0:
            return
        L = min(len(x), n - i); g_ = 10 ** (db / 20)
        hit[i:i + L, 0] += x[:L] * g_ * (1 - max(0, pan)); hit[i:i + L, 1] += x[:L] * g_ * (1 + min(0, pan))

    def attack(x, db_=-4.0):          # 1-4 kHz attack of the impact (first 60 ms): reads on a phone speaker
        ck = bp(x, 1000, 4000); kk = int(0.06 * SR); ck[kk:] = 0; ck[:kk] *= np.linspace(1, 0, kk) ** 1.5
        return ck / (np.abs(ck).max() + 1e-9) * 10 ** (db_ / 20)

    # 4 Stopa land on the concrete footings (steel on concrete: dull metal knock), the first one is the hook
    for k in range(4):
        fr = T["stopa0"] + T["stopa_step"] * k + T["stopa_dur"] - 1
        x = hpf(lp(S("impact_metal_medium_00%d" % (k % 5)), 5000), 150)
        put(x, fr, -8 - 1.5 * k - (6 if k in (1, 3) else 0), pan=(-0.2, 0.25, 0.1, -0.1)[k])      # C2/C4 land off-frame: -6 dB
        if k == 0:
            put(attack(x, -9), fr, 0)
    a_, b_ = T["anch"]
    for k in range(8):
        put(hpf(S("impact_metal_light_00%d" % (k % 5)), 600), a_ + 4 + k * (b_ - a_ - 4) / 7, -22 + rng.uniform(-2, 1), pan=rng.uniform(-0.4, 0.4))
    # 4 posts drop into the Stopa sockets (wood into steel)
    for k in range(4):
        fr = T["post0"] + T["post_step"] * k + T["post_dur"] - 1
        x = hpf(lp(S("impact_wood_heavy_00%d" % ((k + 2) % 5)), 2800), 110)
        put(x, fr, -7 - k - (6 if k == 1 else 0), pan=(-0.25, 0.25, 0.15, -0.15)[k])      # post C2 lands off-frame: -6 dB
        put(hpf(S("impact_plate_light_00%d" % (k % 5)), 400), fr, -16 - k, pan=(-0.25, 0.25, 0.15, -0.15)[k])
    # Stopa side screws into the posts (after the posts are seated)
    a_, b_ = T["post_scr"]
    for k in range(8):
        put(hpf(S("impact_metal_light_00%d" % ((k + 2) % 5)), 600), a_ + 4 + k * (b_ - a_ - 4) / 7, -22 + rng.uniform(-2, 1), pan=rng.uniform(-0.4, 0.4))
    # Trojak arrives on the beam ends, end beams bottom out in the sockets
    for k, fr in enumerate((T["troj"][1] - 3, T["troj"][1] - 1, T["troj"][1], T["troj"][1] + 2)):
        put(hpf(S("impact_plate_light_00%d" % (k % 4)), 300), fr, -13, pan=(-0.3, 0.3, -0.15, 0.15)[k])
    put(lp(S("impact_wood_medium_002"), 3000), T["ends"][1] - 1, -12)
    # halves meet
    w1 = hpf(lp(S("impact_wood_heavy_002"), 2600), 110); put(w1, T["join"][1] - 1, -8); put(attack(w1, -10), T["join"][1] - 1, 0)
    # the whole frame seats on the four posts: THE hit
    w2 = hpf(lp(S("impact_wood_heavy_001"), 2500), 110)
    put(w2, T["drop"][1] - 1, -2.5); put(attack(w2, -4), T["drop"][1] - 1, 0)
    mh = S("impact_metal_heavy_002")[: int(0.3 * SR)]; put(mh * np.linspace(1, 0, len(mh)), T["drop"][1] - 1, -20)
    a_, b_ = T["troj_scr"]
    for k in range(10):
        put(hpf(S("impact_metal_light_00%d" % (k % 5)), 600), a_ + 6 + k * (b_ - a_ - 6) / 9, -24 + rng.uniform(-2, 1), pan=rng.uniform(-0.4, 0.4))
    # 22 hangers seat one after another (a quick ripple of plate taps)
    for k in range(22):
        fr = T["mocow0"] + T["mocow_step"] * k + T["mocow_dur"] - 1
        put(hpf(S("impact_plate_light_00%d" % (k % 5)), 300), fr, -11 - 0.15 * k + rng.uniform(-1.5, 0.5), pan=(-0.5 if k % 2 == 0 else 0.5) * (0.4 + 0.6 * k / 21))
    a_, b_ = T["side_scr"]
    for k in range(12):
        put(hpf(S("impact_metal_light_00%d" % (k % 5)), 600), a_ + 6 + k * (b_ - a_ - 6) / 11, -26 + rng.uniform(-2, 1), pan=rng.uniform(-0.4, 0.4))
    # rafter wave: 11 wooden knocks into the hangers, panned left->right
    for i in range(11):
        fr = T["raft0"] + T["raft_step"] * i + T["raft_dur"] - 1
        x = hpf(lp(S("impact_wood_medium_00%d" % (i % 5)), 3200), 120)
        put(x, fr, -8.5 - 0.3 * i, pan=0.12 * (1 if i % 2 else -1))      # control r2: cutaway looks along the pergola - the wave recedes (quieter, centred); f204 stays the loudest hit
    put(attack(x, -12), T["raft0"] + T["raft_step"] * 10 + T["raft_dur"] - 1, 0)
    a_, b_ = T["up_scr"]
    for k in range(12):
        put(hpf(S("impact_metal_light_00%d" % (k % 5)), 600), a_ + 6 + k * (b_ - a_ - 6) / 11, -27 + rng.uniform(-2, 1), pan=rng.uniform(-0.4, 0.4))
    # garden chairs + table settle on the lawn (soft wooden thuds on grass)
    for k, fr in enumerate(T["furn"]):
        put(hpf(lp(S("impact_plank_medium_00%d" % (k + 1)), 2200), 100), fr - 1, -12 - k, pan=(0.1, 0.3, 0.2)[k])
    fade = np.ones(n); k = int(0.25 * SR); fade[:k] = np.linspace(0, 1, k); fade[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
    bed *= fade[:, None]
    sc = max(np.abs(bed).max(), np.abs(hit).max()) / 0.8
    sf.write(o.out.replace(".wav", "_bed.wav"), (bed / sc).astype(np.float32), SR, subtype="PCM_24")
    sf.write(o.out.replace(".wav", "_hit.wav"), (hit / sc).astype(np.float32), SR, subtype="PCM_24")
    print("foley x06", o.out, f"seat at {seat:.2f}s")


if __name__ == "__main__":
    main()
