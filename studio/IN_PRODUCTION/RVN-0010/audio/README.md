# RVN-0010 audio (24.12.2026 вечер)
- Голос: VoxCPM2 v3 (continuation, prompt live + ref), блоки v1 «Wieczór… Trojak trzy de.» и v2 «Stal… do późna.», по 3 seed. Выбраны v1_s2 (WER 0 без учёта «trzy de»→«3D», min_prob 0.84, cos 0.911, f0 99 Гц) и v2_s2 (WER 0, min_prob 0.85, cos 0.904, f0 110 Гц). Остальные: v1 s1 cos 0.890, s3 0.891 (f0 136); v2 s1 0.897 (f0 130), s3 0.906 (f0 120) — `check_voice.jsonl`.
- Склейка: обрезка тишины, RMS по озвученным кадрам, пауза 0,34 с; highpass 70 Гц, loudnorm −16 (linear), alimiter 0.66 → `voice_v1s2_v2s2.wav` (13,06 с).
- Тайминг слов (faster-whisper large-v3-turbo, +0,40 с старта): `words.json`.
- Фон: `ambience_bed.py --no-birds --crickets-db -22 --wind-db -27 --seed 10 --dur 17.5` (Moodist crickets + wind-in-trees).
- Микс: `build_mix.py --voice voice_v1s2_v2s2.wav --voice-delay 0.40 --signature S1(−4 dB) --sig-at 15.67 --dur 17.5 --sfx bed.wav --sfx-db -5.0 --tp -2.0` → `mix.wav`: ebur128 −14,0 LUFS, пик −2,0 dBFS; фон без голоса (13,6–15,5 с) −19,6 LUFS.
- Звук на слух не оценивался (только измерения и транскрипция).
- 24.12 23:40 (pre-final r1 P1-4): в голос вставлено 0,30 с тишины на стыке «czarno. | A kolacja» (переход через ноль, voice 10,97 с) → пауза ≈0,5 с; субтитр 5 теперь 11,68–13,62. Новый `mix.wav`: −14,0 LUFS, пик −2,0.
- Перетранскрипция после паузы (words.json): Whisper пишет «na czarno. A kolacja» (точка и заглавная), «A» с 11,54 с → субтитр 5 = 11,54–13,62.
