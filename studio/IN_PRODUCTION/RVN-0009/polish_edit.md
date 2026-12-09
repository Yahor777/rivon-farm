# RVN-0009 «Свежий рез пропитанной балки» — Polish Editor

Роль: Polish Editor. Дата: 2026-12-09. Прочитано: `script.md` v1, `dossier.md` («Нельзя утверждать», «Предлагаемые формулировки PL»), `idea.md`, `PRODUCTION_MANUAL.md` §2, `BRAND/brand_standard.md`, `AUDIO_LIBRARY/voice/rivon_voice.json`, `RVN-0005/polish_edit.md` (итоговый текст соседнего ролика).

## Вердикт

**Текст хороший, но с правками.** Тон верный: ty-форма, спокойный плотник объясняет другу. Хук «Jedno cięcie…» живой и держится на кадре. «Aż drewno przestanie pić» — сильная разговорная находка. ИИ-штампов и кликбейта нет, за рамки досье текст не выходит.

Обязательных правок 4. Главные: повтор формулировки из RVN-0005 (ф. 2), блок синтеза 5+6 длиннее предела ≈ 8 с, и два термина (czoło / koniec) для одного и того же.

**Обязательные правки — 4:**
1. **Ф. 2 повторяет RVN-0005.** «Tam impregnat… nie doszedł» почти дословно повторяет «Pędzlem **tam nie dojdziesz**» (RVN-0005, ф. 3): та же связка «tam + nie + dojść». Зрители рубрики услышат её второй раз подряд. → **«Impregnat po prostu nie dotarł tak głęboko.»** Глагол «dotrzeć» взят из Murator («fragmenty, do których impregnat nie dotarł»). «Tak głęboko» отсылает к «w środku» из ф. 1.
2. **Один термин вместо двух: czoło → koniec / cięcie.** В v1 сказано «świeże czoło» (ф. 3), «fabryczny koniec» (ф. 5) и «dolnego czoła» (ф. 6). Это одно и то же, но названо двумя словами. В RVN-0005 «czoło» из голоса уже убрали: домовладелец знает слово хуже, чем «koniec». К тому же «świeże czoło» на слух в первую очередь «свежий лоб», а без кадра это звучит комично. → ф. 3 «Każde świeże **cięcie**…», ф. 6 «do dolnego **końca**…». В тексте голоса остаётся одна пара слов: cięcie (место реза) и koniec (конец столба).
3. **Блок синтеза 5+6 слишком длинный.** В v1 в нём 22 слова, при 134–145 сл/мин это ≈ 9–10 с. `rivon_voice.json` → `blocks` ограничивает блок ≈ 8 с (RAM). Отдельно ф. 6 синтезировать нельзя: одиночные изолированные предложения запрещены. → ф. 5 «Musisz skrócić słup?» → «Skracasz słup?» (−1 слово), ф. 6 «Kiedy słup stanie w stopie, …» → «Bo w stopie …» (−2 слова, + связка, см. п. 4). Теперь блок C — 20 слов (≈ 8,3 с). Это в пределах проверенной длины: блок A RVN-0005 (21 слово) синтезировался без проблем.
4. **Логическая связка 5 → 6.** В v1 ф. 6 идёт без союза, и слушатель сам должен догадаться, что это причина совета из ф. 5. Можно понять и иначе: как новую мысль «после монтажа до низа не дотянешься, поэтому…». → ф. 6 начинается с **«Bo»**: «Tnij na górze, a fabryczny koniec zostaw na dole. **Bo** w stopie do dolnego końca już nie sięgniesz.» Логика теперь прямая. Низ после монтажа недоступен, поэтому внизу должен быть конец, которому не нужна доработка. Устное «Bo…» в начале предложения для разговорного польского нормально.

**Желательные правки — 3:**
- **Ф. 3, «zabezpieczasz» → «impregnujesz».** «Zabezpiecz drewno» уже звучит в RVN-0005 (ф. 4). Кроме того, «zabezpieczasz» на слух обещает защиту, а досье (п. 3) запрещает утверждать, что кисть возвращает заводскую защиту. «Impregnujesz» описывает только действие. Сразу после «Impregnat» (ф. 2) однокоренное слово не мешает: это один предмет разговора.
- **Ф. 3, убрать «pędzlem» и перечисление.** Перечисление «sam, od razu, pędzlem» состоит из трёх коротких частей через запятые. Для VoxCPM2 это риск странных пауз: именно на этом спотыкался v2. Ключевое «pędzlem» стоит в конце, хотя главное здесь «od razu». К тому же «Pędzlem» — первое слово ф. 3 в RVN-0005. → «…impregnujesz sam, **i to od razu**.» Кисть видна в кадре S3 и не теряется. «Każde» вместо «Takie» обобщает совет: он касается и верхнего реза из ф. 5. Получается рамка «Jedno cięcie» (ф. 1) → «Każde świeże cięcie» (ф. 3).
- **Ф. 5, «Tnij od góry» → «Tnij na górze».** «Ciąć od góry» на слух двусмысленно: «режь сверху вниз» (направление пилы) или «укорачивай с верхнего конца». Пара «na górze / na dole» однозначна, параллельна и держит ударение в конце. Вариант «u góry» отклонён: предлог «u» после «Tnij» TTS легко проглатывает («tniju góry»).

