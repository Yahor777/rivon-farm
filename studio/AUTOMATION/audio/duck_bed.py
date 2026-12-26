"""Duck the ambience bed under the voice (RVN-0004 pre-final r1 P0-4): -DB dB while speech is active, 150 ms fades."""
import sys, numpy as np, soundfile as sf
bed, sr = sf.read(sys.argv[1]); v, sr2 = sf.read(sys.argv[2]); out = sys.argv[3]; db = float(sys.argv[4]) if len(sys.argv) > 4 else 8.0
hold_s = float(sys.argv[5]) if len(sys.argv) > 5 else 0.25      # RVN-0007 QA P2: >= 0.6 s so the bed does not "breathe" between sentences
assert sr == sr2
vm = v if v.ndim == 1 else v.mean(1)
n = len(bed); vm = np.pad(vm, (0, max(0, n - len(vm))))[:n]
w = int(0.05 * sr); r = np.sqrt(np.convolve(vm ** 2, np.ones(w) / w, "same"))
act = (r > 0.01).astype(float)
h = int(hold_s * sr)                                 # hold over short gaps between words
act = np.convolve(act, np.ones(h), "same") > 0
f = int(0.15 * sr); k = np.hanning(2 * f); k /= k.sum()
env = np.clip(np.convolve(act.astype(float), k, "same"), 0, 1)
g = 1.0 - (1.0 - 10 ** (-db / 20)) * env
y = bed * (g[:, None] if bed.ndim == 2 else g)
sf.write(out, y, sr)
print("ducked", out, "speech frac %.2f" % act.mean())
