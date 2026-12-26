# RVN-0062 «Krokiew równo z belką» — польская редактура голоса и пакет поста (Polish Editor, 26.12.2026)

Прочитано: `script.md` v1 (голос, кадры, факты), `idea.md`, `AUDIO_LIBRARY/voice/rivon_voice.json` (метод v3: ключевое слово в конце фразы, 2 блока по 2 предложения, 4–6 с на блок при ≈ 145 сл/мин). Начала голосов сверены по `READY/*/captions.srt` (0001 «Zanim», 0004 «Pusty», 0005 «Tego», 0007 «Wkopany», 0010 «Wieczór», 0061 «Masz»; в 0002/0006/0008/0012/0016/0018 голоса нет). Хэштеги и заголовки YT сверены по `READY/*/post.md`.

## §1. Что изменено и почему

1. **Логика «Dlatego» (главная правка).** В v1 сценария «Dlatego góra krokwi wychodzi równo z belką» стояло сразу после «Łącznik jest przykręcony od wewnętrznej strony belki». На слух это значит: «верх вровень, потому что łącznik стоит с внутренней стороны». Это неверно. Верх krokwi вровень с belką потому, что krokiew не лежит сверху на belce, а сидит в łączniku на её высоте. **Решение: предложения 3 и 4 поменяны местами.** Теперь «Dlatego…» идёт сразу за «…wchodzi w łącznik Mocowanie belek 2» и опирается на него, то есть причина и следствие стоят рядом. Фраза про внутреннюю сторону ушла в конец и звучит как практическое правило монтажа. Такой ролик и стоит переслать тому, кто собирает перголу (`idea.md` п. 5).
2. **«Wchodzi z góry» → «Od góry wchodzi».** Начало «Wchodzi» даёт сочетание [fx] в начале фразы, и TTS может проглотить «w». Тогда получится «Chodzi…», а это уже другой смысл. Фраза, которая начинается с гласной («Od»), читается мягче. «Od góry» точнее, чем «z góry»: это сторона, с которой входит krokiew, и нет оттенка «z góry» = «заранее». Ключевое слово, название изделия, по-прежнему стоит в конце.
3. **«Łącznik jest przykręcony od wewnętrznej strony belki» → «Łącznik przykręcasz po wewnętrznej stronie belki».**
   - «Po wewnętrznej stronie» говорит, *где* стоит деталь. «Od wewnętrznej strony» можно понять как направление, откуда закручены шурупы. Ту же формулу уже использовали посты серии (RVN-0004: «po wewnętrznej stronie belek»).
   - «Przykręcasz» (ty-форма) — так плотник объясняет другу, как в RVN-0005 («zabezpiecz») и RVN-0061 («bierzesz»). Смысл тот же: правило монтажа владельца, łącznik на внутренней грани. Новых утверждений нет.
   - Фраза стала на 3 слога короче (16 → 13). Без этого v2 выходил ≈ 6,4 с, то есть больше предела в 6 с.
4. **Не менял:** «Ta krokiew nie leży na belce.» Это живое начало: «ta» указывает на krokiew, которая в этот момент входит в кадр. В серии голос с «Ta» ещё не начинался. «Tego miejsca» (0005) — другое слово, и строится та фраза иначе. «Góra krokwi wychodzi równo z belką» тоже оставлено: «wychodzi równo» — естественное слово плотника. Повтор «od góry / góra» здесь работает на мысль («сверху → поэтому верх вровень»).
5. **Формы слов проверены:** krokiew (им.), krokwi (род. ед.), na belce (предл.), z belką (твор.), stronie belki (род.). Название изделия не склоняется: «w łącznik Mocowanie belek 2», склоняется только «łącznik».
6. **Нет** цифр (кроме «2» в названии), размеров, нагрузок, цен, сроков, гарантий, сравнений, «najlepszy / idealny», рекламных и ИИ-штампов.

**Резервы.** Если v2 выйдет длиннее 6,2 с, заменить «wychodzi» на «jest»: «Dlatego góra krokwi jest równo z belką.» (−2 слога). Если модель странно ударит начальное «Od», взять «Wchodzi od góry w łącznik Mocowanie belek dwa.» (тот же смысл, проверить начальное [fx]). Если меняется текст голоса, меняются и субтитры.

## §2. Финальный текст