## Разбор по фразам: было → стало → почему

| # | Было (v1) | Стало | Почему |
|---|---|---|---|
| 1 | Jedno cięcie i w środku widać jasne drewno. | **без изменений** | Живо, коротко, ключевое «jasne drewno» в конце. Безличное «widać» звучит естественно и держит кадр S1 без звука. Первое слово «Jedno» не совпадает с RVN-0001/0005. Фраза только описывает картинку, а цвет как доказательство глубины не подаётся (досье, п. 13). **Условие:** если пропитка RIVON бесцветная (вопрос 2 к руководству), «jasne drewno» на резе почти не видно. Тогда фразу нужно пересмотреть, а не рисовать контраст, которого нет. |
| 2 | Tam impregnat po prostu nie doszedł. | **Impregnat po prostu nie dotarł tak głęboko.** | Обязательная правка 1 (повтор «tam nie dojdziesz» из RVN-0005). «Dotarł» — слово источника (Murator). «Po prostu» оставлено: оно говорит «так устроено, это не брак». Для бренда, который продаёт пропитанные балки, это важно: хук не должен читаться как «пропитка плохая». Новое первое слово «Impregnat» уникально. |
| 3 | Takie świeże czoło zabezpieczasz sam, od razu, pędzlem. | **Każde świeże cięcie impregnujesz sam, i to od razu.** | Обязательная правка 2 (czoło) и желательные правки (zabezpieczasz, pędzlem, перечисление). «Cięcie» в значении «место реза» — бытовое польское («zabezpiecz cięcie», «miejsca cięcia» у Murator). «I to od razu» — разговорное усиление, ключевое «od razu» в конце. Источник смысла — Murator («Samodzielnie musisz też impregnować przecięte… fragmenty»). Первое слово «Każde» уникально. |
| 4 | Obficie, aż drewno przestanie pić. | **без изменений** | Естественно. «Drewno pije impregnat» — обычная речь мастеров. Глагола нет, но после «…i to od razu.» фраза читается как продолжение. Ключевое «pić» в конце. Источник — Lonza («until the solution ceases to absorb readily»), ITB. Числа слоёв нет, это соответствует досье (п. 10). |
| 5 | Musisz skrócić słup? Tnij od góry, a fabryczny koniec zostaw na dole. | **Skracasz słup? Tnij na górze, a fabryczny koniec zostaw na dole.** | «Skracasz słup?» — живой вопрос-ситуация, короче на слово (обязательная правка 3). Вопрос стоит отдельным коротким предложением, как велит `rivon_voice.json`. «Na górze / na dole» — желательная правка (двусмысленность «od góry»). Подаётся как совет, без «norma mówi» (Arxada, TDUK). Совпадает с S4: метка карандашом у верхнего конца. |
| 6 | Kiedy słup stanie w stopie, do dolnego czoła już nie sięgniesz. | **Bo w stopie do dolnego końca już nie sięgniesz.** | Обязательные правки 2, 3, 4. «Bo» связывает с ф. 5, «końca» заменяет «czoła», фраза короче на 2 слова. «Sięgnąć do» звучит разговорно. Утверждение относится к положению «в Stopa» и не абсолютно, в отличие от «nigdy». Источник — FPL GTR-282 («often impossible to access after assembly»). Про воду и защиту торца в Stopa ничего не сказано (досье, п. 7). **Если RAM позволяет блок ≈ 9 с**, допустим вариант ближе к v1: «Bo kiedy słup stanie w stopie, do dolnego końca już nie sięgniesz.» Он чуть яснее по времени («после установки»). |

Итог: 48 слов (v1 — 46), ≈ 20–21 с речи при 135–145 сл/мин + паузы ≈ 26–28 с. Хронометраж раскадровки не меняется.

## Проверка по списку

