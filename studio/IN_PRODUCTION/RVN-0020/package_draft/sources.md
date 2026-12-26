# RVN-0020 — źródła / источники фактов

| Утверждение | Где (голос, титры, пост) | Источник |
|---|---|---|
| Названия изделий Trojak 3D, Mocowanie belek 2, Stopa (не склоняются) | Trojak 3D и Mocowanie belek 2: голос v2, титры 2–3, все посты. Stopa: только IG и YT Opis | `studio/AUTOMATION/PLAN_XMAS.md` («Можно»); CAD RIVON `videos/rivon_film/layout.json` (TROJAK_C1…C4, STOPA_C1…C4, MOCOW_L/R_0…10); в сцене точные меши STEP (`styled_pergola` → `film_lib.build_pergola`, `videos/rivon_film/cad`) |
| «Belki trzyma Trojak 3D» / «Belki na słupach łączy Trojak 3D» / «Tam, gdzie słup spotyka się z belkami, widać łącznik Trojak 3D» | голос v2, титр 2; FB, TikTok, IG | `studio/CLAUDE.md` «Правила монтажа RIVON» (в Trojak верхние балки заполняют гнездо); `layout.json` (TROJAK_C1…C4 на вершинах POST_C1…C4, BEAM_*). Функция узла, а не несущая способность: цифр и «wytrzyma» нет |
| «a krokwie [trzyma] Mocowanie belek 2» / krokwie osadzone w łącznikach Mocowanie belek 2 od wewnętrznej strony belek | голос v2, титр 3; все посты | `studio/CLAUDE.md` «Правила монтажа RIVON» (пластина на внутренней грани балки, krokiew вставляется в неё); `layout.json` (MOCOW_L/R_0…10 у RAFTER_0…10). В кадре f194–f290 (финал r2) (review_prefinal_r1) |
| «u podstawy drewnianych słupów są łączniki Stopa» | IG, YT Opis | `layout.json` STOPA_C1…C4; в кадре на превью r2 f80/f110 (review_prefinal_r1). на финале читается под деревянными столбами (f60/f110/f300, финальный QA r1) |
| Słupy, belki, krokwie деревянные («drewniana pergola», «drewniane słupy») | все посты | `PLAN_XMAS.md` («балки — дерево»); `layout.json` (POST_*, BEAM_*, RAFTER_* — timber); `studio/CLAUDE.md` («Нельзя»: металлические столбы). Порода не называется |
| «Stal ocynkowana ogniowo, malowana proszkowo na czarno.» | IG, FB, YT Opis | `PLAN_XMAS.md` («Можно», дословно); `studio/CLAUDE.md`, факты руководства 15.12.2026 |
| «Do wyboru: same łączniki, łączniki z naszym drewnem albo całość z montażem.» | IG, FB, TikTok, YT Opis (не голос) | `PLAN_XMAS.md` («Можно»: same łączniki / łączniki + nasze drewno / całość z montażem); `studio/CLAUDE.md`, факты 15.12.2026; формулировка из `polish_edit.md` §5, без «trzy» |
| «Ogród za szeregowcem bywa wąski jak korytarz.»; płoty sąsiadów, żwirowa ścieżka, trawnik, taras z płyt | голос v1, титр 1; все посты | образ сцены: `script.md` («Сцена X20»), `storyboard.md` f1–80, `SCENES/akademia_wood/xmas_shots.py` `shot_X20` (`plank_fence` по обе стороны, `x20_path`, `x20_terrace`, `sprig_hedge` сзади, ряд сегментов `polish_house`). Не утверждение о продукте, размеров нет |
| «Pod pergolą ten kawałek tarasu to już kącik na kawę.»; stolik, filiżanki, krzesła, zieleń w doniczkach, poranek, słońce z boku | голос v3, титр 4; все посты | образ сцены: `x20_furniture` (столик, стулья `x04_chair`, `x20_cup`/`x20_saucer`, `x20_pot` с зеленью), `day_sun` в `shot_X20`; `storyboard.md` f275–480. Не история клиента и не обещание |
| «Wizualizacja 3D.» (и «wizualizacja 3D» в YT Tytuł) | все посты | `studio/CLAUDE.md` («Нельзя»: выдавать CGI за съёмку или проект клиента) |
| «Głos: AI.» | все посты | `studio/AUDIO_LIBRARY/voice/rivon_voice.json` (VoxCPM2, синтетический голос марки); `BRAND/brand_standard.md` §7 (маркировать как AI-аудио) |

