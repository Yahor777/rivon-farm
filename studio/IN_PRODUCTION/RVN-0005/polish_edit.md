# RVN-0005 «Drewno maluj przed montażem» — Polish Editor

Роль: Polish Editor. Дата: 2026-12-09. Источники: `script.md` v1, `dossier.md` (§6 «Нельзя утверждать», «Предлагаемые формулировки PL»), `PRODUCTION_MANUAL.md` §2, `BRAND/brand_standard.md`, `AUDIO_LIBRARY/voice/rivon_voice.json`, для сравнения `RVN-0001/voice_script_v3.json`.

## Вердикт

Текст в целом хороший: ty-форма, спокойный тон «плотник объясняет другу», ИИ-штампов и кликбейта нет. Первое слово «Tego…» не совпадает с RVN-0001 («Zanim zamówisz…»), и первые слова всех шести фраз разные. За рамки досье текст не выходит.

**Обязательные правки — 2:**
1. Фраза 4: «zabezpiecz przed montażem» по-польски двусмысленно. «Zabezpieczyć przed X» обычно значит «защитить ОТ X» (zabezpieczyć przed wilgocią). На слух получается «защити дерево от монтажа». Исправление: «jeszcze przed montażem», с «jeszcze» читается только как время.
2. Фраза 5: «końce… przez czoła» — два термина для одного и того же в одной фразе. «Czoło belki» — плотницкое слово, домовладелец его знает хуже. Глагол «chłoną» точнее совпадает с кадром S5 (торец впитывает). Исправление v1: «bo to one chłoną wodę najszybciej» → **v2 (fact-check): «bo chłoną wodę szybciej niż boki»**.

**Желательная правка — 1:** фраза 3 — убрать «już». Иначе две конструкции «już … nie …» идут почти подряд (фразы 1 и 3), и фраза 3 звучит как повтор хука.

**Правки v2 после fact-check (координатор, 09.12):**
- **Фраза 1.** Абсолютная форма неточна: при ремонте элементы разбирают (Vidaron «Renowacja»). Принят вариант координатора «…, chyba że wszystko rozkręcisz.». Он естественный и разговорный, с лёгкой иронией. «Rozkręcisz» перекликается с финальным «skręcaj». Ключевой глагол стоит в конце фразы, для TTS трудностей нет: «roz-krę-cisz», озвончение/оглушение «zk» естественное.
- **Фраза 5.** «Najszybciej» не подтверждено: источники сравнивают торец с пластью/боками. Принят вариант «bo chłoną wodę szybciej niż boki» — короткий и разговорный, с ударением в конце на «boki». «Dużo szybciej» (Holzbau: «deutlich schneller») не добавлял, чтобы не усиливать утверждение. Альтернативу «niż reszta belki» отклонил: она длиннее, и столб в неё не попадает.
- **Фраза 2, следствие.** С удлинённым хуком блок A вырос до 23 слов (≈ 9,5 с) — это выше предела ≈ 8 с по RAM. Поэтому «a dół słupa siedzi w stopie» сокращено до **«a słup siedzi w stopie»**. Смысл тот же: если столб сидит в опоре, его низ внутри. Ушла и слабая двусмысленность «dół» = яма. Блок A теперь 21 слово — это уже проверенная длина: блок 3 RVN-0001 тоже 21 слово.

Итог: 49 слов (было 48), ≈ 21–22 с речи при 135–145 сл/мин + паузы ≈ 26–28 с.

## Разбор по фразам: было → стало → почему