- **Ty-форма:** impregnujesz, skracasz, tnij, zostaw, sięgniesz — везде «ты», без «Państwo» и безличных инструкций.
- **Грамматика:** «nie dotarł tak głęboko» — верно. «Sięgnąć do + Gen.» (do dolnego końca) — верно. Запятая перед усилительным «i to» стоит по правилу. «Na górze / na dole» — верно.
- **Двусмысленности на слух:** «świeże czoło» (лоб) и «tnij od góry» (направление) убраны. «Do dolnego końca» не путается с идиомой «do końca» (полностью), потому что между ними стоит «dolnego». «W stopie» понятно из контекста столба и кадра S5 (так уже было в RVN-0005).
- **Термины рынка:** impregnat, belka (в текстах), słup, stopa, koniec, cięcie — обычная лексика польского DIY и плотников. «Czoło» убрано из голоса, как и в RVN-0005. В тексте описания допустимо, но там тоже не нужно.
- **Штампы ИИ и кликбейт:** нет «W dzisiejszym filmie», «Odkryj», «Gotowy na…?», «To zmieni wszystko», «sekret», «błąd, który robi 90%», «nikt ci nie powie». Хук — описание кадра, не интрига.
- **Первые слова:** Jedno / Impregnat / Każde / Obficie / Skracasz / Bo — все разные. Нет совпадений с RVN-0001 (Zanim, Mokre, Drugie, Trzecie, Trzy) и RVN-0005 (Tego, Końce, Pędzlem, Dlatego, Najstaranniej, Poczekaj).
- **Повторы формулировок RVN-0005:** убраны «tam nie dojść», «zabezpiecz», «pędzlem». Нет «chłoną wodę», «szybciej niż boki», «przed montażem», «chowają się», «siedzi w stopie». Осталось общее слово «stopa» (это название изделия) и «już nie + глагол». Конструкция другая («do dolnego końca już nie sięgniesz» против «już nie pomalujesz»), поэтому повтором не считаю.
- **Досье, «Нельзя утверждать»:** нет мм глубины, нет сравнения погружной и напорной, нет «восстанавливает защиту» («impregnujesz» вместо «zabezpieczasz»), нет сроков службы, множителя впитывания, цифры зазора, защиты торца в Stopa от воды, брендов, числа слоёв, часов сушки, сертификатов и классов. Утверждения не усилены: «po prostu nie dotarł tak głęboko» по силе равно v1.
- **Логика 1 → 6:** рез открывает середину (1) → пропитка туда не дошла (2) → каждый рез пропитываешь сам и сразу (3) → обильно (4) → столб укорачивай сверху, заводской конец вниз (5) → потому что в Stopa низ потом недоступен (6).

## TTS-риски (проверять транскрипцией Whisper + check_voice.py, artifacts.py, spk_sim.py)

- **Блоки:** A = ф. 1+2 (14 слов, ≈ 6 с), B = ф. 3+4 (14 слов, ≈ 6 с), C = ф. 5+6 (20 слов, 3 предложения, ≈ 8,3 с). Если блок C не влезает по RAM, его не дробить: ф. 6 в одиночку синтезировать нельзя. Сначала уменьшить inference_timesteps. Если не поможет — блоки A | B | ф. 5 (2 предложения) + повтор ф. 6 в отдельном вызове вместе с ф. 5 и последующая обрезка. Решает тот, кто синтезирует.
- **«Jedno cięcie i w środku»:** гласные «cięcie i» могут слиться, и союз «i» пропадёт. Проверить, что «i» есть в транскрипции.
- **«świeże cięcie»:** скопление шипящих (ś-ż-ć). Возможные ошибки: «świerze» или «szczęcie». Whisper может писать «świerze» — это омофон, не ошибка.
- **«impregnujesz»:** длинное слово. Ударение должно быть im-pre-GNU-jesz, не «IM-pregnujesz».
- **«głęboko»:** «ę» перед «b» звучит как «głemboko». Это норма.
- **«pić»** в конце блока B: короткое слово с мягким «ć». Риск — обрезка хвоста при монтаже блоков или звучание «pi». Проверить min word conf ≥ 0.8 и не обрезать тишину после «ć» вплотную.
- **«Skracasz słup?»:** шипящий стык «sz s» может слиться в «skracasz łup» / «skracać słup». Нужна вопросительная интонация. Проверить транскрипцию и на слух владельца.
- **«Tnij»:** начальное «tɲ» может звучать как «Ni», «Dnij» или «Tni». Это ключевой глагол фразы — проверять в первую очередь.
- **«Bo»** в начале предложения: возможна ошибка «Po» («Po w stopie…» — бессмыслица). Проверить по транскрипции.
- **«w stopie»:** предлог «w» не должен проглатываться.
- **«sięgniesz»:** «ę» перед «g» звучит как «sięŋ-gniesz». Это норма. Ошибка — если пропадёт «-sz» («sięgnie»).
- Цифр, аббревиатур и иностранных слов нет. Ключевые слова в конце фраз: jasne drewno / tak głęboko / od razu / pić / na dole / nie sięgniesz.

