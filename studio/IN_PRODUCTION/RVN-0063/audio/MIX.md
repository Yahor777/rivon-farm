# RVN-0063 — звук (команды)
1. Голос: `voice/assemble_voice.py` (v1_s3 @0,30; v2_s2 @6,40; хвост v3c_s1 с 2,16 с @12,40; статическое усиление −16 LUFS) → `voice/voice.wav`, слова → `voice/words.json` (WER 0).
2. `AUTOMATION/audio/foley_x63.py --moodist moodist --out sfx.wav --dur 17` → `sfx_bed.wav` (ветер в деревьях и птицы снаружи, комнатный тон, плеск при входе/выходе балки) + `sfx_hit.wav` (капли по таймингу сцены, выход торца f203,8).
3. `duck_bed.py sfx_bed.wav voice.wav sfx_bed_d.wav 8 0.7`, `sfx_all = sfx_bed_d + sfx_hit`.
4. `build_mix.py --voice voice.wav --signature S1(−4 dB) --sig-at 15.67 --sfx sfx_all.wav --sfx-db 1.5 --dur 17 --tp -2.5 --lufs -14.0` → `mix.wav` (ebur128 −14,0…−14,1). Тайминги foley = сцена после pre-final r1 (SURF 0,54, подъём f156–224).
Звук на слух не оценивался.