| # | Было | Стало | Почему |
|---|---|---|---|
| 1 | Tego miejsca po montażu już nie pomalujesz. | **v2: Tego miejsca po montażu już nie pomalujesz, chyba że wszystko rozkręcisz.** (fact-check: при ремонте разбирают; см. «Правки v2» выше). Анализ v1 ниже остаётся в силе для первой части фразы. | Грамматика верна (родительный при отрицании: «tego miejsca»). Живая разговорная фраза, ключевое «nie pomalujesz» в конце. Как хук работает: дейксис «tego miejsca» держится на кадре, где щетина упирается в сталь рукава. Без звука его несёт субтитр + кадр, со звуком — следующая фраза через 2–3 с. Условие для раскадровки: в S1 должно быть видно, что дерево **уходит внутрь** рукава, а кисть остановилась у кромки. Иначе «это место» прочитают как саму сталь. «Pomalować» про лазурь/пропитку кистью — нормальное бытовое слово. Не кликбейт: утверждение подтверждено (OBI: «również te niewidoczne po złożeniu»). |
| 2 | Końce belek chowają się w łącznikach, a dół słupa siedzi w stopie. | **v2: Końce belek chowają się w łącznikach, a słup siedzi w stopie.** (сокращено ради длины блока A; см. «Правки v2»). Ниже — оценка v1. | «Chowają się w łącznikach» — естественно и точно. «Dół słupa siedzi w stopie» — разговорное плотницкое «siedzi w» (как «słup siedzi w kotwie»), звучит живо, не книжно. «Stopa słupa» — нормальный термин рынка и одновременно имя изделия. Двусмысленности «dół» = яма в контексте «dół słupa» нет. Книжная альтернатива «osadzony w stopie» (как у OBI) звучит хуже. Ключевое «w stopie» в конце. |
| 3 | Pędzlem już tam nie dojdziesz. | **Pędzlem tam nie dojdziesz.** | Без «już» нет повтора «już nie pomalujesz / już nie dojdziesz»: фраза становится выводом из фразы 2, а не эхом хука. Формулировка — из досье («pędzlem tam nie dojdziesz»). Совпадает с S3 (щетина не пролезает в щель у Stopa). |
| 4 | Dlatego drewno zabezpiecz przed montażem, ze wszystkich stron. | **Dlatego zabezpiecz drewno jeszcze przed montażem, ze wszystkich stron.** | (1) Двусмысленность «zabezpiecz przed montażem» = «защити от монтажа». «Jeszcze» однозначно делает это временем. (2) Порядок «глагол → дополнение» естественнее в устном повелительном. «Drewno zabezpiecz» звучит книжно-инверсивно. (3) Пара «po montażu» (ф. 1) ↔ «przed montażem» (ф. 4) — хорошая смысловая рамка, сохранена. «Ze wszystkich stron» — устойчивое выражение польских DIY-текстов, ключевое в конце. Досье: OBI, Vidaron («na każdej powierzchni/stronie elementu»). |
| 5 | Najstaranniej końce, bo przez czoła woda wchodzi najszybciej. | **v2: Najstaranniej końce, bo chłoną wodę szybciej niż boki.** (fact-check: «najszybciej» не подтверждено, источники сравнивают торец с боками). Ниже — обоснование v1 (один термин, «chłoną»); часть про «najszybciej» заменена. | Один термин вместо двух («końce» = «czoła»). «Chłoną wodę» — формулировка досье (kb.pl: «końce desek błyskawicznie chłoną wodę»; досье п. 3: «czoła chłoną wodę najszybciej») и прямо описывает кадр S5. «Woda wchodzi» — разговорно, но менее точно. «To one» даёт естественный устный акцент. Пара «naj-…naj-» (najstaranniej / najszybciej) держит ритм, ударение в конце. «Najszybciej» корректно: у балки два вида поверхностей, торец впитывает быстрее пласти (USDA FPL, Holzbau Deutschland). Цифр («10×») нет. Тема торцов — одна фраза, на RVN-0009 не наезжает. |
| 6 | Poczekaj, aż powłoka wyschnie. Dopiero wtedy skręcaj. | **без изменений** | Формулировка досье (Vidaron: «Po wyschnięciu ponownie skręcić»), без часов сушки. «Powłoka» оставлена: без подлежащего «aż wyschnie» после фразы 5 грамматически цеплялось бы к «wodę» («подожди, пока высохнет вода»). «Preparat» звучит химически, «impregnat» сужает до одного типа средства. **«Skręcaj» vs «składaj»:** оставить «skręcaj». Это то, что реально делают с RIVON (шурупы по дереву через łącznik). Это слово из досье, и плотник скажет именно так. «Składaj» отдаёт мебелью из коробки и намекает, что достаточно вдвинуть балку. Значение «повернуть» (skręcać w lewo) в этом контексте не возникает. С «skręcić się» из RVN-0001 (коробление) не конфликтует: там возвратная форма и другой смысл. Пожелание к S6: посадка в рукав не должна выглядеть как конец монтажа. Достаточно, чтобы крепёж не противоречил кадру; лишнего показывать не нужно. |