## Вопросы к координатору (не правки текста)

1. Ф. 1 работает только при окрашенной пропитке (вопрос 2 руководству в `script.md`). При бесцветной пропитке хук нужно переписать. Например: «Jedno cięcie i w środku jest drewno bez impregnatu.» Это слабее, но честно.
2. По желанию (не включено, + 2 слова): «**To normalne,** impregnat nie dociera tak głęboko.» Так прямее сказано, что светлая середина — не брак пропитки RIVON. Опора — Murator («Żadna metoda impregnacji nie spowoduje całkowitego nasycenia»). Включать при согласовании сценария с владельцем, если блок A позволит.

---

## Итоговый текст голоса (PL) — одна строка = одна фраза

1. Jedno cięcie i w środku widać jasne drewno.
2. Impregnat po prostu nie dotarł tak głęboko.
3. Każde świeże cięcie impregnujesz sam, i to od razu.
4. Obficie, aż drewno przestanie pić.
5. Skracasz słup? Tnij na górze, a fabryczny koniec zostaw na dole.
6. Bo w stopie do dolnego końca już nie sięgniesz.

Русская калька: 1) Один рез — и внутри видно светлое дерево. 2) Пропитка просто не дошла так глубоко. 3) Каждый свежий рез пропитываешь сам, причём сразу. 4) Обильно, пока дерево не перестанет пить. 5) Укорачиваешь столб? Режь наверху, а заводской конец оставь внизу. 6) Потому что в опоре до нижнего конца уже не дотянешься.

48 слов.

### Рекомендуемые вызовы синтеза (по `rivon_voice.json` → blocks)

```json
["Jedno cięcie i w środku widać jasne drewno. Impregnat po prostu nie dotarł tak głęboko.", "Każde świeże cięcie impregnujesz sam, i to od razu. Obficie, aż drewno przestanie pić.", "Skracasz słup? Tnij na górze, a fabryczny koniec zostaw na dole. Bo w stopie do dolnego końca już nie sięgniesz."]
```
Паузы между блоками 0,30–0,38 с, внутри блоков их задаёт синтез.

### Субтитры (≤ 32 знака в строке, ≤ 2 строки)

| # | Строка 1 | Строка 2 |
|---|---|---|
| 1 | Jedno cięcie i w środku (23) | widać jasne drewno. (19) |
| 2 | Impregnat po prostu (19) | nie dotarł tak głęboko. (23) |
| 3 | Każde świeże cięcie (19) | impregnujesz sam, (17) |
| 4 | i to od razu. (13) | — |
| 5 | Obficie, aż drewno (18) | przestanie pić. (15) |
| 6 | Skracasz słup? (14) | — |
| 7 | Tnij na górze, (14) | — |
| 8 | a fabryczny koniec (18) | zostaw na dole. (15) |
| 9 | Bo w stopie do dolnego końca (28) | już nie sięgniesz. (18) |

Вопрос (6) стоит отдельно от ответа (7): так на экране тоже есть пауза. Однобуквенных висячих слов в конце строк нет.

---

## Тексты площадок (предложение)

Во всех текстах: «Wizualizacja 3D. Głos: AI.» Нет мм, брендов средств, числа слоёв, часов сушки, «RIVON zaleca», обещаний про воду в Stopa. На площадках включить штатную метку ИИ-контента.

**Заголовок (PL):** **Przycięty koniec belki impregnuj od razu** (40 знаков). Конкретное действие без интриги. Первое слово не совпадает с RVN-0005 («Drewno na pergolę…»).
Запасной: «Skracasz słup? Tnij na górze» (28). Цепляет сильнее, но без кадра менее понятен.

**Instagram / Facebook:**
```
Impregnat nie przenika belki na wylot, więc każde cięcie odsłania drewno bez ochrony. Zaimpregnuj je od razu i obficie, a słup przycinaj na górze, żeby fabryczny koniec został na dole, w stopie.

Wizualizacja 3D. Głos: AI.

#pergola #drewno #impregnacjadrewna #majsterkowanie #RIVON
```
Основа — Murator: «Żadna metoda impregnacji nie spowoduje całkowitego nasycenia drewna… odsłonisz fragmenty, do których impregnat nie dotarł». В тексте «przycinaj na górze» вместо «tnij»: на письме двусмысленности «od góry» нет, но пусть совпадает с голосом по смыслу.
