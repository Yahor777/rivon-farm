"""RVN-0005 v3 edit: voice_v1.wav (method v3, unchanged takes) cut at the silences between sentences and placed on the
storyboard v3 timeline (no stretching, 10 ms fades at every cut). Prints the new word timings -> words_v3.json."""
import json, numpy as np, soundfile as sf
from pathlib import Path
D = Path(__file__).resolve().parent.parent
x, sr = sf.read(D / "voice/voice_v1.wav")
if x.ndim > 1:
    x = x.mean(1)
words = json.loads((D / "voice/words.json").read_text())
# (cut in the original, new position of that cut)
SEG = [(0.00, 0.25), (4.12, 4.48), (7.75, 8.21), (9.28, 9.90), (13.43, 14.48), (16.97, 18.24), (19.01, 20.60)]
T = 26.5
out = np.zeros(int(T * sr)); fade = int(0.010 * sr)
for i, (a, t) in enumerate(SEG):
    b = SEG[i + 1][0] if i + 1 < len(SEG) else len(x) / sr
    seg = x[int(a * sr):int(b * sr)].copy()
    seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    j = int(t * sr); out[j:j + len(seg)] += seg
sf.write(D / "audio/voice_v3_placed.wav", out, sr)
def shift(s):
    for a, t in reversed(SEG):
        if s >= a:
            return t - a
    return 0.25
nw = [dict(w, s=round(w["s"] + shift(w["s"]), 2), e=round(w["e"] + shift(w["s"]), 2)) for w in words]
(D / "audio/words_v3.json").write_text(json.dumps(nw, ensure_ascii=False, indent=0))
for w in nw:
    print(w["w"], w["s"], w["e"])