Внешних фактов (URL) нет. Общих советов с источником в `sources.json` в ролике нет.

## Nie twierdzimy
Нет ни в голосе, ни в титрах, ни в постах:
- **Размеры:** ширина участка (в сцене ≈ 7,2 м между заборами, `X20_FENCE` = 3,60 — полуширина), размер перголы, сечение и строгание балок (96 мм в рукаве), высота заборов. Нет «mała pergola», «pergola dopasowana do…», «zmieści się wszędzie», нет обещания подобрать размер. Числительных, кроме названий изделий, нет.
- Цены, сроки доставки и монтажа, «szybko/łatwo/samemu».
- Нагрузки, пролёты, снег, ветер, сертификаты (CE/ETA), гарантии.
- «Bez pozwoleń» и вообще разрешения на постройку.
- **Дерево:** породы нет (в коде мебель — материал `x20_oak`, пергола и заборы — текстура `coated_pine`; это материалы визуализации, не факт RIVON). Пропитку (impregnacja zanurzeniowa) в этом ролике не упоминаем.
- **Крыша и дом:** крыши у перголы нет. Нет Mocowanie dach, нет крепления к фасаду: пергола стоит отдельно, ≈ 1 м от фасада (`shot_X20`), в тексте только «na tarasie przy domu».
- **Крепёж:** шурупов нет (вопросы о крепеже не закрыты).
- Нет истории клиента, «realizacja», отзывов и съёмки.
- Внутреннее название «pełna pergola» в публичные тексты не берём.

## Ассеты
- **Пергола:** точные STEP RIVON (`styled_pergola` → `film_lib.build_pergola`, меши из `videos/rivon_film/cad`, `layout.json`), RAL 9005 powder coat (`powder_coat`). Логотип RIVON — оригинальный (финал A, f420).
- **Poly Haven CC0** (`studio/SCENES/akademia_wood/assets.txt`, задействованы в `shot_X20`):
  - HDRI `brick_factory_01`, через `day_sun` → `world`;
  - текстуры: `large_floor_tiles_02` (плиты террасы), `concrete_floor_worn_001` (бордюр, площадки под Stopa `x16_footings`), `gravel_floor_02` (дорожка), `leafy_grass` (газон `varied_lawn` → `mown_lawn`), `white_plaster_02` (фасады `polish_house`, `render_mat`), `coated_pine` (скан волокон для дерева перголы, заборов и мебели, `wood()`);
  - модель `island_tree_02` (деревья соседей за заборами и в `neighbourhood`).
  - Процедурно, без сторонних ассетов: травинки `lawn_blades_v`, изгородь и кусты `sprig_hedge`/`sprig_ball`, мебель и посуда `x20_furniture`, заборы `plank_fence`, черепица и детали дома `x04_house_details`.
- **Шрифт:** Manrope (SIL OFL), титры `X20.tsx` (Remotion).

## Звук (`IN_PRODUCTION/RVN-0020/audio/MIX.md`)
- **Голос:** голос марки RIVON, локальный VoxCPM2 (Apache-2.0), метод v3 (`AUDIO_LIBRARY/voice/rivon_voice.json`). Блоки A_s2 (v1+v2) и хвост B_s2 (v3) склеены `voice/assemble_voice.py`, −16 LUFS. WER 0 у всех дублей (`voice/check.jsonl`).
- **Фон:** Moodist — `animals/birds.mp3` и `nature/wind-in-trees.mp3` (github.com/remvze/moodist, Pixabay licence / CC0, по `AUTOMATION/audio/ambience_bed.py`). Мягкий синтезированный вжух на 4,6–6,2 с (`sfx_wood.whoosh`, −30 dB, одобрено владельцем 09.12). Ducking под голос (`duck_bed.py`).
- **Подпись:** S1 `AUDIO_LIBRARY/signature/S1_stal_i_drewno.wav`, собственная (`make_signature.py`), −4 dB, на 14,0 с вместе с логотипом.
- **Мастер:** `build_mix.py`, ebur128 −14,0 LUFS, TP −2,5 dBTP. На слух звук не оценивался, есть только измерения.
