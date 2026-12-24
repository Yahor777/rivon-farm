#!/usr/bin/env python3
"""Garden ambience bed for no-voice (Motion / Detail) videos: Moodist birds + wind in trees (Pixabay licence / CC0,
github.com/remvze/moodist, sparse clone) + soft synth whooshes on fast camera moves (sfx_wood.whoosh, owner-approved
09.12). Output is the sfx bed; then build_mix.py (silent --voice) adds the S1 signature and normalises to -14 LUFS.

usage: ambience_bed.py --moodist DIR --dur 16.5 --out bed.wav [--whoosh t0:t1 ...] [--seed 13]
       [--birds-db -20] [--wind-db -26] [--whoosh-db -18]
"""
import argparse, os, subprocess, sys
import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SR = 48000


def load(path, dur, offset, seed):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-ss", f"{offset:.2f}", "-i", path, "-t", f"{dur + 1:.2f}",
                          "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2)[: int(dur * SR)].astype(np.float64)
    if len(x) < int(dur * SR):
        x = np.pad(x, ((0, int(dur * SR) - len(x)), (0, 0)))
    return x / max(1e-9, np.sqrt(np.mean(x ** 2)))          # unit RMS, level set by dB below


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--moodist", required=True); a.add_argument("--dur", type=float, required=True); a.add_argument("--out", required=True)
    a.add_argument("--whoosh", action="append", default=[]); a.add_argument("--seed", type=int, default=13)
    a.add_argument("--birds-db", type=float, default=-20); a.add_argument("--wind-db", type=float, default=-26); a.add_argument("--whoosh-db", type=float, default=-18)
    a.add_argument("--crickets-db", type=float, default=None, help="evening: Moodist crickets (RVN-0010)"); a.add_argument("--no-birds", action="store_true")
    o = a.parse_args()
    rng = np.random.default_rng(o.seed)
    n = int(o.dur * SR)
    snd = os.path.join(o.moodist, "public", "sounds")
    birds = load(os.path.join(snd, "animals", "birds.mp3"), o.dur, rng.uniform(5, 40), o.seed)
    wind = load(os.path.join(snd, "nature", "wind-in-trees.mp3"), o.dur, rng.uniform(5, 30), o.seed)
    bed = (0 if o.no_birds else birds * 10 ** (o.birds_db / 20)) + wind * 10 ** (o.wind_db / 20)
    if o.crickets_db is not None:
        bed = bed + load(os.path.join(snd, "animals", "crickets.mp3"), o.dur, rng.uniform(3, 30), o.seed) * 10 ** (o.crickets_db / 20)
    import sfx_wood
    w = np.zeros(n)
    for spec in o.whoosh:
        t0, t1 = map(float, spec.split(":"))
        sfx_wood.whoosh(t0, t1, w)
    if np.abs(w).max() > 0:
        w = w / np.sqrt(np.mean(w[np.abs(w) > 1e-6] ** 2)) * 10 ** (o.whoosh_db / 20)
        bed += np.stack([w, np.roll(w, 18)], 1)
    fade = np.ones(n); k = int(0.35 * SR); fade[:k] = np.linspace(0, 1, k); fade[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
    bed *= fade[:, None]
    bed /= max(1.0, np.abs(bed).max() / 0.7)
    sf.write(o.out, bed.astype(np.float32), SR, subtype="PCM_24")
    print("bed", o.out, f"{o.dur:.2f}s")


if __name__ == "__main__":
    main()
