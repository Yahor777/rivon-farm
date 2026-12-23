# Серия xmas — рабочее состояние для следующих запусков (обновляет каждый запуск)

## Счёт: READY 2/14 (на 23.12 23:15 Варшава, запуск 20:41)

| Слот | ID | Название | Стадия | Где | Что дальше |
|---|---|---|---|---|---|
| ✅ | RVN-0018 | Drewno i stal z bliska (Motion/ASMR, 495 f) | **READY 90** | `READY/RVN-0018`, ветка `ready/RVN-0018` | на ноутбук не доставлен (облако без доступа) |
| ✅ | RVN-0008 | Od łącznika do całej pergoli (Motion, 420 f) | **READY 90** (финальный QA 85 → 89 → 90: звук по дорожкам `mix_stems.py` вместо build_mix — loudnorm ушёл в динамический режим; S1 `--sig-at 12.24`; логотип −16 px; правки поста) | `READY/RVN-0008`, ветка `ready/RVN-0008` | на ноутбук не доставлен |
| 1 | RVN-0016 | Rama pergoli składa się w powietrzu (Motion, 450 f) | **FINAL_RENDER** (pre-final NO-GO 78 → правки → контроль GO, прогноз 90–91) | ферма `studio/RVN-0016-X16` → `studio-out/RVN-0016-X16` (старт 23:06 Варшава, ≈3 ч) | `AUTOMATION/assemble_x16.sh /home/claude/x16final RVN-0016-X16` → `qa_check.py` → независимый финальный QA r1 (пункты `IN_PRODUCTION/RVN-0016/review_preview.md`, оба раздела; контроль: на f1 за рукавом Trojak газон/гравий, на f450 видны все 4 Stopa, кромка террасы ≥ 80 px над знаком) → READY. Пост — `IN_PRODUCTION/RVN-0016/polish_edit.md` («Rama pergoli składa się w powietrzu») |
| 2 | RVN-0006 | Pergola od zera (Motion/таймлапс, 450 f) | STORYBOARD (сцена X06 v1, доски 360×640) | `xmas_shots.py` X06, `IN_PRODUCTION/RVN-0006/script.md` (раздел «Статус v1» — что не готово) | поправить финальную позу (пергола срезана справа на f450), foley_x06/X06.tsx/assemble_x06/polish_edit по образцу X16 → превью на ферме (после X16 финала — ферма занята до ≈02:00) → pre-final ревью → финал |
| — | RVN-0013 | Gdzie są łączniki w gotowej pergoli? | **REWORK** (79 → 82 → 87) | `IN_PRODUCTION/RVN-0013/qa_report_r3.md` | резерв, брать только при простое |
| 3 | RVN-0003 | Jeden system, cztery konstrukcje | ждёт | нужны односкатные крыши на деталях dach | STL: `videos/rivon_film/cad_roof/` |
| 4 | RVN-0022 | навес для машины, односкатная крыша | ждёт | то же | |
| 5+ | RVN-0012/0002 | сборка (Motion) | IDEA | движок сборки теперь есть: `x16_offsets/x16_animate` (синхронно) и `x06_offsets/x06_animate` (последовательно, со Stopa и столбами) | новые окружение, свет, камера; не повторять X16/X06 |
| — | RVN-0010/0020/0004/NEW/0007 | Projects/Detail с голосом | IDEA | голос VoxCPM2 (README) | |

