import sys, json, time, soundfile as sf, torch
torch.set_num_threads(2)
from voxcpm import VoxCPM
import torch.nn as nn
_lsd = nn.Module.load_state_dict
def _lsd_assign(self, sd, strict=True, assign=False):
    # keep safetensors tensors memory-mapped instead of copying 4.6 GB into anonymous RAM
    return _lsd(self, sd, strict=strict, assign=True)
nn.Module.load_state_dict = _lsd_assign
jobs = json.loads(open(sys.argv[1]).read())
torch.set_default_dtype(torch.bfloat16)  # build 2B model directly in bf16 (fp32 build needs ~8 GB RAM)
t = time.time(); m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False, device="cpu")
torch.set_default_dtype(torch.float32)
import gc, ctypes; gc.collect(); ctypes.CDLL("libc.so.6").malloc_trim(0)
print("load", round(time.time() - t, 1), flush=True)
for j in jobs:
    torch.manual_seed(j.get("seed", 0)); t = time.time()
    kw = {k: j[k] for k in ("reference_wav_path", "prompt_wav_path", "prompt_text") if k in j}
    wav = m.generate(text=j["text"], cfg_value=j.get("cfg", 2.0), inference_timesteps=j.get("steps", 10), **kw)
    sf.write(j["out"], wav, m.tts_model.sample_rate)
    print(json.dumps({"out": j["out"], "audio_s": round(len(wav) / m.tts_model.sample_rate, 2), "gen_s": round(time.time() - t, 1)}), flush=True)