| блок | # | PL — субтитры | PL — для TTS (как произносится) | слов | RU |
|---|---|---|---|---|---|
| v1 | 1 | Ta krokiew nie leży na belce. | Ta krokiew nie leży na belce. | 6 | Это стропило не лежит на балке. |
| v1 | 2 | Od góry wchodzi w łącznik Mocowanie belek 2. | Od góry wchodzi w łącznik Mocowanie belek dwa. | 8 | Оно сверху входит в соединитель Mocowanie belek 2. |
| v2 | 3 | Dlatego góra krokwi wychodzi równo z belką. | Dlatego góra krokwi wychodzi równo z belką. | 7 | Поэтому верх стропила выходит вровень с балкой. |
| v2 | 4 | Łącznik przykręcasz po wewnętrznej stronie belki. | Łącznik przykręcasz po wewnętrznej stronie belki. | 6 | Соединитель прикручиваешь с внутренней стороны балки. |

**Написание для TTS:** «Mocowanie belek dwa» (именительный, «dwa», а не «druga» и не «dwie»), без цифры. В субтитрах и постах — «Mocowanie belek 2».

### Задания синтеза (метод v3, без стилевых префиксов)
```json
[
  {"id": "v1", "text": "Ta krokiew nie leży na belce. Od góry wchodzi w łącznik Mocowanie belek dwa."},
  {"id": "v2", "text": "Dlatego góra krokwi wychodzi równo z belką. Łącznik przykręcasz po wewnętrznej stronie belki."}
]
```

### Длительность (оценка)
| блок | слов | слогов | при 145 сл/мин | при 4,8 слог/с + пауза 0,35 с | место в монтаже |
|---|---|---|---|---|---|
| v1 | 14 | 9 + 14 = 23 | ≈ 5,8 с | ≈ 5,15 с | 0,40 → ≈ 5,55 с |
| v2 | 13 | 14 + 13 = 27 | ≈ 5,4 с | ≈ 5,95 с | ≈ 5,90 → ≈ 11,9 с |

- Оба блока в рамке 4–6 с. Пауза между блоками 0,30–0,38 с (`assembly`).
- В сценарии v2 стоит ≈ 5,8–11,0 с, поэтому голос может зайти в кадр C на ≈ 0,9 с. Это не страшно: логотип с f435 (14,5 с), запас после голоса ≥ 2,5 с. Если важно закончить к 11,0 с, использовать резерв «jest» (§1).
- Синхрон: «Mocowanie belek 2» звучит ≈ 4,2–5,5 с, на конце макро A и начале подъёма. «Równo z belką» звучит ≈ 8,0–8,8 с, когда в кадре B верх рамы — одна плоскость. Krokiew садится в łącznik ≈ f40 (1,3 с), под фразу 1, и «tuk» приходится на «nie leży na belce». Смысл от этого только яснее.

## §3. Субтитры (≤ 2 строк × ≤ 32 знаков)
Склейка карточек дословно равна тексту голоса (в субтитрах «2»), проверено Python. Однобуквенные слова («w», «z») не стоят в конце строки. Название изделия не разрывается.

| карточка | блок | строка 1 (знаков) | строка 2 (знаков) | ≈ время, с | ≈ кадры |
|---|---|---|---|---|---|
| 1 | v1 | Ta krokiew nie leży na belce. (29) | — | 0,40–2,40 | 12–72 |
| 2 | v1 | Od góry wchodzi w łącznik (25) | Mocowanie belek 2. (18) | 2,55–5,60 | 77–168 |
| 3 | v2 | Dlatego góra krokwi (19) | wychodzi równo z belką. (23) | 5,90–8,95 | 177–269 |
| 4 | v2 | Łącznik przykręcasz (19) | po wewnętrznej stronie belki. (29) | 9,10–12,10 | 273–363 |

Окончательные тайминги берутся из пословной разметки Whisper выбранного дубля.

## §4. Риски произношения (проверить по транскрипту и на слух)
- **«krokwi»** [ˈkrɔkfi] — главный риск. Можно услышать или Whisper запишет «krowi» («коровий»). Проверить, что [k] перед [f] звучит.
- **«krokiew»** [ˈkrɔkjɛf] — конечное -ew оглушается в [f], это норма. Ошибки: «krokie», «krokiej».
- **«Mocowanie belek dwa»** [mɔt͡sɔˈvaɲɛ ˈbɛlɛk dva] — не «belka / belki», не «drugie / dwie». В транскрипте «dwa» и «2» считать совпадением.
- **«w łącznik»** [v ˈwɔnt͡ʂɲik] — «w» легко проглатывается перед ł. Пропуск в транскрипте отметить, но если на слух предлог есть, это не ошибка.
- **«wewnętrznej»** [vɛˈvnɛntʂnɛj] — самый тяжёлый кластер «-ntrzn-». Ошибки: «wewnętrzne», «wewnętrznie», выпавший слог. Уверенность ≥ 0,8.
- **«przykręcasz»** [pʂɨˈkrɛnt͡saʂ] — не «przykręca» и не «przykręcisz». Носовое ę перед c звучит как [ɛn].
- **«Od góry»** в начале — не «Do góry» и не «Z góry». Пауза после «Od» недопустима.
- **«Dlatego»** [dlaˈtɛɡɔ] — начальное «dl» обычно читается нормально, но проверить, что нет «Latego».
- **«na belce»** [ˈbɛlt͡sɛ] — не «belkę». **«z belką»** — конечное -ą может звучать как [ɔ], это норма (как -ę в `known_issues`).
- **«równo»** [ˈruvnɔ] — не «ruchomo» и не «równą».

