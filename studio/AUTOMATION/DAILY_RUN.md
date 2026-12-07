# Ежедневный запуск студии RIVON (runbook для запланированной задачи)

Читать вместе с `studio/CLAUDE.md` и `studio/PRODUCTION_MANUAL.md`. Всё, что не описано здесь, решается по ним.

## 0. Подготовка сессии (каждый запуск — новая облачная сессия)
1. `add_repo(Yahor777, rivon-farm, push)` → `git clone --depth 50 … /home/claude/rivon-farm`.
2. `python3 studio/AUTOMATION/studio_db.py lock production --owner "<дата время>"`. Если занято свежим локом (< 6 ч) — завершить запуск с коротким отчётом.
3. Прочитать `studio/AUTOMATION/phase.json`:
   - `"phase": "pilot"` — производим только ролики с пометкой PILOT (`studio_db.py next` отдаёт их первыми), максимум 1 новый ролик за запуск, качество важнее скорости.
   - `"phase": "daily"` — норма 2 ролика в день (третий — если есть мощность), резерв READY 5–7 дней.
   Фазу меняет только владелец (его сообщение в чате → правка phase.json).

## 1. Доставка и завершение (сначала то, что уже в работе)
Для каждого ролика в стадиях FINAL_RENDER / AUDIO_MIX / QA:
- рендер готов (ветка `out/<ID>` или релиз) → сведение звука → QA → пакет READY (см. ниже);
- рендер упал → продолжить с места остановки (кадры в `frames/*`), не более 3 попыток, иначе REWORK с причиной.

## 2. Новые ролики
`studio_db.py next --n <норма>` → для каждого:
IDEA (8 вопросов) → RESEARCH (досье + `studio_db.py source`) → SCRIPT (PL, одна мысль, хук 0–2 с; Polish Editor — отдельный субагент) → STORYBOARD (3–8 кадров 540×960, смотреть Read) → ASSET_CHECK → ANIMATIC → PREVIEW (≥ 5 полноразмерных кадров) → REVIEW (независимый субагент) → FINAL_RENDER (ферма `render-weekly.yml`, ветка `weekly/<ID>` с `run.json`; движок `videos/weekly/engine.py` можно расширять, геометрию RIVON не трогать).
Стадии фиксировать `studio_db.py stage <ID> <STAGE> --note …`, файлы — `studio/IN_PRODUCTION/<ID>/`.

## 3. Голос (Akademia, Detail, Projects — по сценарию; ASMR/Motion — без голоса)
Локально, по `studio/AUTOMATION/voice/README.md` (VoxCPM2, голос марки `AUDIO_LIBRARY/voice/rivon_voice.json`):
- одно предложение на вызов, один процесс на задание (`run_batches.sh … 1`);
- подача: стиль из `rivon_voice.json` → `style`, допускается подстройка под смысл фразы (вопрос, вывод), без театральности;
- проверка: `check_voice.py` (WER ≤ 0.08 без учёта омофонов, язык pl ≥ 0.98) и `spk_sim.py` (≥ 0.88 к эталону); не прошло — перегенерировать с другим seed (до 3 раз).
- Субтитры — по таймингам предложений (и слов из Whisper), Manrope, безопасные зоны из brand_standard.

## 4. Монтаж и графика
Remotion (`studio/MOTION_LIBRARY/remotion`, только `--concurrency=1`), финал — вариант A/B/C из `EndCards.tsx` поверх последнего кадра, звуковая подпись из `AUDIO_LIBRARY/signature/`. FFmpeg: 1080×1920, 30 fps, H.264 CRF 16–18, AAC 192k, −14 LUFS, TP ≤ −1.5.

## 5. QA (обязательно отдельный субагент-рецензент, не исполнитель)
Технические проверки: ffprobe, blackdetect/freezedetect, ebur128, контактный лист + кадры в стыках деталей и переходах (смотреть Read), транскрипция голоса против сценария, безопасные зоны титров. Оценка по шкале 100 → `studio_db.py qa <ID> reviewer '<json>' READY|REVIEW|REWORK`. READY только ≥ 90 и без безусловных причин отказа. Звук на слух Claude не оценивает — писать об этом честно.

## 6. Пакет READY
`studio/READY/<ID>/` и ноутбук `~/Movies/RIVON_MEDIA_STUDIO/READY/<ID> <tytuł>/` (device_commit_files): mp4, cover.jpg, captions.srt, post.md (PL: заголовок, Instagram, Facebook, TikTok, YouTube Shorts title+description, хэштеги, пометка «wizualizacja», метка AI-голоса для TikTok/Meta), sources.md, qa_report.md. Тяжёлые файлы в git не коммитить (только пути/хэши), финальные mp4 — релиз GitHub `studio-<ID>`.
Ничего не публиковать в соцсетях.

## 7. Завершение запуска
- `studio_db.py report` → `studio/LOGS/<дата>.md`, коммит и push в main (studio.db, логи, исходники).
- `studio_db.py unlock production`.
- PushNotification (≤ 200 знаков): что готово в READY, что в работе, проблемы. Если ничего не сдвинулось — без пуша.
- Ноутбук недоступен → файлы остаются в релизе, доставка в следующий запуск.
