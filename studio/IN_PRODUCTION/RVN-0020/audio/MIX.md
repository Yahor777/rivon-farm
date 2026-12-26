# RVN-0020 — звук (команды, 26.12 вечер)
1. Голос: `voice/assemble_voice.py` (A_s2 голова @0,30; A_s2 хвост @4,50; хвост B_s2 @9,60; статическое усиление −16 LUFS) → `voice/voice.wav`.
2. `ambience_bed.py --moodist moodist --dur 16 --whoosh 4.6:6.2 --whoosh-db -30 --seed 20` → bed.wav (птицы + ветер, мягкий вжух на спуске к C1).
3. `duck_bed.py bed.wav voice.wav bed_d.wav 9`.
4. `build_mix.py --voice voice.wav --signature S1(−4 dB) --sig-at 14.0 --sfx bed_d.wav --sfx-db 0 --dur 16 --tp -2.5 --lufs -14.0` → `mix.wav` (ebur128 −14,0 / TP −2,5).
Звук на слух не оценивался (только измерения).