## §5. Тексты поста (PL)
Цифры только в «Mocowanie belek 2» и «3D». Из фактов добавлена лишь фраза «Stal ocynkowana ogniowo, malowana proszkowo na czarno.». Причинная связь везде правильная: «równo z belką» следует из того, что krokiew сидит в łączniku, а не из внутренней стороны.

**Заголовок (≤ 40):**
```
Krokiew równo z belką
```
(21 знак)

**Instagram / Facebook (3 предложения + обязательная концовка):**
```
Ta krokiew nie leży na belce, tylko wchodzi od góry w łącznik Mocowanie belek 2. Dlatego jej góra wychodzi równo z belką. Łącznik przykręca się po wewnętrznej stronie belki. Film to wizualizacja 3D. Głos: AI.
```
Вариант со сталью (4 предложения): вставить «Stal ocynkowana ogniowo, malowana proszkowo na czarno.» перед «Film to wizualizacja 3D.».

**TikTok (2 предложения + метка ИИ, как во всех TikTok серии):**
```
Krokiew nie leży na belce, tylko siedzi w łączniku Mocowanie belek 2, więc jej góra wychodzi równo z belką. Łącznik przykręcasz po wewnętrznej stronie belki. Film to wizualizacja 3D. Głos: AI.
```

**YouTube Shorts — заголовок (≤ 60):**
```
Krokiew w łączniku Mocowanie belek 2, równo z belką
```
(51 знак; схема «… z bliska» из RVN-0018 не повторяется)

**YouTube Shorts — описание (2 предложения + метка):**
```
Krokiew nie leży tu na belce, tylko wchodzi od góry w łącznik Mocowanie belek 2, dlatego jej góra wychodzi równo z belką. Sam łącznik jest przykręcony po wewnętrznej stronie belki.
Film to wizualizacja 3D. Głos: AI.
```

**Хэштеги (7):**
```
#pergola #pergoladrewniana #krokwie #ciesielstwo #konstrukcjedrewniane #łącznikidodrewna #rivon
```
Новые для серии: #krokwie и #ciesielstwo. Набор ни с одним прошлым не совпадает. Бренд записан как #rivon, по заданию; в прошлых постах было #RIVON, для платформ разницы нет.

**Владельцу перед публикацией:** на каждой площадке включить метку ИИ-контента (синтетический голос). Ролик — 3D-визуализация, а не съёмка и не реализация у клиента. Иней, туман и фоновый звук сделаны при производстве. Автоматически не публикуем, публикует владелец.

## §6. Решение руководителя студии после фактчека (26.12.2026, 07:25)
`factcheck.md`: сечение krokwi в `rivon_config.json` помечено как визуализация, владелец его не подтверждал → утверждение «góra krokwi wychodzi równo z belką» **не берём** (зависит от неподтверждённого сечения). Предложение 3 заменено на правдивое по layout.json (22 Mocowanie belek 2, все на внутренних гранях):
| блок | # | PL — субтитры | PL — TTS | RU |
|---|---|---|---|---|
| v1 | 1 | Ta krokiew nie leży na belce. | = | Это стропило не лежит на балке. |
| v1 | 2 | Od góry wchodzi w łącznik Mocowanie belek 2. | …Mocowanie belek dwa. | Оно сверху входит в соединитель Mocowanie belek 2. |
| v2 | 3 | Łącznik przykręcasz po wewnętrznej stronie belki. | = | Соединитель прикручиваешь с внутренней стороны балки. |
| v2 | 4 | I tak przy każdej krokwi. | = | И так у каждого стропила. |
Карточки: 1 «Ta krokiew nie leży na belce.» · 2 «Od góry wchodzi w łącznik / Mocowanie belek 2.» · 3 «Łącznik przykręcasz / po wewnętrznej stronie belki.» · 4 «I tak przy każdej krokwi.»
Заголовок: «Krokiew nie leży na belce». В постах убрать «równo z belką».
