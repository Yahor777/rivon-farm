# RVN-0002 — дополнение к досье: реальные CC0-записи (Freesound, OpenGameArt), вечерний запуск 08.12

Роль: Research & Fact Checking. Дата: 2026-12-08. Ролик: ASMR-макросборка угла перголы на Trojak 3D, без голоса и без музыки.
Звуки на слух **не оценивались**. Всё ниже — по метаданным страниц (название, описание автора, теги), по `ffprobe`, `ebur128` и `astats` и по численному анализу сэмплов (numpy). Выбор на слух делает владелец или звукорежиссёр.

---

## 1. Итог за 30 секунд

| Пункт | Что нашлось | Статус |
|---|---|---|
| a) брус по стали: скольжение, посадка | Записи именно «деревянный брус въезжает в стальной профиль» **не найдено**. Есть реальные CC0-записи, из которых это собирается слоями: удар дерева о металл (610185/610187, 486294), скрежет и трение дерева (104013, 699644, 568914), металл скользит по дереву (368654, 145122) | частично, нужна сборка из слоёв |
| b) вкручивание шурупа в дерево | **Есть.** Ручная отвёртка в фанеру (747175), скрип шурупов при вращении крупным планом (123712), скрипучие шурупы отвёрткой в МДФ (593713), шуруповёрт с затяжкой в конце (244242) и ещё 3 дрели | закрыт |
| c) дерево по дереву, киянка | **Есть.** Киянка по доске, Schoeps, RAW (535629); дерево о дерево (319213); молотки и киянки по балкам (676730) | закрыт |
| d) тихий дневной фон сада | **Есть.** Сад под Лейпцигом (691629), немецкий сад в солнечный день (574108), ветер в листве для слоя (751473) | закрыт |
| e) металлический «тик» | Есть «тик» и «тап» по металлу (450874, 698136). Записи именно **по окрашенной стали** нет: ни в одном описании покрытие не упомянуто | частично |
| Формат файлов | Скачаны **HQ-превью Freesound** (OGG Vorbis с потерями, ~75–250 кбит/с). Оригиналы WAV/FLAC отдаются только после входа в бесплатный аккаунт Freesound. Аккаунт агент не создавал, обходить вход не пытался | ограничение |

**Вывод для IDEA-условия.** Реальные звуки для b, c, d есть. Для a и e нужен слоёный монтаж из реальных записей близких материалов. Синтез не нужен. Рекомендация: финалистов (≈8–10 файлов из колонки A1) владелец скачивает в оригинале через свой бесплатный аккаунт Freesound. Иначе работаем с HQ-превью и честно отмечаем, что они сжаты с потерями.

---

## 2. Доступность источников из контейнера (проверено 2026-12-08)

