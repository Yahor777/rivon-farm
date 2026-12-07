# Озвучка RIVON — локально, без платных API

Движок: **VoxCPM2** (OpenBMB, веса Apache-2.0, польский, 48 кГц). Голос марки создан из текстового описания, это не копия реального человека. Параметры: `AUDIO_LIBRARY/voice/rivon_voice.json`.

Запуск в облачном контейнере (2 CPU, 7 ГБ RAM):
1. venv: `torch/torchaudio` (CPU), `voxcpm==2.0.3 --no-deps`, `einops pydantic tqdm inflect addict soundfile librosa transformers huggingface_hub safetensors torchcodec`; проверка: `faster-whisper`, `chatterbox` (только VoiceEncoder для сходства голоса).
2. Задания: JSON-список `{out, seed, text, prompt_wav_path, prompt_text, reference_wav_path}` — **одно предложение на задание**.
3. `./run_batches.sh jobs.json 1` — один процесс на задание (на CPU модель накапливает память между вызовами).
4. Проверка: `check_voice.py` (Whisper large-v3-turbo: WER, язык, F0, темп, тишина) и `spk_sim.py` (сходство с эталоном ≥ 0.88).

Почему так: модель 2B в fp32 не помещается в 7 ГБ → строим сразу в bf16 и подключаем веса через mmap (`assign=True`), длинная фраза целиком переполняет память на декодере → по предложению.
GitHub Actions для озвучки не используем: условия GitHub запрещают не-CI нагрузку на hosted runners.
Скорость: ≈ 20–45 с генерации на 3–5 с речи. Ролик 30 с ≈ 6–10 мин.
