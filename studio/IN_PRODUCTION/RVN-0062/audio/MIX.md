# RVN-0062 — звук (команды)
1. Голос: `assemble_voice.py` (v1_s3 atempo 0.94 @0.35 s, v2_s3 +0.36 s пауза, статическое усиление до −16 LUFS) → `voice.wav`; слова — faster-whisper large-v3-turbo → `words.json`.
2. Фон: `AUTOMATION/audio/foley_x62.py --moodist moodist --sfx videos/weekly/sfx --out sfx.wav --dur 16` → `sfx_bed.wav` (ветер + вороны вдали, шорох дерева по стали f83–95) и `sfx_hit.wav` (посадка krokwi f95 + досадка f104).
3. `duck_bed.py sfx_bed.wav voice.wav sfx_bed_d.wav 9 0.7` (hold 0,7 с — без «вздохов» в паузах), затем `sfx_all = sfx_bed_d + sfx_hit`.
4. `build_mix.py --voice voice.wav --signature S1(−4 dB) --sig-at 14.17 --sfx sfx_all.wav --sfx-db 3.5 --dur 16 --tp -2.5 --lufs -13.8` → `mix.wav`: ebur128 −14,0 LUFS, TP −2,5 dBFS (запас под AAC).
Звук на слух не оценивался (Claude не слышит) — только измерения и транскрипция.
