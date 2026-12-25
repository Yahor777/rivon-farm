#!/usr/bin/env python3
"""RVN-0012 foley «Części na trawie, pergola w jednym ujęciu» (no voice, no music, one-shot): lakeside ambience (Moodist birds,
wind in pines, very soft lapping waves) + Kenney CC0 impacts on every real contact - 4 Stopa land on the footings, anchor
screws, 4 posts drop into the Stopa, Trojak 3D slide onto the beam ends, end beams into the sockets, halves meet, the frame
seats on the posts (THE hit), screws, 22 hangers seat, 11 rafters wave, screws. Synthesised friction for the slides, soft
whooshes for the flights. Frames = X12_T in SCENES/akademia_wood/xmas_shots.py (landing = flight end + drop).
Writes two stems for mix_stems.py: <out>_bed.wav, <out>_hit.wav.

usage: foley_x12.py --moodist DIR --sfx videos/weekly/sfx --out bed.wav [--dur 15.0]
"""
import argparse, os, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR, FPS = 48000, 30
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ambience_bed import load as load_loop
import sfx_wood

# X12 event frames (computed from X12_T: landing = start + flight + settle/drop)
T = dict(stopa_land=[38 + 9 * k for k in range(4)], anch=(52, 80), post_land=[78 + 11 * k for k in range(4)], post_scr=(118, 136),
         post_fly=(30, 111), frame_fly=(92, 164), troj=(166, 184), ends=(180, 198), join=(196, 216), drop=(214, 236), troj_scr=(236, 256),
         mocow_land=[234 + 1.7 * n + 34 for n in range(22)], mocow_fly=(234, 304), side_scr=(300, 322),
         raft_land=[328 + 6 * i for i in range(11)], raft_fly=(288, 388), up_scr=(370, 396))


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
    birds = load_loop(os.path.join(snd, "animals", "birds.mp3"), o.dur, 47.0, 0) * 10 ** (-26 / 20)
    dip = np.clip(1 - np.abs(t - seat) / 0.6, 0, 1); dip = 0.5 - 0.5 * np.cos(np.pi * np.clip(dip * 2.4, 0, 1))
    birds *= (1 - (1 - 10 ** (-14 / 20)) * dip)[:, None]
    bed = birds + load_loop(os.path.join(snd, "nature", "wind-in-trees.mp3"), o.dur, 19.0, 0) * 10 ** (-30 / 20)
    lap = load_loop(os.path.join(snd, "nature", "waves.mp3"), o.dur, 12.0, 0)
    bed += sosfilt(butter(2, 900, "low", fs=SR, output="sos"), lap, axis=0) * 10 ** (-33 / 20)        # calm lake: lapping, no surf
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
    for f0, f1 in ((0, 34), (T["post_fly"][0], T["post_fly"][0] + 40), (T["frame_fly"][0], T["frame_fly"][0] + 44), T["join"], T["drop"], (T["mocow_fly"][0], T["mocow_fly"][0] + 40), (T["raft_fly"][0], T["raft_fly"][0] + 60)):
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

    # 4 Stopa land on the concrete footings (steel on concrete: dull metal knock)
    for k, fr in enumerate(T["stopa_land"]):
        x = hpf(lp(S("impact_metal_medium_00%d" % (k % 5)), 5000), 150)
        put(x, fr - 1, -5 - 1.2 * k, pan=(-0.1, 0.35, 0.25, -0.2)[k])
        if k == 0:
            put(attack(x, -10), fr - 1, 0)
    a_, b_ = T["anch"]
    for k in range(8):
        put(hpf(S("impact_metal_light_00%d" % (k % 5)), 600), a_ + 4 + k * (b_ - a_ - 4) / 7, -23 + rng.uniform(-2, 1), pan=rng.uniform(-0.4, 0.4))
    # 4 posts drop into the Stopa sockets (wood into steel), order C1, C4, C2, C3
    for k, fr in enumerate(T["post_land"]):
        x = hpf(lp(S("impact_wood_heavy_00%d" % ((k + 2) % 5)), 2800), 110)
        put(x, fr - 1, -7 - k, pan=(-0.2, -0.1, 0.3, 0.2)[k])
        put(hpf(S("impact_plate_light_00%d" % (k % 5)), 400), fr - 1, -16 - k, pan=(-0.2, -0.1, 0.3, 0.2)[k])
    a_, b_ = T["post_scr"]
    for k in range(8):
        put(hpf(S("impact_metal_light_00%d" % ((k + 2) % 5)), 600), a_ + 4 + k * (b_ - a_ - 4) / 7, -23 + rng.uniform(-2, 1), pan=rng.uniform(-0.4, 0.4))
    # Trojak bottom out on the beam ends, end beams in the sockets
    for k, fr in enumerate((T["troj"][1] - 3, T["troj"][1] - 1, T["troj"][1], T["troj"][1] + 2)):
        put(hpf(S("impact_plate_light_00%d" % (k % 4)), 300), fr, -13, pan=(-0.3, 0.3, -0.15, 0.15)[k])
    put(lp(S("impact_wood_medium_002"), 3000), T["ends"][1] - 1, -12)
    w1 = hpf(lp(S("impact_wood_heavy_002"), 2600), 110); put(w1, T["join"][1] - 1, -8); put(attack(w1, -10), T["join"][1] - 1, 0)
    w2 = hpf(lp(S("impact_wood_heavy_001"), 2500), 110)                  # the whole frame seats on the four posts: THE hit
    put(w2, T["drop"][1] - 1, -2.5); put(attack(w2, -4), T["drop"][1] - 1, 0)
    mh = S("impact_metal_heavy_002")[: int(0.3 * SR)]; put(mh * np.linspace(1, 0, len(mh)), T["drop"][1] - 1, -20)
    a_, b_ = T["troj_scr"]
    for k in range(10):
        put(hpf(S("impact_metal_light_00%d" % (k % 5)), 600), a_ + 6 + k * (b_ - a_ - 6) / 9, -24 + rng.uniform(-2, 1), pan=rng.uniform(-0.4, 0.4))
    for k, fr in enumerate(T["mocow_land"]):                             # 22 hangers seat one after another
        put(hpf(S("impact_plate_light_00%d" % (k % 5)), 300), fr - 1, -6.5 - 0.15 * k + rng.uniform(-1.5, 0.5), pan=(-0.45 if k % 2 == 0 else 0.45) * (0.4 + 0.6 * k / 21))
    a_, b_ = T["side_scr"]
    for k in range(12):
        put(hpf(S("impact_metal_light_00%d" % (k % 5)), 600), a_ + 6 + k * (b_ - a_ - 6) / 11, -26 + rng.uniform(-2, 1), pan=rng.uniform(-0.4, 0.4))
    for i, fr in enumerate(T["raft_land"]):                              # rafter wave into the hangers
        x = hpf(lp(S("impact_wood_medium_00%d" % (i % 5)), 3200), 120)
        put(x, fr - 1, -6.5 - 0.25 * i, pan=-0.3 + 0.6 * i / 10)
    put(attack(x, -12), T["raft_land"][-1] - 1, 0)
    a_, b_ = T["up_scr"]
    for k in range(12):
        put(hpf(S("impact_metal_light_00%d" % (k % 5)), 600), a_ + 6 + k * (b_ - a_ - 6) / 11, -27 + rng.uniform(-2, 1), pan=rng.uniform(-0.4, 0.4))
    # pre-final r1 P1-1: the bed must not mask the contacts - shelf -4 dB above 8 kHz, -4.5 dB duck around every landing
    bed = bed - (1 - 10 ** (-4 / 20)) * sosfilt(butter(2, 8000, "high", fs=SR, output="sos"), bed, axis=0)
    ev = (list(T["stopa_land"]) + list(T["post_land"]) + [T["troj"][1], T["ends"][1], T["join"][1], T["drop"][1]]
          + list(T["mocow_land"]) + list(T["raft_land"]))
    duck = np.ones(n)
    for fr in ev:
        c = (fr - 1) / FPS; w_ = np.clip(1 - np.maximum(0, np.abs(t - (c + 0.045)) - 0.06) / 0.05, 0, 1)
        duck = np.minimum(duck, 1 - (1 - 10 ** (-4.5 / 20)) * (0.5 - 0.5 * np.cos(np.pi * w_)))
    bed *= duck[:, None]
    fade = np.ones(n); k = int(0.25 * SR); fade[:k] = np.linspace(0, 1, k); fade[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
    bed *= fade[:, None]
    pkh = np.abs(hit).max() + 1e-12                                       # P1-1: soft saturation (drive 6; r2 asked to try 3-4: prominence dropped 3 dB at the same loudness, kept 6) - the contacts carry loudness, not only peaks
    hit = np.tanh(6.0 * hit / pkh) / np.tanh(6.0) * pkh
    sc = max(np.abs(bed).max(), np.abs(hit).max()) / 0.8
    sf.write(o.out.replace(".wav", "_bed.wav"), (bed / sc).astype(np.float32), SR, subtype="PCM_24")
    sf.write(o.out.replace(".wav", "_hit.wav"), (hit / sc).astype(np.float32), SR, subtype="PCM_24")
    print("foley x12", o.out, f"seat at {seat:.2f}s")


if __name__ == "__main__":
    main()
