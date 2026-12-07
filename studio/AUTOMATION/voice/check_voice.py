"""Objective voice checks (Claude cannot listen).
Per file: Whisper large-v3-turbo transcript vs script (WER), Polish probability, word-level confidence
(low-confidence words ≈ mumbles/artifacts/mispronunciations), pauses between words (unnatural gaps inside a phrase),
median pitch, speaking rate, peak. Homophone pairs Whisper writes differently are ignored in WER."""
import sys, json, re, numpy as np, soundfile as sf, librosa
from faster_whisper import WhisperModel
HOMO = {"szną": "schną", "scennika": "z cennika", "pergole": "pergolę"}
def norm(s):
    s = s.lower()
    for a, b in HOMO.items(): s = s.replace(a, b)
    return re.sub(r"[^\wąćęłńóśźż ]", " ", s).split()
def wer(ref, hyp):
    r, h = norm(ref), norm(hyp); d = np.zeros((len(r)+1, len(h)+1), int); d[:, 0] = range(len(r)+1); d[0, :] = range(len(h)+1)
    for i in range(1, len(r)+1):
        for j in range(1, len(h)+1):
            d[i, j] = min(d[i-1, j]+1, d[i, j-1]+1, d[i-1, j-1]+(r[i-1] != h[j-1]))
    return d[-1, -1] / max(1, len(r)), [w for w in r if w not in h]
model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
for path, ref in json.loads(sys.argv[1]).items():
    y, sr = sf.read(path); y = y if y.ndim == 1 else y.mean(1)
    y16 = librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=16000)
    segs, info = model.transcribe(y16, language="pl", beam_size=5, word_timestamps=True)
    segs = list(segs); words = [w for s in segs for w in s.words]
    hyp = " ".join(s.text.strip() for s in segs); e, missing = wer(ref, hyp)
    low = [(w.word.strip(), round(w.probability, 2)) for w in words if w.probability < 0.6]
    gaps = []
    for a, b in zip(words, words[1:]):
        g = b.start - a.end
        if g > 0.45 and not re.search(r"[.,:;?!]$", a.word.strip()): gaps.append((a.word.strip(), b.word.strip(), round(g, 2)))
    f0 = librosa.yin(y16, fmin=65, fmax=320, sr=16000); f0m = float(np.median(f0))
    print(json.dumps({"file": path, "wer": round(e, 3), "missing": missing[:8], "low_conf": low, "min_prob": round(min([w.probability for w in words] or [0]), 2),
        "odd_pauses": gaps, "f0_med": round(f0m, 1), "wpm": round(len(norm(ref)) / (len(y) / sr) * 60), "peak": round(float(np.abs(y).max()), 3),
        "dur": round(len(y) / sr, 2), "hyp": hyp}, ensure_ascii=False))
