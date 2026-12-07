"""Expressiveness: F0 variability (semitones) on voiced, loud frames using YIN + energy gate; median filter removes octave jumps."""
import sys, json, numpy as np, soundfile as sf, librosa, scipy.signal as ss
def measure(p):
    y, sr = sf.read(p); y = y if y.ndim == 1 else y.mean(1); y = librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=16000)
    f0 = librosa.yin(y, fmin=65, fmax=320, sr=16000, frame_length=1024, hop_length=160)
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=160)[0][: len(f0)]
    keep = rms > rms.max() * 0.15
    f = ss.medfilt(f0, 7)[keep]
    st = 12 * np.log2(f / np.median(f)); st = st[np.abs(st) < 7]
    return {"f": p, "f0_sd_st": round(float(st.std()), 2), "f0_range_st": round(float(np.percentile(st, 90) - np.percentile(st, 10)), 2), "f0_med": round(float(np.median(f)), 1)}
if __name__ == "__main__":
    for p in sys.argv[1:]: print(json.dumps(measure(p)))
