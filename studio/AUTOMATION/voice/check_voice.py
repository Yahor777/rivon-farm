"""Objective voice checks (Claude cannot listen): Whisper transcript vs script (WER), Polish language probability,
median pitch, speaking rate, loudness, clipping, leading/trailing silence."""
import sys, json, re, numpy as np, soundfile as sf, librosa
from faster_whisper import WhisperModel
def norm(s): return re.sub(r"[^\wąćęłńóśźż ]", " ", s.lower()).split()
def wer(ref, hyp):
    r, h = norm(ref), norm(hyp); d = np.zeros((len(r)+1, len(h)+1), int); d[:,0] = range(len(r)+1); d[0,:] = range(len(h)+1)
    for i in range(1, len(r)+1):
        for j in range(1, len(h)+1):
            d[i,j] = min(d[i-1,j]+1, d[i,j-1]+1, d[i-1,j-1]+(r[i-1]!=h[j-1]))
    return d[-1,-1]/max(1,len(r)), [w for w in r if w not in h]
model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
for path, ref in json.loads(sys.argv[1]).items():
    y, sr = sf.read(path); y = y if y.ndim == 1 else y.mean(1)
    y16 = librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=16000)
    segs, info = model.transcribe(y16, language=None, beam_size=5)
    hyp = " ".join(s.text.strip() for s in segs)
    e, missing = wer(ref, hyp)
    f0, vflag, _ = librosa.pyin(y16, fmin=60, fmax=400, sr=16000)
    f0m = float(np.nanmedian(f0)) if np.any(~np.isnan(f0)) else None
    nz = np.where(np.abs(y) > 0.01)[0]
    print(json.dumps({"file": path, "lang": info.language, "p_lang": round(info.language_probability, 3), "wer": round(e, 3),
        "missing_words": missing[:10], "hyp": hyp, "f0_median_hz": round(f0m, 1) if f0m else None,
        "words_per_min": round(len(norm(ref)) / (len(y)/sr) * 60), "peak": round(float(np.abs(y).max()), 3),
        "lead_silence_s": round(nz[0]/sr, 2) if len(nz) else None, "tail_silence_s": round((len(y)-nz[-1])/sr, 2) if len(nz) else None},
        ensure_ascii=False))
