# Серия xmas — рабочее состояние для следующих запусков (обновляет каждый запуск)

## Счёт: READY 1/14 (на 23.12 ≈17:00 Варшава, запуск 13:41)

| Слот | ID | Название | Стадия | Где | Что дальше |
|---|---|---|---|---|---|
| ✅ | RVN-0018 | Drewno i stal z bliska (Motion/ASMR, 495 f) | **READY 90** (QA 82 → 86 → 89 → REWORK → звук по дорожкам → 90) | `READY/RVN-0018`, ветка `ready/RVN-0018` (mp4 + пакет) | на ноутбук не доставлен (облако без доступа) — доставит запуск с ноутбуком / владелец берёт из ветки |
| 1 | RVN-0008 | Od łącznika do całej pergoli (Motion, одно движение, 420 f = 14 с) | FINAL_RENDER (pre-final NO-GO 80 → правки 1–10 → контроль GO, прогноз 90–91) | ферма `studio/RVN-0008-X08` → `studio-out/RVN-0008-X08` (старт ≈17:00 Варшава, ≈2,5–3 ч) | `AUTOMATION/assemble_x08.sh /home/claude/x08final RVN-0008-X08` → `qa_check.py` → независимый финальный QA r1 (пункты `IN_PRODUCTION/RVN-0008/review_preview.md`, оба раздела) → READY. Пост — `polish_edit.md` («Od łącznika do całej pergoli»; фразу «kończymy nad całym ogrodem» сверить с финалом 3/4 с высоты ≈2,9 м) |
| — | RVN-0013 | Gdzie są łączniki w gotowej pergoli? | **REWORK** (79 → 82 → 87) | `IN_PRODUCTION/RVN-0013/qa_report_r3.md` | резерв: грань Mocowanie f395–420 средне-серая, перечень названий f499–574 на белой стене (контраст 1,4–1,6), изломы скорости f244–248 / f283–288, свес кровли на перголе f482–488. Переделка = перерендер ≥ частей; брать, только если конвейер простаивает |
| 2 | RVN-0003 | Jeden system, cztery konstrukcje | ждёт | нужны односкатные крыши на деталях dach | STL: `videos/rivon_film/cad_roof/` |
| 3 | RVN-0022 | навес для машины, односкатная крыша | ждёт | то же | |
| 4+ | RVN-0006/0016/0012/0002 | сборка (Motion) | IDEA | нужен «движок сборки» в среде xmas | см. ниже — **следующий большой шаг**: один движок → 4 ролика |
| — | RVN-0010/0020/0004/NEW/0007 | Projects/Detail с голосом | IDEA | голос VoxCPM2 (README) | |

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