### Проверка по списку
- **Первые слова:** Tego / Końce / Pędzlem / Dlatego / Najstaranniej / Poczekaj — все разные. Пересечений с RVN-0001 (Zanim, Mokre, Drugie, Trzecie, Trzy) нет.
- **Штампы:** нет «W dzisiejszym filmie», «Odkryj», «Gotowy na…?», «To zmieni wszystko», «sekret», «błąd, który robi 90%».
- **Досье §6:** нет утверждений, что сталь держит или не пускает влагу, нет сроков службы, часов сушки, брендов, «całkowicie chroni», «RIVON zaleca». «Zabezpiecz» не обещает полной защиты.
- **Термины:** belka, słup, łącznik, stopa (słupa), końce, powłoka, skręcać — нормальная лексика польского рынка. «Czoło» убрано из голоса (остаётся допустимым в текстах, но там тоже не нужно).
- **Регистр:** ty-форма везде (pomalujesz, dojdziesz, zabezpiecz, poczekaj, skręcaj).

### TTS: что проверить в записи (check_voice.py + транскрипция)
- **Блоки синтеза:** в `script.md` написано «одно предложение = один вызов», а `rivon_voice.json` → `blocks` требует 2–3 предложения на вызов (4–8 с) и запрещает отдельные изолированные предложения (ломается интонация). Особенно рискованны короткие фразы 1 (≈ 3 с) и 3 (≈ 1,5 с). Ниже предложена разбивка на 3 блока. Прецедент длины: блок 3 RVN-0001 — 21 слово.
- **wyschnie** [ˈvɨsxɲɛ] — скопление «s-ch». Возможна ошибка синтеза «wyszne/wyśnie». Whisper может писать «wyszchnie»: это омофон, не ошибка (как «schną → szną» в known_issues).
- **chłoną** — проверить, что не звучит как «płoną/słoną» (по транскрипции + min word conf ≥ 0.8).
- **skręcaj** — носовое ę перед c → «skręn-caj». Это норма; ошибка — если звучит «skrecaj» с обрывом или «skrzęcaj».
- **łącznikach, Najstaranniej** — длинные слова; проверить, что ударение не съехало (naj-sta-RAN-niej, łącz-NI-kach).
- **w stopie** — проверить, что предлог «w» не проглочен до «stopie».
- Цифр, аббревиатур, иностранных слов нет. Ключевое слово каждой фразы в конце: rozkręcisz / w stopie / nie dojdziesz / ze wszystkich stron / niż boki / skręcaj (v2). Дополнительно проверить «rozkręcisz» (не должно звучать «roskręcisz» с обрывом) и «niż boki» (слово «niż» не должно проглатываться).

---

## Итоговый текст голоса (PL) — одна строка = одна фраза

1. Tego miejsca po montażu już nie pomalujesz, chyba że wszystko rozkręcisz.
2. Końce belek chowają się w łącznikach, a słup siedzi w stopie.
3. Pędzlem tam nie dojdziesz.
4. Dlatego zabezpiecz drewno jeszcze przed montażem, ze wszystkich stron.
5. Najstaranniej końce, bo chłoną wodę szybciej niż boki.
6. Poczekaj, aż powłoka wyschnie. Dopiero wtedy skręcaj.

Русская калька: 1) Это место после монтажа ты уже не покрасишь, разве что всё раскрутишь. 2) Концы балок прячутся в соединителях, а столб сидит в опоре. 3) Кистью туда не доберёшься. 4) Поэтому защити дерево ещё до монтажа, со всех сторон. 5) Тщательнее всего — концы, потому что они впитывают воду быстрее, чем бока. 6) Подожди, пока покрытие высохнет. Только потом скручивай.

49 слов (v2).

### Рекомендуемые вызовы синтеза (по `rivon_voice.json` → blocks)

```json
["Tego miejsca po montażu już nie pomalujesz, chyba że wszystko rozkręcisz. Końce belek chowają się w łącznikach, a słup siedzi w stopie.", "Pędzlem tam nie dojdziesz. Dlatego zabezpiecz drewno jeszcze przed montażem, ze wszystkich stron.", "Najstaranniej końce, bo chłoną wodę szybciej niż boki. Poczekaj, aż powłoka wyschnie. Dopiero wtedy skręcaj."]
```
Блок A — 21 слово (≈ 8,5 с, как блок 3 RVN-0001, который синтезировался без проблем). Если по RAM не влезает, не дробить на изолированную ф. 1: сначала уменьшить шаги, иначе — блоки 1 | 2+3+4. Блок B — 13 слов (≈ 5,5 с). Блок C — 15 слов, 3 предложения (≈ 6,5 с). Паузы внутри блоков задаёт сам синтез; между блоками 0,30–0,38 с.

### Субтитры (≤ 32 знака в строке, ≤ 2 строки)