Уроки 23.12 (вечерний запуск):
- Движок сборки в xmas-сцене: каждая деталь (INST_<id> из layout.json, брус, SCREW_###) ключуется на КАЖДЫЙ целый кадр в окне A.start−2…A.end+2 (`x16_animate`), имена — в `XLIN`, wood_scenes делает их кривые LINEAR (иначе ease_all → Безье, motion blur неверен). Для досок `frames.py` передавать `--end 450`, иначе ключи только у первого кадра.
- Направления сборки брать из `engine.schedule()`: Trojak C1/C2 едут +Y, C3/C4 −Y (на концы длинных балок); торцевые балки вдоль +X (не больше 0.45 м, при 0.60 задевают рукав C1/C4 на 3 мм); правая половина сводится по X на 0.8; рама опускается; Mocowanie и стропила сверху; шурупы вдоль `axis_to_timber`. Рецензент проверял пересечения скриптом по STEP на всех полукадрах — 0.
- Камера: точка, где x, y и z разворачиваются одновременно (WP150 в X16 r1), даёт рывок даже с mono=True — делать монотонные отъезды. Задние столбы не ставить ровно за коннектором на диагонали камеры. Кашпо/предметы за чёрной деталью в хуке читаются как её продолжение.
- Фундамент под Stopa — светлый бетон (val ≥ 2.2), иначе читается как лишняя стальная плита.
- Сведение без голоса: всегда `mix_stems.py` (статическое усиление), `--tp -2.0` (после AAC −2.3 dBTP); S1 `--sig-at = (logo_frame + 5.2)/30`.

Уроки 23.12 (дневной запуск):
- Звук Motion без голоса: `loudnorm` до −14 LUFS с лимитером сплющивает «тук» до уровня шороха/птиц. Решение — `AUTOMATION/audio/mix_stems.py`: подложка (атмосфера + шорох, ограничена PLR 9 dB в `foley_x18.py`) нормализуется отдельно, удар и S1 кладутся ПОСЛЕ, с фиксированными пиками; удар — мягкое насыщение (`--hit-drive 4`), чтобы в полосе 300–3000 Гц энергия кадра была выше всего остального.
- Окружение: рецензент считает повтором тот же `polish_house` (сетка окон), ту же плитку `large_floor_tiles_02`, `island_tree_02` в той же роли и тот же финал «высокий 3/4, дом за перголой». В X08: бунгало `polish_house(H=3.1, tint, lit)`, брусчатка `interlocking_concrete_pavers` (scale 2,4), кольца деревьев вместо `far_belt` («гладкие холмы»), изгороди 4,5 м за заборами (иначе с высоты >3,5 м видно пустое поле).
- `flight_path(..., mono=True)` обязательно, когда последние точки близко (иначе перелёт и разворот у логотипа).
- Локально только ОДИН Blender за раз (два полноразмерных процесса + доски = OOM при 7 ГБ). Удаление `rm -rf` каталогов в /home/claude блокируется — новые каталоги для каждой партии досок.
- Угол террасы/бордюра — ≥ 80 px над словесным знаком (логотип y 1330–1460), газон под логотипом ≤ 30–35 %.
- Для сборочных роликов (0006/0016/0012/0002): у владельца уже есть 18 эпизодов weekly (`videos/weekly`, ep001–018, доставлены 03–xx.12: студия MBD, сады, макро, таймлапс + carport). Брать из `engine.py` только проверенные позы/расписание сборки, а окружение, свет и камеру — новые, в стиле xmas (`xmas_shots.py`), иначе повтор.

Изменения 23.12 в общем коде: `flight_path(..., mono=True)` — Fritsch–Carlson ограничение касательных (без перелёта после длинного участка; по умолчанию выключено, X18/X08 не меняются); `powder_coat(neutral=2)` — Specular 0.20, roughness 0.40–0.48 (раньше строка 430 перетирала Specular на 0.42 → серое небо на верхних гранях). Блик на чёрной грани виден, только если источник стоит на «зеркальной» высоте/позиции относительно камеры (z_light ≈ 2·z_грани − z_камеры, x_light ≈ 2·x_нужной_точки − x_камеры); энергия 9–20 (×AREA_SCALE), иначе грань становится сланцево-серой. Звук: `build_mix.py --tp -2.0` (AAC добавляет ≈0,3 dB к TP); после Remotion — ремукс с цветовыми тегами bt709 (в assemble_*.sh).
Инструменты для досок: `AUTOMATION/tools/frames.py` (одна сборка сцены — много кадров; копия: `AUTOMATION/tools/frames.py`, `poses.py` (позы камеры + проекции), `probe.py` (габариты + tags)) — `blender -b -P frames.py -- X13 1,250,620 OUTDIR 540 960 16`.

Уроки ревью этой ночи: камера — `flight_path()` (пол скорости, но учитывать, что он сдвигает прибытие к точкам: окна меток брать из `--tags`); не держать текст поверх неба без тени; метки ≥ 1,2 с полной видимости; цветы-«флоретки» sprig_ball вблизи выглядят как бумага — без цветов; `wood()` по умолчанию рисует метки мелом на торцах (`end_dust=False` для мебели); пылинки `sawdust` читаются как рис; RAL 9005 крупно — `powder_coat_macro()`, без широких бликов; склейки в одном прогоне — `baked_camera(cuts=...)` + `XCUTS` (motion blur не мажет).

## Как устроено (быстрый старт)
- Blender 5.2.3: `gh api -H "Accept: application/octet-stream" repos/Yahor777/rivon-farm/releases/assets/827590052 > b.tar.xz` (gh release download не работает — GraphQL запрещён), распаковать в `/home/claude/tools/blender`.
- Ассеты Poly Haven: `python3 studio/AUTOMATION/ph_get.py studio/SCENES/akademia_wood/assets.txt /home/claude/ph_cache` (5 с).
- Сцены серии: `studio/SCENES/akademia_wood/xmas_shots.py` (исполняется внутри `wood_scenes.py`, общие хелперы): X13, X18, X08. Камера — `flight_path()` (один сплайн, скорость с полом 20 %, мягкая остановка) + `baked_camera()`; газон `varied_lawn()+tame_bounce()` (без зелёных стен), травинки `lawn_blades_v()`, горизонт `far_belt()` + деревья.
- Доски: `blender -b -P studio/SCENES/akademia_wood/wood_scenes.py -- --shot X13 --start F --still --w 540 --h 960 --spp 16 --out DIR` (≈1–1,5 мин/кадр на 2 CPU; 1080 при 32 spp ≈ 6 мин). Метки: `--tags out.json` (проекции 3D-точек).
- Ферма: ветка `studio/<name>` с `run.json` (`script`, `args` "--shot X13", start/end, parts 20, w/h, spp). Выход: `studio-out/<name>/shot.mp4`. Отмена прогона через API даёт 403 — не запускать лишнего. Одновременно 20 задач: второй прогон ждёт.
- Монтаж: Remotion `studio/MOTION_LIBRARY/remotion` (`npm ci`; `src/X13.tsx`, композиция `RVN0013`; в `public/rvn0013/` положить `shot.mp4`, `tags.json`, `mix.wav`; `public/rvn0001/*.json` — заглушки, чтобы собирался Pilot1). Рендер `npx remotion render RVN0013 out.mp4 --concurrency=1`.
- Звук без голоса: `AUTOMATION/audio/ambience_bed.py` (Moodist: `git clone --depth 1 --filter=blob:none --sparse https://github.com/remvze/moodist` + `sparse-checkout set public/sounds/animals public/sounds/nature`), `foley_x18.py`; затем `build_mix.py --voice <тишина> --sfx bed.wav --sfx-db 0 --signature AUDIO_LIBRARY/signature/S1_stal_i_drewno.wav --sig-at <логотип/30> --dur <длительность>`.
- RVN-0013: логотип с кадра 452 → `--sig-at 15.07`, длительность 16,5 с; вжухи `--whoosh 0.0:2.0 --whoosh 5.0:7.0 --whoosh 12.6:14.6`.
- Скорость камеры проверять оптическим потоком только по текстурным пикселям (`/tmp`-скрипт: Farneback + маска градиента) — медиана по всему кадру даёт ложные «остановки» на небе.

## Движок сборки (для 0006/0016/0012/0002)
`videos/weekly/engine.py`: проверенная сборка той же перголы (layout.json), «часы» 0..960, `schedule()`, `item_pose(it, f)`. План: в xmas-сцене строить пергола через engine, позы запекать ключами по кадрам (рендер на ферме — каждый кадр отдельным процессом).
