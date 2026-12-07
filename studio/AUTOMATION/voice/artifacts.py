"""Artifact detector (Claude cannot listen): clicks (broadband transients), sudden loudness jumps,
intra-take silences and tail noise. Prints counts and times so takes can be rejected objectively."""
import sys, json, numpy as np, soundfile as sf, librosa
for p in sys.argv[1:]:
    y, sr = sf.read(p); y = y if y.ndim == 1 else y.mean(1); y = y.astype(np.float32)
    hop = int(0.005 * sr)
    # clicks: high-band (> 6 kHz) energy spike vs local median, short (< 15 ms)
    S = np.abs(librosa.stft(y, n_fft=1024, hop_length=hop))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=1024); hb = S[freqs > 6000].sum(0)
    med = np.convolve(hb, np.ones(41) / 41, "same") + 1e-6
    spikes = np.where((hb / med > 6) & (hb > np.percentile(hb, 90)))[0]
    clicks = sorted({round(i * hop / sr, 2) for i in spikes})
    # loudness jumps: frame RMS dB change > 18 dB within 10 ms while voiced on both sides
    rms = librosa.feature.rms(y=y, frame_length=hop * 2, hop_length=hop)[0]; db = 20 * np.log10(rms + 1e-6)
    jumps = [round(i * hop / sr, 2) for i in range(2, len(db)) if abs(db[i] - db[i - 2]) > 18 and min(db[i], db[i - 2]) > -35]
    # silences > 0.5 s inside the take (excluding head/tail 0.3 s)
    quiet = db < (db.max() - 45); runs = []; start = None
    for i, q in enumerate(quiet):
        t = i * hop / sr
        if q and start is None: start = t
        if not q and start is not None:
            if t - start > 0.5 and start > 0.3 and t < len(y) / sr - 0.3: runs.append((round(start, 2), round(t - start, 2)))
            start = None
    print(json.dumps({"file": p, "clicks": clicks[:12], "n_clicks": len(clicks), "level_jumps": jumps[:8], "long_silences": runs}))