| Источник | Из shell | Лицензия | Вывод |
|---|---|---|---|
| **Freesound** (freesound.org, cdn.freesound.org) | страницы поиска и звуков отдают 200, HQ-превью скачиваются (200); оригиналы: кнопка «Login to download» | у каждого звука своя; фильтр поиска `license:"Creative Commons 0"`, лицензия перепроверена на странице каждого звука | **основной источник**, см. таблицу |
| **OpenGameArt** «100 CC0 metal and wood SFX» (автор rubberduck) | 200, архив скачан | на странице CC0 (http://creativecommons.org/publicdomain/zero/1.0/) | вторичный: игровые one-shot по 0.2–0.8 с, нормализованы к ~0 dBFS (пик до +0.6 dBTP на превью-OGG). Запись это или синтез, на странице **не указано** |
| Wikimedia Commons (API, upload.wikimedia.org) | 200 | разные | поиск по `screw wood` и `wood metal scrape` среди аудио дал только произношение слова «Holzschraube» и подкаст. Нечего брать |
| Moodist (github.com/remvze/moodist) | клонируется (уже используется в `render-weekly.yml`) | README: часть звуков под Pixabay Content License, часть CC0. **Какой файл под какой лицензией, по файлам не проверено** | для d есть Freesound CC0 с понятной лицензией; Moodist оставить как запас |
| Sonniss GDC bundle | sonniss.com из shell: **403** | по rekkerd.org: «royalty-free… No attribution is required… unlimited number of projects» (https://rekkerd.org/sonniss-releases-gdc-2026-game-audio-bundle/); скачивание с gdc.sonniss.com | из контейнера недоступен, обход не пробовали. Владелец может скачать вручную, это бесплатно |
| BBC Sound Effects (RemArc) | сайт отдаёт 200 | страницу лицензии (https://sound-effects.bbcrewind.co.uk/licensing) прочитать **не удалось**: WebFetch не получил разрешения | лицензию **не проверяли**. Студия считает её некоммерческой, поэтому не используем |
| Kenney impacts (уже в `videos/weekly/sfx`) | — | CC0 (kenney.nl/support) | только удары, скольжения и шурупов нет |

---

## 3. Кандидаты (Freesound): таблица измерений

Где лежит: `/home/claude/work/sfx_cand/freesound/<категория>/`. Рядом с каждым файлом есть `*.SOURCE.txt` с URL страницы, URL превью, автором, лицензией, оригинальным форматом и описанием. Метаданные собраны в `_meta.json`, измерения в `/home/claude/work/sfx_cand/freesound/_measurements.json` и `_clip.json`, CC BY вынесены в `ccby_candidates/ATTRIBUTION.txt`.

Лицензия CC0: «Creative Commons 0», http://creativecommons.org/publicdomain/zero/1.0/ (ссылка со страницы каждого звука). URL файла: `https://cdn.freesound.org/previews/<NNN>/<ID>_<userid>-hq.ogg`, точный адрес лежит в `.SOURCE.txt`.

Как читать колонки:
- **Оригинал** — что заявлено на странице Freesound.
- **Превью** — что скачано на самом деле.
- **I** — интегральная громкость превью (EBU R128).
- **TP** — true peak превью. TP > 0 у OGG часто даёт сам декодер, это не обязательно клиппинг исходника.
- **Фон** — 10-й перцентиль RMS в окнах по 50 мс, грубая оценка шума или тишины между событиями.
- **Возможен клиппинг** — превью содержит много соседних сэмплов с |x| ≥ 0.98. Это признак клиппинга в оригинале, но окончательно проверяется только по оригиналу.

Шкала оценки: **A1** — первый кандидат; A2 — запасной или слой; B — слабый; ОТБРАКОВАН — не подходит. Оценка дана по описанию и измерениям, **не на слух**.

| № | Кат. | Freesound ID · название (автор) | Лицензия | Оригинал | Превью (файл) | Длит., с | I, LUFS | TP, dBTP | Фон (p10 RMS 50 мс), дБ | Оценка / примечание |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | a | [610185](https://freesound.org/people/holisoysilvi/sounds/610185/) · 027 golpe madera contra metal 2.wav (holisoysilvi) | CC0 | Wave 44.1 kHz/16 bit Mono | `a_wood_metal/fs610185__holisoysilvi__027_golpe_madera_contra_metal_2.ogg` (44100 Гц, 1 кан., 75 кбит/с) | 12.58 | -20.9 | 0.5 | -94.7 | **A1** описание «Wood thud against metal», теги pole/vibrate — кандидат на посадку бруса в гнездо. Пауз-тишина (отредактирован). TP>0 — артефакт декодера превью (1 сэмпл ≥0.98, серий нет) |
| 2 | a | [610187](https://freesound.org/people/holisoysilvi/sounds/610187/) · 027 golpe madera contra metal 1.wav (holisoysilvi) | CC0 | Wave 44.1 kHz/16 bit Mono | `a_wood_metal/fs610187__holisoysilvi__027_golpe_madera_contra_metal_1.ogg` (44100 Гц, 1 кан., 74 кбит/с) | 14.61 | -29.6 | -0.8 | -94.5 | **A1** то же, второй дубль; тише |
| 3 | a | [610186](https://freesound.org/people/holisoysilvi/sounds/610186/) · 027 golpe madera contra metal 2-PitchII_01.wav (holisoysilvi) | CC0 | Wave 44.1 kHz/16 bit Mono | `a_wood_metal/fs610186__holisoysilvi__027_golpe_madera_contra_metal_2-PitchII_01.ogg` (44100 Гц, 1 кан., 49 кбит/с) | 4.96 | -29.0 | -5.6 | цифр. тишина | A2 питч-вариант (обработан автором), низ; цифровая тишина между ударами |
| 4 | a | [104013](https://freesound.org/people/RutgerMuller/sounds/104013/) · Wood Plank Scraping Close-Mic Long.aif (RutgerMuller) | CC0 | AIFF 44.1 kHz/16 bit Stereo | `a_wood_metal/fs104013__RutgerMuller__Wood_Plank_Scraping_Close-Mic_Long.ogg` (44100 Гц, 2 кан., 252 кбит/с) | 4.14 | -20.6 | 0.8 | -41.7 | **A1** скрежет доски (по какой поверхности — не указано), XY близко. Шум −42 дБ заметен |
| 5 | a | [699644](https://freesound.org/people/Nox_Sound/sounds/699644/) · Foley_Wood_Medium_Friction_Short_Sequence_Stereo.wav (Nox_Sound) | CC0 | Wave 96 kHz/24 bit Stereo | `a_wood_metal/fs699644__Nox_Sound__Foley_Wood_Medium_Friction_Short_Sequence_Stereo.ogg` (96000 Гц, 2 кан., 152 кбит/с) | 13.85 | -24.3 | -5.7 | цифр. тишина | A2 трение дерева по полу (не по металлу); 99 % энергии < 1.4 кГц — спектрально тёмный; есть цифровая тишина |
| 6 | a | [32734](https://freesound.org/people/cognito%20perceptu/sounds/32734/) · construction metal lumber.wav (cognito%20perceptu) | CC0 | Wave 44.1 kHz/16 bit Stereo | `a_wood_metal/fs32734__cognito%20perceptu__construction_metal_lumber.ogg` (44100 Гц, 2 кан., 146 кбит/с) | 55.73 | -18.9 | -0.2 | -31.2 | B стройка: металл и доски, проезд машины; шум −31 дБ — не для ASMR |
| 7 | a | [179728](https://freesound.org/people/wjoojoo/sounds/179728/) · post_in_the_ground.flac (wjoojoo) | CC0 | Flac 44.1 kHz/16 bit Stereo | `a_wood_metal/fs179728__wjoojoo__post_in_the_ground.ogg` (44100 Гц, 2 кан., 215 кбит/с) | 1.81 | -27.9 | -1.0 | -37.7 | A2 «тяжёлый брус опускают в яму в земле» — кандидат на посадку столба (удар-«thud» по смыслу описания); шум −38 дБ |
| 8 | a | [814238](https://freesound.org/people/CVLTIV8R/sounds/814238/) · clicks, knocks, twangs, scrapes, taps, metal, wood ~ fo (CVLTIV8R) | CC0 | Wave 44.1 kHz/32 bit Stereo | `a_wood_metal/fs814238__CVLTIV8R__clicks_knocks_twangs_scrapes_taps_metal_wood_foley.ogg` (44100 Гц, 2 кан., 204 кбит/с) | 106.1 | -19.6 | 0.8 | -49.4 | B длинная фоли-сессия металл/дерево (щелчки, скрежет); **возможен клиппинг** (349 сэмплов ≥0.98, 239 соседних) |
| 9 | a | [486294](https://freesound.org/people/craigsmith/sounds/486294/) · R26-14-Hitting Metal with Wood..wav (craigsmith) | CC0 | Wave 48 kHz/24 bit Mono | `a_wood_metal/fs486294__craigsmith__R26-14-Hitting_Metal_with_Wood..ogg` (48000 Гц, 1 кан., 90 кбит/с) | 19.55 | -27.3 | -10.3 | -57.3 | **A1** «удар по металлической трубе деревом, немного скрежета и щепок» (описание). Чисто, запас 10 дБ |
| 10 | a | [568914](https://freesound.org/people/dvandevorst/sounds/568914/) · rubbed wood on wood.wav (dvandevorst) | CC0 | Wave 48 kHz/24 bit Stereo | `a_wood_metal/fs568914__dvandevorst__rubbed_wood_on_wood.ogg` (48000 Гц, 2 кан., 141 кбит/с) | 31.76 | -37.5 | -5.5 | -61.3 | A2 дерево трётся о дерево, затем удар; тихо, чисто |
| 11 | a | [400651](https://freesound.org/people/LampEight/sounds/400651/) · Wood panel fence pull scrape creak (LampEight) | CC0 | Wave 48 kHz/32 bit Stereo | `a_wood_metal/fs400651__LampEight__Wood_panel_fence_pull_scrape_creak.ogg` (48000 Гц, 2 кан., 241 кбит/с) | 30.02 | -25.5 | -4.3 | -59.9 | B скрежет/скрип старого забора — слишком «разрушение» |
| 12 | a | [145122](https://freesound.org/people/qubodup/sounds/145122/) · thin metal plate against wood, stone and metal.flac (qubodup) | CC0 | Flac 44.1 kHz/24 bit Stereo | `a2_wood_metal_extra/fs145122__qubodup__thin_metal_plate_against_wood_stone_and_metal.ogg` (44100 Гц, 2 кан., 158 кбит/с) | 30.1 | -32.6 | -6.3 | -81.9 | A2 тонкая металлическая пластина о дерево/камень/металл; чисто (−82 дБ), тихо |
| 13 | a | [368654](https://freesound.org/people/dynamique/sounds/368654/) · Metal object sliding on wood surface (dynamique) | CC0 | Wave 48 kHz/16 bit Mono | `a2_wood_metal_extra/fs368654__dynamique__Metal_object_sliding_on_wood_surface.ogg` (48000 Гц, 1 кан., 87 кбит/с) | 37.97 | -27.0 | 1.2 | -57.6 | A2 металлический предмет скользит по дереву (обратная пара материалов, но «slide»); **возможен клиппинг** (371/316) |
| 14 | a | [560281](https://freesound.org/people/RoyalRose/sounds/560281/) · Wood hit wood Metal Twang.m4a (RoyalRose) | CC0 | M4a 44.1 kHz/ Mono | `a2_wood_metal_extra/fs560281__RoyalRose__Wood_hit_wood_Metal_Twang.ogg` (44100 Гц, 1 кан., 88 кбит/с) | 8.08 | -23.7 | -0.9 | -65.4 | B удар доской о доску у металлической качели, m4a-оригинал (уже сжатый); 99 % энергии < 3.9 кГц |
| 15 | a | [354109](https://freesound.org/people/This_Is_A_Hoax/sounds/354109/) · 2x4 file.wav (This_Is_A_Hoax) | CC0 | Wave 44.1 kHz/16 bit Stereo | `a2_wood_metal_extra/fs354109__This_Is_A_Hoax__2x4_file.ogg` (44100 Гц, 2 кан., 147 кбит/с) | 61.94 | -30.3 | 0.7 | -55.1 | B доску 2x4 бьют и скребут напильником; **возможен клиппинг** (234/217) |
| 16 | b | [244242](https://freesound.org/people/chewiesmissus/sounds/244242/) · drilling a screw into wood.wav (chewiesmissus) | CC0 | Wave 96 kHz/24 bit Stereo | `b_screw/fs244242__chewiesmissus__drilling_a_screw_into_wood.ogg` (96000 Гц, 2 кан., 208 кбит/с) | 18.72 | -20.3 | -4.3 | -37.4 | **A1** шуруповёрт: шуруп в дерево, «сопротивляется в конце». 96 кГц оригинал; шум −37 дБ |
| 17 | b | [383447](https://freesound.org/people/deleted_user_7146007/sounds/383447/) · Cordless Drill Driving Screws Into Wood (deleted_user_7146007) | CC0 | Wave 48 kHz/16 bit Stereo | `b_screw/fs383447__deleted_user_7146007__Cordless_Drill_Driving_Screws_Into_Wood.ogg` (48000 Гц, 2 кан., 122 кбит/с) | 81.43 | -25.3 | -2.3 | -65.0 | A2 аккумуляторная дрель вкручивает шурупы в дерево, 81 с |
| 18 | b | [747175](https://freesound.org/people/Fwughox_Official/sounds/747175/) · Screwing into wood (Fwughox_Official) | CC0 | Wave 48 kHz/32 bit Stereo | `b_screw/fs747175__Fwughox_Official__Screwing_into_wood.ogg` (48000 Гц, 2 кан., 212 кбит/с) | 26.7 | -23.9 | 1.2 | -41.6 | **A1** РУЧНАЯ отвёртка: шуруп в тонкую фанеру, отвёртку поднимают между оборотами (описание). Шум −42 дБ (TASCAM DR-05) |
| 19 | b | [593713](https://freesound.org/people/unfa/sounds/593713/) · Squeky Screws driven into MDF (Wood) (unfa) | CC0 | Flac 96 kHz/24 bit Stereo | `b_screw/fs593713__unfa__Squeky_Screws_driven_into_MDF_Wood_.ogg` (96000 Гц, 2 кан., 192 кбит/с) | 112.19 | -25.2 | -0.1 | -71.3 | A1/A2 скрипучие шурупы отвёрткой в МДФ (не массив), без обработки. 99 % энергии < 250 Гц — низкочастотный гул/рокот, нужен HPF; проверить |
| 20 | b | [123712](https://freesound.org/people/alienistcog/sounds/123712/) · creaking-wood-screws.AIF (alienistcog) | CC0 | AIFF 44.1 kHz/16 bit Stereo | `b_screw/fs123712__alienistcog__creaking-wood-screws.ogg` (44100 Гц, 2 кан., 172 кбит/с) | 144.73 | -29.2 | -0.6 | -75.3 | **A1** «скрип шурупов по дереву при вращении, близкий микрофон». Чисто (−75 дБ), 145 с материала |
| 21 | b | [449841](https://freesound.org/people/NearTheAtmoshphere/sounds/449841/) · Screw in a Wooden Box (NearTheAtmoshphere) | CC0 | Flac 44.1 kHz/16 bit Stereo | `b_screw/fs449841__NearTheAtmoshphere__Screw_in_a_Wooden_Box.ogg` (44100 Гц, 2 кан., 221 кбит/с) | 48.73 | -20.0 | -1.2 | -53.3 | ОТБРАКОВАН: шуруп катается в ящике — не вкручивание |
| 22 | b | [538740](https://freesound.org/people/gfxwiz/sounds/538740/) · Drill Driving Screws.wav (gfxwiz) | CC0 | Wave 48 kHz/24 bit Stereo | `b_screw/fs538740__gfxwiz__Drill_Driving_Screws.ogg` (48000 Гц, 2 кан., 162 кбит/с) | 38.45 | -28.3 | -0.0 | -78.5 | A2 DeWalt: старт/стоп, вкручивание и выкручивание шурупов, прочее |
| 23 | b | [461730](https://freesound.org/people/domiscz/sounds/461730/) · 03-2 Drill with screw.wav (domiscz) | CC0 | Wave 48 kHz/24 bit Stereo | `b_screw/fs461730__domiscz__03-2_Drill_with_screw.ogg` (48000 Гц, 2 кан., 202 кбит/с) | 6.41 | -24.3 | -6.0 | -56.7 | A2 «дрель с шурупом», 6 с |
| 24 | b | [541908](https://freesound.org/people/D4XX/sounds/541908/) · Bosch cordless screwdriver (D4XX) | CC0 | Wave 44.1 kHz/16 bit Stereo | `b_screw/fs541908__D4XX__Bosch_cordless_screwdriver.ogg` (44100 Гц, 2 кан., 146 кбит/с) | 5.27 | -5.2 | -0.2 | -9.5 | ОТБРАКОВАН: мотор шуруповёрта вхолостую, I −5 LUFS, шум −9.5 дБ |
| 25 | b | [841830](https://freesound.org/people/RdmnPrd/sounds/841830/) · Manual bit and brace drill into wood (RdmnPrd) | CC0 | Wave 48 kHz/32 bit Stereo | `b_screw/fs841830__RdmnPrd__Manual_bit_and_brace_drill_into_wood.ogg` (48000 Гц, 2 кан., 183 кбит/с) | 126.08 | -29.0 | -3.1 | -48.8 | B коловорот (ручное сверление, не шуруп) в плотный брус; «hard limiter + normalization» по описанию |
| 26 | b | [814974](https://freesound.org/people/AudioPapkin/sounds/814974/) · Carpenter using a drill while working -001 (AudioPapkin) | CC0 | Wave 96 kHz/32 bit Stereo | `b_screw/fs814974__AudioPapkin__Carpenter_using_a_drill_while_working_-001.ogg` (96000 Гц, 2 кан., 245 кбит/с) | 34.99 | -6.0 | 0.6 | -13.6 | ОТБРАКОВАН: дрель плотника, I −6 LUFS, клиппинг |
| 27 | c | [319213](https://freesound.org/people/worthahep88/sounds/319213/) · Wood Hitting wood.wav (worthahep88) | CC0 | Wave 48 kHz/16 bit Stereo | `c_wood_wood/fs319213__worthahep88__Wood_Hitting_wood.ogg` (48000 Гц, 2 кан., 140 кбит/с) | 27.18 | -25.8 | -6.2 | -64.2 | **A1** дерево о дерево, «thuddy»; чисто |
| 28 | c | [535629](https://freesound.org/people/leo153/sounds/535629/) · Wooden mallet (leo153) | CC0 | Wave 48 kHz/16 bit Stereo | `c_wood_wood/fs535629__leo153__Wooden_mallet.ogg` (48000 Гц, 2 кан., 180 кбит/с) | 12.27 | -27.8 | -6.4 | -83.7 | **A1** киянка по доске; Sound Devices 633 + Schoeps CMIT 5u, RAW (описание). Чисто (−84 дБ) |
| 29 | c | [676730](https://freesound.org/people/obbus/sounds/676730/) · Wooden Impacts.aiff (obbus) | CC0 | AIFF 48 kHz/16 bit Stereo | `c_wood_wood/fs676730__obbus__Wooden_Impacts.ogg` (48000 Гц, 2 кан., 55 кбит/с) | 44.0 | -21.8 | 0.0 | цифр. тишина | A1/A2 молотки и киянки по балкам и брусьям, 44 с; превью всего 55 кбит/с |
| 30 | c | [522111](https://freesound.org/people/LeavidenceDesign/sounds/522111/) · log-wood-timber-knock-hit.wav (LeavidenceDesign) | CC0 | Wave 48 kHz/24 bit Mono | `c_wood_wood/fs522111__LeavidenceDesign__log-wood-timber-knock-hit.ogg` (48000 Гц, 1 кан., 143 кбит/с) | 0.37 | -70.0 | -9.0 | цифр. тишина | B одиночный стук 0.37 с, EQ-производная от freesound 413293 (тоже CC0) |
| 31 | c | [846670](https://freesound.org/people/NikoletB/sounds/846670/) · Percussive hits on wooden beams (NikoletB) | CC0 | Wave 88.2 kHz/32 bit Stereo | `c_wood_wood/fs846670__NikoletB__Percussive_hits_on_wooden_beams.ogg` (88200 Гц, 2 кан., 215 кбит/с) | 1.51 | -36.4 | -22.1 | -65.7 | A2 удары по массивным балкам, один 1.5 с; тихо (пик −22) |
| 32 | c | [594389](https://freesound.org/people/Elandre01/sounds/594389/) · Knocking on wood.wav (Elandre01) | CC0 | Wave 48 kHz/24 bit Stereo | `c_wood_wood/fs594389__Elandre01__Knocking_on_wood.ogg` (48000 Гц, 2 кан., 136 кбит/с) | 1.5 | -39.3 | -13.6 | -70.4 | B стук по дереву, 1.5 с, тихо |
| 33 | c | [194686](https://freesound.org/people/kingsrow/sounds/194686/) · PieceofWood01.wav (kingsrow) | CC0 | Wave 44.1 kHz/16 bit Stereo | `c_wood_wood/fs194686__kingsrow__PieceofWood01.ogg` (44100 Гц, 2 кан., 202 кбит/с) | 4.57 | -18.3 | 1.0 | -65.4 | B кусок дерева падает на бетон; **возможен клиппинг** (199/174) |
| 34 | d | [574108](https://freesound.org/people/Modding/sounds/574108/) · Garden Sunny Day.wav (Modding) | CC0 | Wave 44.1 kHz/16 bit Stereo | `d_ambience/fs574108__Modding__Garden_Sunny_Day.ogg` (44100 Гц, 2 кан., 177 кбит/с) | 72.41 | -44.2 | -10.5 | -48.3 | **A1** немецкий сад, солнечный день, птицы (Zoom H1). Тихо (I −44) |
| 35 | d | [189470](https://freesound.org/people/OlafWis/sounds/189470/) · Garden ambience (OlafWis) | CC0 | Wave 44.1 kHz/16 bit Stereo | `d_ambience/fs189470__OlafWis__Garden_ambience.ogg` (44100 Гц, 2 кан., 170 кбит/с) | 24.0 | -25.1 | -6.8 | -30.1 | B сад + дети играют — голоса в фоне, не брать |
| 36 | d | [459489](https://freesound.org/people/SamuelGremaud/sounds/459489/) · GARDEN - 2 (SamuelGremaud) | CC0 | Wave 48 kHz/24 bit Stereo | `d_ambience/fs459489__SamuelGremaud__GARDEN_-_2.ogg` (48000 Гц, 2 кан., 187 кбит/с) | 72.98 | -26.5 | -4.0 | -32.9 | A2 сад во Франции: птицы, но также трафик и город |
| 37 | d | [691629](https://freesound.org/people/Garuda1982/sounds/691629/) · suburban background atmo with garden and birds (Garuda1982) | CC0 | Wave 48 kHz/16 bit Stereo | `d_ambience/fs691629__Garuda1982__suburban_background_atmo_with_garden_and_birds.ogg` (48000 Гц, 2 кан., 171 кбит/с) | 196.82 | -45.4 | -17.0 | -42.7 | **A1** пригород Лейпцига, сад, птицы; MixPre-6 II + EM272 AB. Тихо (I −45), 99 % энергии < 1.9 кГц — вероятно, далёкий трафик |
| 38 | d | [640141](https://freesound.org/people/HECKFRICKER/sounds/640141/) · Backyard Spring Ambience, Day (HECKFRICKER) | CC0 | Wave 44.1 kHz/16 bit Stereo | `d_ambience/fs640141__HECKFRICKER__Backyard_Spring_Ambience_Day.ogg` (44100 Гц, 2 кан., 199 кбит/с) | 370.89 | -20.6 | -0.0 | -25.8 | B сверчки, вороны, дети, трафик; громкий фон (−26 дБ) |
| 39 | d | [751473](https://freesound.org/people/Borgory/sounds/751473/) · Soft Wind in the Trees - Leaves rustle (Borgory) | CC0 | Wave 48 kHz/24 bit Stereo | `d_ambience/fs751473__Borgory__Soft_Wind_in_the_Trees_-_Leaves_rustle.ogg` (48000 Гц, 2 кан., 131 кбит/с) | 146.75 | -37.2 | -6.9 | -45.2 | **A1** (слой) мягкий ветер в листве, 147 с |
| 40 | d | [378725](https://freesound.org/people/lunchmoney/sounds/378725/) · Leaves Rustling in Wind - Zoom H6.wav (lunchmoney) | CC0 | Wave 96 kHz/24 bit Mono | `d_ambience/fs378725__lunchmoney__Leaves_Rustling_in_Wind_-_Zoom_H6.ogg` (96000 Гц, 1 кан., 92 кбит/с) | 36.11 | -47.2 | -18.7 | цифр. тишина | A2 (слой) листья на ветру, моно; цифровая тишина в начале/конце |
| 41 | d | [518929](https://freesound.org/people/khenshom/sounds/518929/) · Ambience - Backyard of a suburban street (khenshom) | CC0 | Wave 48 kHz/24 bit Stereo | `d_ambience/fs518929__khenshom__Ambience_-_Backyard_of_a_suburban_street.ogg` (48000 Гц, 2 кан., 163 кбит/с) | 135.76 | -50.9 | -31.4 | -52.6 | B задний двор, «люди говорят вдали» — речь, не брать; очень тихо (пик −31) |
| 42 | e | [185610](https://freesound.org/people/kubawolanin/sounds/185610/) · Metal tick 2 (kubawolanin) | CC0 | Wave 44.1 kHz/16 bit Mono | `e_metal_tick/fs185610__kubawolanin__Metal_tick_2.ogg` (44100 Гц, 1 кан., 245 кбит/с) | 0.24 | -70.0 | 0.6 | -38.1 | B «тик» от вентиляционного колпака, 0.24 с; 12 горячих сэмплов |
| 43 | e | [450874](https://freesound.org/people/kyles/sounds/450874/) · tap hammer small piece of metal gentle hits.wav (kyles) | CC0 | Wave 48 kHz/24 bit Mono | `e_metal_tick/fs450874__kyles__tap_hammer_small_piece_of_metal_gentle_hits.ogg` (48000 Гц, 1 кан., 97 кбит/с) | 5.55 | -28.2 | -2.7 | -60.8 | **A1** «маленький молоток, лёгкие удары по куску металла» — ближе всего к «тику» по стали. Чисто |
| 44 | e | [191489](https://freesound.org/people/Alteration/sounds/191489/) · Metal Tap (Alteration) | CC0 | Wave 44.1 kHz/16 bit Stereo | `e_metal_tick/fs191489__Alteration__Metal_Tap.ogg` (44100 Гц, 2 кан., 197 кбит/с) | 0.54 | -16.5 | 1.0 | -84.3 | A2 металлический «тап» с тоном (дешёвая гарнитура по описанию) |
| 45 | e | [217459](https://freesound.org/people/JarredGibb/sounds/217459/) · Metal Ping 1.wav (JarredGibb) | CC0 | Wave 48 kHz/24 bit Stereo | `e_metal_tick/fs217459__JarredGibb__Metal_Ping_1.ogg` (48000 Гц, 2 кан., 199 кбит/с) | 0.42 | -39.0 | -23.4 | -56.7 | A2 металлический «пинг», тихо (−23) |
| 46 | e | [104370](https://freesound.org/people/RutgerMuller/sounds/104370/) · Metal Radiator Tapped.aif (RutgerMuller) | CC0 | AIFF 48 kHz/24 bit Stereo | `e_metal_tick/fs104370__RutgerMuller__Metal_Radiator_Tapped.ogg` (48000 Гц, 2 кан., 159 кбит/с) | 9.0 | -19.5 | 0.1 | -58.6 | B постукивание по радиатору; **возможен клиппинг** (41/40); энергия < 420 Гц |
| 47 | e | [698136](https://freesound.org/people/alexdarek/sounds/698136/) · Metal click (alexdarek) | CC0 | Wave 48 kHz/16 bit Stereo | `e_metal_tick/fs698136__alexdarek__Metal_click.ogg` (48000 Гц, 2 кан., 209 кбит/с) | 0.32 | -70.0 | -4.0 | -92.3 | A1 щелчок по металлическим перилам (пьезо-датчик, контактный звук). Чисто |
| 48 | CC BY | [618514](https://freesound.org/people/AMAGCC/sounds/618514/) · Metal scraped on wood (AMAGCC) | CC BY 3.0 | Wave 48 kHz/16 bit Mono | `ccby_candidates/fs618514__AMAGCC__Metal_scraped_on_wood.ogg` (48000 Гц, 1 кан., 77 кбит/с) | 63.83 | -49.2 | -22.3 | -52.5 | CC BY 3.0. Лист металла по деревянному бруску — тематически ровно (a), но очень тихо (пик −22.6) при шуме −52 → низкий S/N |
| 49 | CC BY | [389494](https://freesound.org/people/juanlopz08/sounds/389494/) · 05 screwdriver; near; screwing wood .wav (juanlopz08) | CC BY 3.0 | Wave 44.1 kHz/24 bit Mono | `ccby_candidates/fs389494__juanlopz08__05_screwdriver_near_screwing_wood_.ogg` (44100 Гц, 1 кан., 91 кбит/с) | 11.43 | -24.2 | 0.3 | -48.6 | CC BY 3.0. Отвёртка близко, шуруп в дерево; **возможен клиппинг** (40/39) |
| 50 | CC BY | [513571](https://freesound.org/people/rar2k/sounds/513571/) · Drilling in a long screw in wood 2x.wav (rar2k) | CC BY 3.0 | Wave 44.1 kHz/16 bit Stereo | `ccby_candidates/fs513571__rar2k__Drilling_in_a_long_screw_in_wood_2x.ogg` (44100 Гц, 2 кан., 144 кбит/с) | 41.77 | -16.0 | 1.5 | -43.9 | CC BY 3.0. Длинный шуруп в дерево дрелью ×2; **возможен клиппинг** (156/137) |
| 51 | CC BY | [863342](https://freesound.org/people/alexarje/sounds/863342/) · Screwing together chair (SoundAction 363) (alexarje) | CC BY 4.0 | Wave 48 kHz/16 bit Mono | `ccby_candidates/fs863342__alexarje__Screwing_together_chair_SoundAction_363_.ogg` (48000 Гц, 1 кан., 102 кбит/с) | 12.01 | -24.1 | 0.1 | -55.3 | CC BY 4.0. Сборка стула шурупами (датасет SoundActions); 16 горячих сэмплов |

**OpenGameArt, вторичный пак**: `/home/claude/work/sfx_cand/opengameart_100cc0/x/*.ogg` (100 файлов, 48 кГц, стерео, источник и лицензия в `SOURCE.txt`). Для c и e подходят `wood_hit_01..09`, `wood_hammer_01..02`, `metal_hit_01..05`, `tools_01..12`. Длительность 0.23–0.8 с, пики около 0 dBFS (жёсткая нормализация, по превью иногда до +0.6 dBTP). На странице не сказано, записи это или синтез, поэтому для ASMR они ниже Freesound-кандидатов.

### Пробелы и риски по звуку
1. **a) Нет записи «брус въезжает в стальной профиль».** Предлагаемая сборка (решает звукорежиссёр после прослушивания): скольжение = трение дерева (104013 / 568914 / 699644) + тихий слой «металл по дереву» (145122 или 368654). Посадка = 610185 / 610187 / 486294, снизу подложить 179728. Это реальные записи, но **других предметов**. В post.md нельзя писать, что звук записан с изделием.
2. **e) Нет «тика» именно по окрашенной стали.** Ближайшее: 450874 (маленький молоток по металлу), 698136 (щелчок по перилам, контактный микрофон).
3. **Превью, а не оригиналы.** Битрейт 49–252 кбит/с. У 676730 (55 кбит/с) и 610186 (49 кбит/с) он особенно низкий. Для финала лучше оригиналы (нужен бесплатный вход на Freesound, это решает владелец).
4. **Шум** у 104013, 747175, 244242 и 179728: фон −37…−42 дБ. Для ASMR на крупном плане может понадобиться шумоподавление, решать на слух.
5. **Голоса в фоне** у 189470, 518929 и 640141 (дети и разговоры по описанию). Не брать.
6. **Подлинность CC0.** Freesound не проверяет, что загрузивший — автор записи. CC0 здесь — заявление загрузившего. Это общий риск любой CC0-библиотеки.
7. **CC BY**: 618514, 389494, 513571, 863342. Можно взять, если строка атрибуции идёт в описание поста (текст в `ATTRIBUTION.txt`). CC0-альтернативы для b есть, поэтому CC BY не нужны.

---

## 4. Факты для post.md (только внутренние источники)

| # | Утверждение (можно) | Формулировка PL (черновик для Polish Editor) | Источник в репозитории |
|---|---|---|---|
| 1 | Trojak 3D — одно из изделий RIVON (Stopa, Trojak 3D, Trójnik 2D, Mocowanie belek 2) | «Trojak 3D od RIVON» | `studio/CLAUDE.md:11` |
| 2 | RIVON — стальные соединители для деревянных конструкций | «stalowy łącznik do konstrukcji drewnianych» | `studio/CLAUDE.md:6` |
| 3 | Trojak соединяет **столб и две балки** (не три балки) | «słup + dwie belki w jednym węźle» | `studio/RESEARCH/audit_existing_videos.md:90` и `:195`; `studio/IN_PRODUCTION/RVN-0002/idea.md:20`; `videos/rivon_film/layout.json` (поле `notes`, строка 4027: «long beam… end beam… both fill the upper socket space») |
| 4 | Две верхние балки заполняют верхнее гнездо, одна заходит глубже другой (правило монтажа владельца, так показано в визуализации) | лучше не писать в тексте, это видно в кадре | `studio/CLAUDE.md:22`; `videos/weekly/NOTES.md:23`; `videos/rivon_film/layout.json` (notes) |
| 5 | Цвет металла RIVON — RAL 9005 (почти чёрный) | «w kolorze RAL 9005» | `studio/CLAUDE.md:6`; `studio/BRAND/brand_standard.md:15` |
| 6 | В визуализации — шурупы по дереву с острым концом (правило монтажа в роликах) | не как комплектация. Можно «wkręty do drewna», если это видно в кадре | `studio/CLAUDE.md:21`; `videos/weekly/NOTES.md:22` |
| 7 | Ролик — визуализация 3D, звуки — записи других материалов, не изделия | «Wizualizacja 3D. Dźwięki: nagrania materiałów (biblioteki CC0), nie nagranie produktu» | правило `studio/CLAUDE.md:13`; раздел 3 этого досье |

## 5. Что нельзя утверждать

- **Размеры** (сечение 94 мм, гнездо 96 мм, глубина входа 145 мм, шуруп 8×80 мм и т.п.). Они есть в `videos/rivon_film/rivon_config.json`, но там же написано: «Visualisation proposal, NOT an engineering specification» (`rivon_config.json:2`). Это параметры сцены, а не данные изделия.
- **Нагрузки, несущую способность, расчёты**, «wytrzyma…», «dla dachu…».
- **Сертификаты и нормы**: CE, ETA, EN, «atest».
- **Тип покрытия**: «malowanie proszkowe», «ocynk», «antykorozyjne», стойкость к погоде, гарантия. В брендбуке сказано только «RAL 9005, структурированный мат» как визуальное правило (`brand_standard.md:15`). «Powder coat» встречается лишь в комментариях к материалу рендера (`videos/weekly/engine.py:310`), это не характеристика изделия.
- **Марку и толщину стали**, способ нанесения логотипа. «Гравировка» в аудите описывает CAD-визуализацию (`audit_existing_videos.md:88`), а не технологию производства.
- **Комплектацию**: «шурупы в комплекте», их число, размер, тип.
- **Сроки и простоту монтажа**: «w 1 dzień», «weekend», «bez fachowca», «bez pozwoleń».
- «**Bez połączeń ciesielskich** / bez wrębów». В `idea.md` это мотивация для владельца, а не проверенный факт. В тексте поста не писать, пока владелец не подтвердит.
- «Trzy belki» — ошибка ep006.
- Что звук записан с настоящим Trojak 3D или настоящей перголой.
- Цену, доступность, магазин.

## 6. Что не проверено

- **Все звуки на слух.** Тембр, соответствие сцене, посторонние шумы внутри записи и реальный клиппинг в оригиналах подтверждаются только прослушиванием и скачиванием оригинала.
- Оригиналы WAV/FLAC: не скачивались, нужен вход на Freesound.
- Что авторы CC0-записей действительно их авторы (Freesound это не проверяет).
- Запись это или синтез у пака OpenGameArt (на странице не указано).
- Пофайловые лицензии Moodist (Pixabay или CC0).
- Лицензия BBC Sound Effects: страница не прочитана.
- Условия Sonniss «с первоисточника»: прочитан только пересказ rekkerd.org, сайт sonniss.com из контейнера отдаёт 403.
- Технические данные Trojak 3D (размеры, сталь, покрытие, нагрузки): во внутренних источниках их нет, нужен владелец или документация производителя.
