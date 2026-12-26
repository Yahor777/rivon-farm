"""RVN-0063 voice track (17.0 s): v1_s3 @0.30 s (beam goes into the bath), v2b_s3 («Czoło belki to otwarte końce włókien…», full-res f300: pores not resolvable -> no «widać») @6.40 s (end face breaks the surface ~f205,
macro f255-355), v3 = tail of v3c_s1 from the pause at ~2.12 s («Tak impregnujemy drewno RIVON.») @12.40 s (pull-back).
RMS-matched blocks, static gain to -16 LUFS (rivon_voice.json: no dynamic loudnorm)."""
import numpy as np, soundfile as sf, subprocess, re
D = "/home/claude/rivon-farm/studio/IN_PRODUCTION/RVN-0063/voice/"; O = "/home/claude/v63/"
a, sr = sf.read(D + "v1_s3.wav"); b, _ = sf.read(D + "v2b_s3.wav"); c, _ = sf.read(D + "v3c_s1.wav")
env = np.convolve(np.abs(c), np.ones(480) / 480, "same"); i0, i1 = int(2.00 * sr), int(2.30 * sr)
cut = i0 + int(np.argmin(env[i0:i1])); c = c[cut:]
fi = int(0.01 * sr); c[:fi] *= np.linspace(0, 1, fi)
def trim(x, th=0.006):
    e = np.convolve(np.abs(x), np.ones(480) / 480, "same"); i = np.where(e > th)[0]; return x[max(0, i[0] - 960): i[-1] + 2400]
def vrms(x):
    f = x[: len(x) // 960 * 960].reshape(-1, 960); r = np.sqrt((f ** 2).mean(1)); return np.sqrt(np.mean(r[r > 0.02] ** 2))
a, b, c = trim(a), trim(b), trim(c); b = b * vrms(a) / vrms(b); c = c * vrms(a) / vrms(c)
out = np.zeros(int(17.0 * sr))
for x, s in ((a, 0.30), (b, 6.40), (c, 12.40)):
    out[int(s * sr):int(s * sr) + len(x)] += x; print("block %.2f-%.2f" % (s, s + len(x) / sr))
sf.write(O + "voice_raw.wav", out, sr)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", O + "voice_raw.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); g = -16.0 - I
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", O + "voice_raw.wav", "-af", f"highpass=f=70,volume={g:.2f}dB,alimiter=limit=0.79:level=disabled", "-ar", "48000", D + "voice.wav"], check=True)
print("cut v3c at %.3f s, gain %.2f dB" % (cut / sr, g))
