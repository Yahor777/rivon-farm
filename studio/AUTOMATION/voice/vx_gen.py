import sys, json, time, soundfile as sf, torch
torch.set_num_threads(max(1, __import__("os").cpu_count()))
from voxcpm import VoxCPM
jobs = json.loads(open(sys.argv[1]).read())
t = time.time(); m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False, device="cpu")
print("load", round(time.time() - t, 1), flush=True)
for j in jobs:
    torch.manual_seed(j.get("seed", 0)); t = time.time()
    kw = {k: j[k] for k in ("reference_wav_path", "prompt_wav_path", "prompt_text") if k in j}
    wav = m.generate(text=j["text"], cfg_value=j.get("cfg", 2.0), inference_timesteps=j.get("steps", 10), **kw)
    sf.write(j["out"], wav, m.tts_model.sample_rate)
    print(json.dumps({"out": j["out"], "audio_s": round(len(wav) / m.tts_model.sample_rate, 2), "gen_s": round(time.time() - t, 1)}), flush=True)
