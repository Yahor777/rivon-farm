"""RIVON weekly series - sound design from REAL recordings, no music, nothing tonal (owner: materials only, no piano / melody).
  impacts  : Kenney "Impact Sounds" (CC0, vendored in ./sfx) - heavy/medium wood for timber, dead metal hits for the steel parts,
             light metal for screws and nuts
  ambience : Moodist library (Pixabay licence / CC0, sparse-cloned at build time, not stored here) - birds + leaves outdoors
  air      : low-passed brown-noise whooshes on cuts and on the exploded view (never above ~1.5 kHz, no hiss)
usage: python3 sound_weekly.py events.json out.wav --moodist DIR"""
import os, json, wave, subprocess, argparse, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample
from scipy.ndimage import maximum_filter1d
ap = argparse.ArgumentParser(); ap.add_argument("events"); ap.add_argument("out"); ap.add_argument("--moodist", default="")
A = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__)); SFX = os.path.join(HERE, "sfx")
E = json.load(open(A.events)); FPS = 30; SR = 44100
DUR = E["nf"] / FPS; N = int(SR * DUR); T = np.arange(N) / SR; END = E["end0"] / FPS
import zlib; rng = np.random.default_rng(zlib.crc32(E["id"].encode()))


def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
def load(path, start=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start)] + (["-t", str(dur)] if dur else []) + ["-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout; return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
def rms(x): return float(np.sqrt((x ** 2).mean()) + 1e-12)
def db(v): return 10 ** (v / 20.0)


MIX = np.zeros((N, 2)); SEND = np.zeros((N, 2))
PICK = {
    "wood_dull": ["impact_wood_heavy_000", "impact_wood_heavy_001", "impact_wood_heavy_002", "impact_wood_heavy_004"],
    "wood_med":  ["impact_wood_medium_000", "impact_wood_medium_002", "impact_wood_medium_004"],
    "plank":     ["impact_plank_medium_000", "impact_plank_medium_003", "impact_plank_medium_004"],
    "metal":     ["impact_metal_heavy_002", "impact_metal_heavy_004", "impact_metal_medium_001", "impact_metal_medium_004"],
    "metal_sm":  ["impact_plate_light_000", "impact_plate_light_001", "impact_plate_light_003"],
    "click":     ["impact_metal_light_000", "impact_metal_light_002", "impact_metal_light_004"],
    "thud":      ["impact_soft_heavy_003", "impact_soft_heavy_001"],
    "soft":      ["impact_soft_medium_000", "impact_soft_medium_002"],
}
_cache = {}


def shot(kind):
    names = PICK[kind]; f = names[rng.integers(len(names))]
    if f not in _cache:
        x = load(os.path.join(SFX, f + ".ogg")); x = x / (np.abs(x).max() + 1e-9); _cache[f] = x
    return _cache[f]


def place(x, t, gain_db, pan=0.0, pitch=1.0, wet=0.2):
    if pitch != 1.0: x = resample(x, max(8, int(len(x) / pitch)), axis=0)
    i = int(t * SR)
    if i < 0 or i >= N: return
    n = min(len(x), N - i); g = db(gain_db)
    l = np.sqrt(0.5 * (1 - pan)); r = np.sqrt(0.5 * (1 + pan))
    y = x[:n] * g; y = np.stack([y[:, 0] * l * 1.414, y[:, 1] * r * 1.414], 1)
    MIX[i:i + n] += y; SEND[i:i + n] += y * wet


def air(d, rise=True):
    n = int(d * SR); x = np.cumsum(rng.normal(size=(n, 2)), 0); x = hp(x, 40, 1)
    t = np.arange(n) / n; out = np.zeros_like(x)
    for k in range(6):
        c = 150 * (10 ** (((k + 0.5) / 6) if rise else (1 - (k + 0.5) / 6))); seg = lp(x, min(c, 1500), 2)
        out += seg * np.exp(-((t - (k + 0.5) / 6) / 0.2) ** 2)[:, None]
    out = out * (np.sin(np.pi * t) ** 1.6)[:, None]; return out / (np.abs(out).max() + 1e-9)


def rumble(d):
    """tyres rolling on paving: very low-passed brown noise with slow wobble, fades out as the truck brakes"""
    n = int(d * SR); x = np.cumsum(rng.normal(size=(n, 2)), 0); x = hp(x, 30, 1); x = lp(x, 220, 4)
    t = np.arange(n) / n; env = np.clip(t / 0.15, 0, 1) * (1 - t) ** 1.5 * (1 + 0.15 * np.sin(2 * np.pi * 7 * t * d))
    x = x * env[:, None]; return x / (np.abs(x).max() + 1e-9)


# ------------------------------------------------------------------------------------------------ beds
def bed(rel, a, b, level_db, start=6.0, fade=0.6, lowcut=None, highcut=None):
    p = os.path.join(A.moodist, rel)
    if not A.moodist or not os.path.exists(p): return
    d = b - a + 2 * fade; x = load(p, start, d + 0.5)[: int(d * SR)]
    if len(x) < SR: return
    if lowcut: x = hp(x, lowcut)
    if highcut: x = lp(x, highcut)
    x = x / rms(x) * db(level_db)
    i0 = int((a - fade) * SR); n = len(x); t = np.arange(n) / SR
    w = np.clip(t / (2 * fade), 0, 1) * np.clip((d - t) / (2 * fade), 0, 1); w = (w * w * (3 - 2 * w))[:, None]
    j0 = max(0, i0); k0 = j0 - i0; m = min(n - k0, N - j0)
    MIX[j0:j0 + m] += (x * w)[k0:k0 + m]


bed("animals/birds.mp3", 0, DUR + 1, -33, 10.0 + rng.uniform(0, 30), lowcut=600)
bed("nature/wind-in-trees.mp3", 0, DUR + 1, -38, 5.0 + rng.uniform(0, 20), highcut=3500)

# ------------------------------------------------------------------------------------------------ foley
def pan_of(pid):
    if any(s in pid for s in ("C1", "C4", "_L", "LONG_L")): return -0.35
    if any(s in pid for s in ("C2", "C3", "_R", "LONG_R")): return 0.35
    return rng.uniform(-0.3, 0.3)


def foley(kind, t, p, slow):
    pitch = 0.78 if slow else 1.0; wet = 0.45 if slow else 0.25; gg = 2.0 if slow else 0.0
    def h(k, dt, db_): place(shot(k), t + dt, db_ + gg, p, pitch * rng.uniform(0.96, 1.04), wet)
    if kind == "STOPA": h("metal", 0, -14); h("thud", 0, -18)
    elif kind == "POST": h("wood_dull", 0, -9); h("thud", 0.01, -16)
    elif kind == "TROJAK": h("metal", 0, -13); h("thud", 0.01, -20)
    elif kind == "BEAM": h("wood_dull", 0, -10); h("metal", 0.02, -20)
    elif kind == "JOIN": h("wood_dull", 0, -8); h("metal", 0.015, -14); h("thud", 0, -14)
    elif kind == "LOWER": h("thud", 0, -9); h("metal", 0.01, -12); h("wood_dull", 0.02, -10)
    elif kind == "MOCOW": h("metal_sm", 0, -21)
    elif kind == "RAFTER": h("plank", 0, -12)
    elif kind == "SLAT": h("plank", 0, -15)
    elif kind == "SCREW": h("click", 0, -27)
    elif kind == "NUT": h("click", 0, -24)
    elif kind == "WASH": h("metal_sm", 0, -27)
    elif kind == "KIT_WOOD": h("wood_med", 0, -16)
    elif kind == "KIT_METAL": h("metal_sm", 0, -20)
    elif kind == "PROP": h("wood_med", 0, -12); h("thud", 0.005, -16)


ev = E["events"]; last = {}
for e in ev:
    t = e["f"] / FPS; kd = e["kind"]
    if t >= END: continue
    if kd == "CUT":
        place(air(0.38, True), t - 0.30, -22, rng.uniform(-0.3, 0.3), 1.0, 0.2); continue
    if kd == "EX_OUT":
        place(air(0.9, True), t - 0.1, -16, 0.0, 1.0, 0.35); place(shot("metal"), t + 0.05, -17, 0.0, 0.85, 0.4); continue
    if kd == "EX_IN":
        place(air(0.5, False), t - 0.45, -18, 0.0, 1.0, 0.3); place(shot("metal"), t, -9, 0.0, 0.9, 0.35)
        place(shot("thud"), t, -11, 0.0, 1.0, 0.3); place(shot("wood_dull"), t + 0.01, -12, 0.0, 1.0, 0.3); continue
    if kd == "CAR_IN":
        d = (e["f1"] - e["f"]) / FPS; place(rumble(d), t, -17, 0.0, 1.0, 0.15); continue
    slow = e.get("rate", 1.0) < 0.8
    if kd in ("SCREW", "KIT_METAL", "KIT_WOOD", "NUT", "WASH", "SLAT", "MOCOW"):        # thin dense clusters out
        k = kd; dt = 0.07 if kd != "SLAT" else 0.05
        if t - last.get(k, -9) < dt: continue
        last[k] = t
    foley(kd, t, pan_of(e["id"]), slow)
place(shot("thud"), END + 0.02, -14, 0.0, 0.9, 0.35)                                     # end card lands
place(air(0.8, False), END - 0.3, -22, 0.0, 1.0, 0.3)

# ------------------------------------------------------------------------------------------------ space, master
def ir(rt, cut):
    n = int(SR * rt * 1.2); t = np.arange(n) / SR; x = rng.normal(size=(n, 2)) * np.exp(-6.91 * t / rt)[:, None]; x = lp(x, cut, 2); x[: int(0.012 * SR)] = 0
    return x / np.sqrt((x ** 2).sum(0, keepdims=True))
h = ir(0.45, 4000)
for c in range(2): MIX[:, c] += fftconvolve(SEND[:, c], h[:, c])[:N]
MIX = hp(MIX, 30, 2)
g = np.clip((DUR - T) / 0.9, 0, 1) * np.clip(T / 0.05, 0, 1); MIX *= g[:, None]
MIX *= db(-19.0) / rms(MIX)
env = maximum_filter1d(np.abs(MIX).max(1), int(0.005 * SR)); thr = db(-3.0)
gain = np.minimum(1.0, thr / (env + 1e-9)); gain = lp(gain, 12.0, 1); gain = np.minimum(gain, thr / (env + 1e-9) * 1.05)
MIX *= np.clip(gain, 0, 1)[:, None]; MIX = np.clip(MIX, -db(-1.0), db(-1.0))
pcm = (MIX * 32767).astype('<i2')
w = wave.open(A.out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
print("wrote", A.out, round(DUR, 2), "s")
