# Серия xmas — рабочее состояние для следующих запусков (обновляет каждый запуск)

## Счёт: READY 0/14 (на 23.12 08:15, запуск 06:41)

| Слот | ID | Название | Стадия | Где | Что дальше |
|---|---|---|---|---|---|
| 1 | RVN-0013 | Gdzie są łączniki w gotowej pergoli? (Detail, без голоса, **620 f = 20,67 с**) | FINAL_RENDER r3 (QA r1 79, **QA r2 82** → правки круга 3 сделаны; это ПОСЛЕДНИЙ круг — не прошло ≥90 → REWORK) | ферма `studio/RVN-0013-X13v3` → `studio-out/RVN-0013-X13v3` (старт 06:35 UTC, ≈2,5 ч) | `AUTOMATION/assemble_x13.sh /home/claude/x13final` → `qa_check.py` → независимый QA r3 (короткий: пункты `IN_PRODUCTION/RVN-0013/qa_report_r2.md`, f221–300, f395–470, f470–620) → READY |
| 2 | RVN-0018 | Drewno i stal z bliska (Motion/ASMR, 495 f) | FINAL_RENDER r2 (**final QA r1 82** → правки сделаны: блик a/b по линии зеркала, b перекадрирован, свет в устье 3, торец, стол, газон; «тук» f305, шорох −4,5 dB, птицы −9 dB у «тука», логотип с f436, S1 14,60 с, мягче фейды) | ферма `studio/RVN-0018-X18v2` → `studio-out/RVN-0018-X18v2` (старт 07:09 UTC) | `AUTOMATION/assemble_x18.sh /home/claude/x18final` → qa_check → QA r2 (пункты `IN_PRODUCTION/RVN-0018/qa_report.md`) → READY |
| 3 | RVN-0008 | Od detalu do całości (Motion, одно движение, 420 f) | STORYBOARD | доски 23.12: `X08` (сцена не менялась, кроме сатинового RAL 9005 у перголы) | **Сначала отличить от RVN-0013**: финал сейчас почти тот же кадр (белый дом, пергола на плитке, высокий 3/4). Сделать настоящий золотой час/вечер (солнце 5–8°, тёплые окна, фонарь горит, длинные тени), другой дом (тёмный/деревянный фасад или угол дома), финал ниже и с другой стороны. Потом 5 полноразмерных кадров → pre-final ревью → ферма. Монтаж готов: `src/X08.tsx` (только логотип с f372), `AUTOMATION/assemble_x08.sh WORKDIR BRANCH` |
| 4 | RVN-0003 | Jeden system, cztery konstrukcje | ждёт | нужны односкатные крыши на деталях dach | STL: `videos/rivon_film/cad_roof/` |
| 5 | RVN-0022 | навес для машины, односкатная крыша | ждёт | то же | |
| 6+ | RVN-0006/0016/0012/0002 | сборка (Motion) | IDEA | нужен «движок сборки» в среде xmas | см. ниже |
| — | RVN-0010/0020/0004/NEW/0007 | Projects/Detail с голосом | IDEA | голос VoxCPM2 (README) | |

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
