"""RVN-0004 voice track: v1_s1 at 0.35 s, v2_s3 (atempo 0.92, +0.30 s pause before «W cieniu») at 5.00 s; RMS-matched blocks."""
import numpy as np, soundfile as sf, subprocess, sys
D = "/home/claude/v04/"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", D + "v2_s3.wav", "-af", "atempo=0.92", D + "v2_s3_t92.wav"], check=True)
a, sr = sf.read(D + "v1_s1.wav"); b, sr2 = sf.read(D + "v2_s3_t92.wav"); assert sr == sr2
def trim(x, th=0.006):
    env = np.convolve(np.abs(x), np.ones(480) / 480, "same"); idx = np.where(env > th)[0]
    return x[max(0, idx[0] - 960): idx[-1] + 2400]
a, b = trim(a), trim(b)
# pause before the 2nd sentence of v2: quietest 10 ms in the gap between «3D.» and «W» (4.10-4.30 s raw -> /0.92)
lo, hi = int(4.10 / 0.92 * sr), int(4.32 / 0.92 * sr)
w = 480; e = [np.sqrt(np.mean(b[i:i + w] ** 2)) for i in range(lo, hi - w, 48)]
cut = lo + 48 * int(np.argmin(e)) + w // 2
z = np.where(np.diff(np.signbit(b[cut - 200:cut + 200])))[0]; cut = cut - 200 + (z[0] if len(z) else 200)
b = np.concatenate([b[:cut], np.zeros(int(0.30 * sr)), b[cut:]])
def vrms(x):
    f = x[: len(x) // 960 * 960].reshape(-1, 960); r = np.sqrt((f ** 2).mean(1)); return np.sqrt(np.mean(r[r > 0.02] ** 2))
b *= vrms(a) / vrms(b)
T = 16.0; out = np.zeros(int(T * sr))
s1, s2 = int(0.35 * sr), int(5.00 * sr)
out[s1:s1 + len(a)] += a; out[s2:s2 + len(b)] += b
sf.write(D + "voice_raw.wav", out, sr)
print("v1 %.2f-%.2f  v2 %.2f-%.2f  cut(v2) %.3f s" % (0.35, 0.35 + len(a) / sr, 5.0, 5.0 + len(b) / sr, cut / sr))
