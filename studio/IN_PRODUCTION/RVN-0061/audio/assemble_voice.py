"""RVN-0061 voice track: v1_s2, v2_s2, v3_s2 at 0.30 / 4.45 / 10.00 s (stations 1-3), RMS-matched, no stretching."""
import numpy as np, soundfile as sf
D = "/home/claude/v61/"; T = 17.2
def trim(x, th=0.006):
    env = np.convolve(np.abs(x), np.ones(480) / 480, "same"); i = np.where(env > th)[0]; return x[max(0, i[0] - 960): i[-1] + 2400]
def vrms(x):
    f = x[: len(x) // 960 * 960].reshape(-1, 960); r = np.sqrt((f ** 2).mean(1)); return np.sqrt(np.mean(r[r > 0.02] ** 2))
ref = None; out = None
for n, t0 in (("v1_s2", 0.30), ("v2_s2", 4.45), ("v3_s2", 10.00)):
    x, sr = sf.read(D + n + ".wav"); x = trim(x); ref = ref or vrms(x); x = x * ref / vrms(x)
    if out is None: out = np.zeros(int(T * sr))
    i = int(t0 * sr); out[i:i + len(x)] += x; print(n, t0, round(t0 + len(x) / sr, 2))
sf.write(D + "voice_raw.wav", out, sr)
