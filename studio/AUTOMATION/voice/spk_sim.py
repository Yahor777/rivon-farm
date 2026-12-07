import sys, json, numpy as np, librosa, torch
from chatterbox.models.voice_encoder import VoiceEncoder
from huggingface_hub import hf_hub_download
ve = VoiceEncoder(); ve.load_state_dict(torch.load(hf_hub_download("ResembleAI/chatterbox", "ve.pt"), map_location="cpu")); ve.eval()
def emb(p):
    w, _ = librosa.load(p, sr=16000); return ve.embeds_from_wavs([w], sample_rate=16000)[0]
ref = emb(sys.argv[1])
for p in sys.argv[2:]:
    e = emb(p); print(f"{p:28s} cos={float(np.dot(ref, e) / np.linalg.norm(ref) / np.linalg.norm(e)):.3f}")
