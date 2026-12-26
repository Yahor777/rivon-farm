"""RVN-0020 voice track (16.0 s): v1 = A_s2 head (until the pause 2.86-3.32 s) @0.30 s; v2 = A_s2 tail @4.50 s
(cards «Belki trzyma Trojak 3D,» / «a krokwie Mocowanie belek 2.»); v3 = B_s2 tail after the pause 2.96-3.43 s @9.60 s.
Cuts at the middle of the silent runs (envelope < 0.006). RMS-matched, static gain to -16 LUFS (no dynamic loudnorm)."""
import numpy as np, soundfile as sf, subprocess, re
D = "/home/claude/rivon-farm/studio/IN_PRODUCTION/RVN-0020/voice/"; O = "/home/claude/v20/"
a, sr = sf.read(D + "A_s2.wav"); b, _ = sf.read(D + "B_s2.wav")
m1 = int(3.09 * sr); m2 = int(3.195 * sr)
v1, v2, v3 = a[:m1], a[m1:], b[m2:]
def trim(x, th=0.006):
    e = np.convolve(np.abs(x), np.ones(480) / 480, "same"); i = np.where(e > th)[0]; return x[max(0, i[0] - 960): i[-1] + 2400]
def vrms(x):
    f = x[: len(x) // 960 * 960].reshape(-1, 960); r = np.sqrt((f ** 2).mean(1)); return np.sqrt(np.mean(r[r > 0.02] ** 2))
v1, v2, v3 = trim(v1), trim(v2), trim(v3); v3 = v3 * vrms(v1) / vrms(v3)
fi = int(0.008 * sr)
for v in (v1, v2, v3): v[:fi] *= np.linspace(0, 1, fi); v[-fi:] *= np.linspace(1, 0, fi)
out = np.zeros(int(16.0 * sr))
for x, s in ((v1, 0.30), (v2, 4.50), (v3, 9.60)):
    out[int(s * sr):int(s * sr) + len(x)] += x; print("block %.2f-%.2f" % (s, s + len(x) / sr))
sf.write(O + "voice_raw.wav", out, sr)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", O + "voice_raw.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); g = -16.0 - I
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", O + "voice_raw.wav", "-af", f"highpass=f=70,volume={g:.2f}dB,alimiter=limit=0.79:level=disabled", "-ar", "48000", D + "voice.wav"], check=True)
print("gain %.2f dB" % g)