| Блок | Строка 1 | Строка 2 |
|---|---|---|
| 1 | Tego miejsca po montażu (23) | już nie pomalujesz, (19) |
| 1b | chyba że wszystko rozkręcisz. (29) | — |
| 2 | Końce belek chowają się (23) | w łącznikach, (13) |
| 3 | a słup siedzi w stopie. (23) | — |
| 4 | Pędzlem tam nie dojdziesz. (26) | — |
| 5 | Dlatego zabezpiecz drewno (25) | jeszcze przed montażem, (23) |
| 6 | ze wszystkich stron. (20) | — |
| 7 | Najstaranniej końce, (20) | — |
| 8 | bo chłoną wodę (14) | szybciej niż boki. (18) |
| 9 | Poczekaj, aż powłoka wyschnie. (30) | — |
| 10 | Dopiero wtedy skręcaj. (22) | — |

Блок 1 стоит один, без продолжения, чтобы в первые 3 с в кадре был только хук. Однобуквенных висячих слов в конце строк нет («a» и «w» стоят в начале строки или внутри неё).

---

## Тексты публикаций

Во всех текстах: «wizualizacja 3D» и «Głos: AI» есть. Нет цен, сроков, часов сушки, сертификатов, брендов покрытий, «RIVON zaleca». В заголовках и текстах нет конструкции «zabezpiecz … przed montażem» без «jeszcze/zanim» (та же двусмысленность, что в ф. 4): используется «maluj przed montażem», где её нет. На площадках включить штатную метку ИИ-контента (см. RVN-0001).

### Заголовок публикации (≤ ~45 знаков)

| # | Вариант | Знаков | Комментарий |
|---|---|---|---|
| 1 | **Drewno na pergolę maluj przed montażem** | 38 | Выбор. Конкретное действие, без интриги и оценок, «maluj przed» однозначно. Первое слово «Drewno» не совпадает с RVN-0001/0002. |
| 2 | Tego miejsca po montażu nie pomalujesz | 38 | Повторяет хук. Сильнее цепляет, но без кадра непонятно, о чём речь. |
| 3 | Pergola: impregnuj i maluj przed montażem | 41 | Точнее про пропитку, но звучит как пункт инструкции. |

Перенос, если понадобится крупным текстом: `Drewno na pergolę` / `maluj przed montażem`.

### Instagram / Facebook (275 знаков без хэштегов)

```
Po montażu końce belek chowają się w łącznikach, a dół słupa w stopie. Pędzlem już tam nie dojdziesz. Dlatego drewno impregnuj i maluj jeszcze przed montażem, ze wszystkich stron, a najstaranniej końce. Skręcaj dopiero wtedy, gdy powłoka wyschnie.

Wizualizacja 3D. Głos: AI.

#pergola #drewno #ogród #impregnacjadrewna #malowaniedrewna #majsterkowanie #RIVON
```

### TikTok (124 знака без хэштегов)

```
Część drewna po montażu znika w łącznikach. Maluj je ze wszystkich stron, zanim skręcisz pergolę. Wizualizacja 3D. Głos: AI. #pergola #drewno #majsterkowanie
```

### YouTube Shorts

Название (52 знака):
```
Dlaczego drewno na pergolę maluje się przed montażem
```

Описание (421 знак без хэштегов):
```
Po montażu pergoli końce belek chowają się w łącznikach, a dół słupa w stopie. Pędzlem już tam nie dojdziesz. Dlatego drewno impregnuj i maluj jeszcze przed montażem, ze wszystkich stron. Najstaranniej końce, bo chłoną wodę szybciej niż boki. Skręcaj dopiero wtedy, gdy powłoka wyschnie. Czas schnięcia sprawdź w instrukcji swojego preparatu.

Film to wizualizacja 3D. Głos: AI.
RIVON – łączniki konstrukcyjne do drewna.

#pergola #drewno #ogród #impregnacjadrewna #malowaniedrewna
```

### Хэштеги (7)
`#pergola #drewno #ogród #impregnacjadrewna #malowaniedrewna #majsterkowanie #RIVON`

Примечания:
- «#majsterkowanie» вместо «#zróbtosam/#zrobtosam»: у последнего два написания (с диакритикой и без), аудитория делится между ними. «Majsterkowanie» пишется однозначно.
- «Impregnuj i maluj» в текстах (формулировка досье/OBI) точнее, чем «zabezpiecz» в голосе. В голосе оставлено короткое «zabezpiecz», чтобы фраза не стала длиннее.
- Фраза «Czas schnięcia sprawdź w instrukcji swojego preparatu» (YT) — безопасная замена часов сушки (досье §4: у разных средств от ~4 до 24 ч и больше). Новых утверждений она не добавляет.
