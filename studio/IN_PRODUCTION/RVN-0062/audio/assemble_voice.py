"""RVN-0062 voice track: v1_s3 (atempo 0.94: 175 -> ~165 wpm) at 0.35 s, v2_s3 after a 0.36 s gap; RMS-matched blocks;
static gain to -16 LUFS (no dynamic loudnorm, rivon_voice.json); 16.0 s."""
import numpy as np, soundfile as sf, subprocess, json, re
D = "/home/claude/v62/"
a, sr = sf.read(D + "v1_s3_t.wav"); b, _ = sf.read(D + "v2_s3.wav")
def trim(x, th=0.006):
    env = np.convolve(np.abs(x), np.ones(480) / 480, "same"); i = np.where(env > th)[0]; return x[max(0, i[0] - 960): i[-1] + 2400]
def vrms(x):
    f = x[: len(x) // 960 * 960].reshape(-1, 960); r = np.sqrt((f ** 2).mean(1)); return np.sqrt(np.mean(r[r > 0.02] ** 2))
a, b = trim(a), trim(b); b = b * vrms(a) / vrms(b)
s1 = 0.35; s2 = s1 + len(a) / sr + 0.36
out = np.zeros(int(16.0 * sr)); out[int(s1 * sr):int(s1 * sr) + len(a)] += a; out[int(s2 * sr):int(s2 * sr) + len(b)] += b
sf.write(D + "voice_raw.wav", out, sr)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", D + "voice_raw.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); g = -16.0 - I
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", D + "voice_raw.wav", "-af", f"highpass=f=70,volume={g:.2f}dB,alimiter=limit=0.79:level=disabled", "-ar", "48000", D + "voice.wav"], check=True)
print("v1 %.2f-%.2f v2 %.2f-%.2f gain %.2f dB" % (s1, s1 + len(a) / sr, s2, s2 + len(b) / sr, g))
