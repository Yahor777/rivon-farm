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
IDEA (8 вопросов) → RESEARCH (досье + `studio_db.py source`) → SCRIPT (PL, одна мысль, хук 0–2 с; Polish Editor — отдельный субагент) → **SCRIPT_APPROVAL** → STORYBOARD (3–8 кадров 540×960, смотреть Read) → ASSET_CHECK → ANIMATIC → PREVIEW (≥ 5 полноразмерных кадров) → REVIEW (независимый субагент) → FINAL_RENDER (ферма `render-weekly.yml`, ветка `weekly/<ID>` с `run.json`; движок `videos/weekly/engine.py` можно расширять, геометрию RIVON не трогать).
Стадии фиксировать `studio_db.py stage <ID> <STAGE> --note …`, файлы — `studio/IN_PRODUCTION/<ID>/`.

Ролики в стадии ON_HOLD не трогать (ждут данных от руководства); возобновляет только владелец.

### 2a. Согласование сценария (обязательно, правило владельца 09.12.2026)
После SCRIPT: документ на согласование (Docs-артефакт, если доступен; иначе `IN_PRODUCTION/<ID>/script_for_approval.md` + SendUserFile) на русском с польским текстом: что меняется/о чём ролик; таблица голоса (время · PL · перевод); таблица сцен (что в кадре · текст на экране · цифры); факты и источники; вопросы к руководству. Отправить владельцу (ссылка/файл + PushNotification), `studio_db.py stage <ID> SCRIPT_APPROVAL`, и дальше этот ролик НЕ двигать. Продолжать только когда есть `IN_PRODUCTION/<ID>/SCRIPT_APPROVED.md` (пишет сессия, получившая одобрение владельца: дата, цитата, версия сценария, ответы на вопросы). Правки руководства → новая версия сценария и снова на согласование. Пока ждём — работать над другими роликами (не больше 3 сценариев одновременно в ожидании).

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

## 6. Пакет READY (облако; ноутбук не нужен)
`studio/READY/<ID>/` в git — только лёгкие файлы: post.md (PL: заголовок, Instagram, Facebook, TikTok, YouTube Shorts title+description, хэштеги, «wizualizacja 3D», «Głos: AI» и пометка включить метку ИИ на площадке), captions.srt, sources.md, qa_report.md, package.json `{"id","title","release":"studio-<ID>-final","files":[…]}`.
Видео и обложка — в релизе GitHub `studio-<ID>-final` (`<ID> <tytuł>.mp4`, `cover.jpg`, а также все файлы пакета).
Владельцу: SendUserFile (mp4 + cover) в запуске и PushNotification. На ноутбук файлы кладёт отдельная задача «RIVON: доставка на ноутбук» (каждые 2 часа, когда ноутбук включён) в `~/Movies/RIVON_MEDIA_STUDIO/READY/<ID> <tytuł>/`.
Ничего не публиковать в соцсетях.
Если создание релиза отклонено (HTTP 403 — в некоторых типах сессий релизы запрещены), тот же набор файлов пушится в ветку `ready/<ID>` (видео до 100 МБ), а в package.json пишется `"branch": "ready/<ID>"`. Задача доставки проверяет и релизы `studio-<ID>-final`, и ветки `ready/*`.

## 7. Завершение запуска
- `studio_db.py report` → `studio/LOGS/<дата>.md`, коммит и push в main (studio.db, логи, исходники).
- `studio_db.py unlock production`.
- PushNotification (≤ 200 знаков): что готово в READY, что в работе, проблемы. Если ничего не сдвинулось — без пуша.

## Владелец работает в чате
Если в `IN_PRODUCTION/<ID>/OWNER_CHAT.lock` есть файл моложе 48 ч — этот ролик ведётся в чате с владельцем: не рендерить, не собирать, не проверять и не отправлять его; брать следующий по очереди. Чатовая сессия, держащая `lock production` дольше 5 ч, обновляет его (`studio_db.py lock production` заново), чтобы он не устарел.
