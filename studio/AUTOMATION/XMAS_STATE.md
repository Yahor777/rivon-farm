# Серия xmas — рабочее состояние для следующих запусков (обновляет каждый запуск)

## Счёт: READY 0/14 (на 23.12 01:00)

| Слот | ID | Название | Стадия | Где | Что дальше |
|---|---|---|---|---|---|
| 1 | RVN-0013 | Gdzie są łączniki w gotowej pergoli? (Detail, без голоса, 560 f = 18,67 с) | FINAL_RENDER r2 (QA r1 = 79 REVIEW, правки сделаны) | ветка `studio/RVN-0013-X13` → `studio-out/RVN-0013-X13` | `AUTOMATION/assemble_x13.sh /home/claude/x13final` → `qa_check.py` → независимый QA r2 (короткий: проверить пункты `IN_PRODUCTION/RVN-0013/qa_report.md`) → READY |
| 2 | RVN-0018 | Drewno i stal z bliska (Motion/ASMR, 495 f) | FINAL_RENDER (после NO-GO и правок r2) | ветка `studio/RVN-0018-X18` → `studio-out/RVN-0018-X18` | `AUTOMATION/assemble_x18.sh` → qa_check → QA (проверить `IN_PRODUCTION/RVN-0018/review_preview.md`) → READY |
| 3 | RVN-0008 | Od łącznika do całej pergoli (Motion, одно движение, 420 f) | STORYBOARD | сцена X08 + превью `studio-out/RVN-0008-X08p` (до правок концовки) | полноразмерные кадры → ревью → финал; нужен Remotion-монтаж (как X18: только логотип) и `ambience_bed.py` |
| 4 | RVN-0003 | Jeden system, cztery konstrukcje | ждёт | нужны односкатные крыши на деталях dach | STL: `videos/rivon_film/cad_roof/` |
| 5 | RVN-0022 | навес для машины, односкатная крыша | ждёт | то же | |
| 6+ | RVN-0006/0016/0012/0002 | сборка (Motion) | IDEA | нужен «движок сборки» в среде xmas | см. ниже |
| — | RVN-0010/0020/0004/NEW/0007 | Projects/Detail с голосом | IDEA | голос VoxCPM2 (README) | |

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
