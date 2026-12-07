"""RIVON sound signature candidates from CC0 Kenney Impact Sounds (kenney.nl, CC0 1.0).
Offline mix only (sample layering, pitch by resampling, synthetic room IR). Re-run: python3 make_signature.py"""
import numpy as np, subprocess, wave, os
SR = 48000; SFX = "/home/claude/rivon-farm/videos/weekly/sfx"
rng = np.random.default_rng(3)
def load(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{SFX}/{name}.ogg", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)
def pitch(x, semis):  # resample (changes length too, like tape)
    r = 2 ** (semis / 12); idx = np.arange(0, len(x) - 1, r); return np.interp(idx, np.arange(len(x)), x)
def room(x, t60=0.45, mix=0.18):
    n = int(SR * t60); ir = rng.standard_normal(n) * np.exp(-6.9 * np.arange(n) / n)
    ir = np.convolve(ir, np.ones(24) / 24, "same"); ir /= np.abs(ir).sum() ** 0.5 * 6
    dry = np.pad(x, (0, n)); wet = np.convolve(x, ir)[: len(dry)]; wet = np.pad(wet, (0, len(dry) - len(wet)))
    return dry * (1 - mix) + wet * mix
def place(parts, dur=1.2):
    out = np.zeros(int(SR * dur))
    for sig, t, g in parts:
        i = int(t * SR); s = sig[: len(out) - i] * g; out[i:i + len(s)] += s
    return out
def fade(x, ms=60):
    n = int(SR * ms / 1000); x[-n:] *= np.linspace(1, 0, n) ** 2; return x
def save(x, path):
    x = x / np.abs(x).max() * 0.7  # -3 dBFS peak
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
cands = {
 "S1_stal_i_drewno": [(load("impact_metal_light_002"), 0.02, 0.9), (pitch(load("impact_plank_medium_001"), -3), 0.05, 0.6)],
 "S2_dwa_tony": [(load("impact_wood_medium_002"), 0.02, 0.8), (load("impact_metal_light_000"), 0.16, 0.7)],
 "S3_gniazdo": [(load("impact_plate_light_001"), 0.02, 0.8), (pitch(load("impact_soft_heavy_002"), -2), 0.06, 0.9),
                (pitch(load("impact_metal_light_004"), 2), 0.07, 0.25)],
}
os.makedirs(".", exist_ok=True); allx = []
for name, parts in cands.items():
    x = fade(room(place(parts)), 120); save(x, f"{name}.wav"); allx += [x / np.abs(x).max() * 0.7, np.zeros(SR)]
save(np.concatenate(allx), "PREVIEW_all_three.wav")
print("ok")
