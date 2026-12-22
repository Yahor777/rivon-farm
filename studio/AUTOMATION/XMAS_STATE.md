# Серия xmas — рабочее состояние для следующих запусков (обновляет каждый запуск)

## Счёт: READY 0/14 (на 22.12 23:00)

| Слот | ID | Название | Стадия | Где | Что дальше |
|---|---|---|---|---|---|
| 5→1 | RVN-0013 | Gdzie są łączniki w gotowej pergoli? (Detail, без голоса) | FINAL_RENDER на ферме | ветка `studio/RVN-0013-X13` → выход `studio-out/RVN-0013-X13` (shot.mp4) | сборка Remotion (`RVN0013`), микс, QA, READY |
| 3→2 | RVN-0018 | Drewno i stal z bliska (Motion/ASMR) | STORYBOARD/PREVIEW | превью `studio/RVN-0018-X18p` (очередь фермы); полноразмерные кадры — локально | ревью превью → финал на ферме |
| 7→3 | RVN-0008 | Od łącznika do całej pergoli (Motion, одно движение) | STORYBOARD | сцена X08 написана; доски проверить | доски → превью → ревью → финал |
| 1 | RVN-0003 | Jeden system, cztery konstrukcje | ждёт | нужны односкатные крыши на деталях dach | STL готовы: `videos/rivon_film/cad_roof/` |
| 2 | RVN-0022 | навес для машины, односкатная крыша | ждёт | то же | |
| 4,9,12,14 | RVN-0006/0016/0012/0002 | сборка (Motion) | IDEA | нужен «движок сборки» в среде xmas | см. ниже |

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
