"""RVN-0007 voice track: v1_s1 at 0.20 s, v2_s2 right after the picture cut (f182), RMS-matched blocks; no stretching."""
import numpy as np, soundfile as sf
D = "/home/claude/v07/"
a, sr = sf.read(D + "v1_s1.wav"); b, _ = sf.read(D + "v2_s2.wav")
def trim(x, th=0.006):
    env = np.convolve(np.abs(x), np.ones(480) / 480, "same"); i = np.where(env > th)[0]; return x[max(0, i[0] - 960): i[-1] + 2400]
def vrms(x):
    f = x[: len(x) // 960 * 960].reshape(-1, 960); r = np.sqrt((f ** 2).mean(1)); return np.sqrt(np.mean(r[r > 0.02] ** 2))
a, b = trim(a), trim(b); b = b * vrms(a) / vrms(b)
s1 = 0.20; s2 = max(6.20, s1 + len(a) / sr + 0.30)
out = np.zeros(int(16.5 * sr)); out[int(s1 * sr):int(s1 * sr) + len(a)] += a; out[int(s2 * sr):int(s2 * sr) + len(b)] += b
sf.write(D + "voice_raw.wav", out, sr); print("v1 %.2f-%.2f v2 %.2f-%.2f" % (s1, s1 + len(a) / sr, s2, s2 + len(b) / sr))
