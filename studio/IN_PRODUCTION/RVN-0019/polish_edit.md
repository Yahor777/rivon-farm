# RVN-0019 «Пергола от стола, а не от террасы» — Polish Editor

Роль: Polish Editor. Дата: 2026-12-11. Прочитано: `script.md` v1, `dossier.md` («Вывод для сценария», «Чего не утверждать», разделы 2 и 4), `idea.md`, `PRODUCTION_MANUAL.md` §2, `AUDIO_LIBRARY/voice/rivon_voice.json`, образец `RVN-0009/polish_edit.md`, итоговые тексты соседних роликов: `RVN-0001/voice_script_v3.json`, `RVN-0005/script.md` + `voice_script.json`, `RVN-0009/script.md`.

Длительности считаю по слогам, а не по словам: числа прописью дают 4 слога на слово, и счёт слов их занижает. Калибровка по реальным дублям голоса марки: RVN-0005, блок A — 39 слогов / 22 слова = 8,16 с (дубль принят), блок C — 32 слога = 7,04 с; RVN-0001 — 4,7–5,0 слога/с. Рабочий диапазон: **4,5–4,8 слога/с** (это ≈ 134–145 сл/мин на обычном тексте). Предел блока ≈ 8 с соответствует **≈ 38–39 слогам**.

## Вердикт

**Тема и тон верные, но текст нужно править. Обязательных правок 5.** Хук (ф. 1) работает, ИИ-штампов и кликбейта нет, ty-форма почти везде. Но три места меняют смысл на слух (ф. 2, ф. 4 + 5, ф. 7), есть дословный повтор из RVN-0005 («Dopiero wtedy»), а разбиение на блоки в v1 не проходит по длительности. Причём не только 5+6: **блок 3+4 тоже длиннее предела.** В нём 17 слов, но 43 слога (≈ 9,0–9,6 с), потому что «sześćdziesięciu / osiemdziesiąt / dziewięćdziesiąt» — это 4 слога на слово.

**Обязательные правки — 5:**
1. **Ф. 2 «Pergolę mierzy się od stołu, a nie od tarasu».** На слух неясно и частично неверно.
   (а) «Mierzyć od X» по-польски значит «отмерять расстояние от точки X». Слушатель спросит: что отмерять от стола? «Od tarasu» вообще не работает: от террасы не меряют, меряют саму террасу. В источнике было «od krawędzi tarasu» (MODU).
   (б) «Od stołu» без стульев противоречит главной мысли ролика. Мерить по одному столу — как раз та ошибка, о которой предупреждают MODU («od odsuniętego krzesła») и Signature Pergolas («not the table on its own»).
   (в) Безличное «mierzy się» звучит как правило, то есть ближе к «norma», и выпадает из ty-формы.
   (г) Конструкция «…, a nie od…» повторяет финал фразы RVN-0001 «…a nie do tego z cennika».
   → **«Rozmiar pergoli dobierasz nie do tarasu, tylko do stołu i krzeseł.»** Глагол «dobierać do» взят из источника (bkameble: «Wymiary pergoli … dobiera się do mebli … a nie tylko do wolnej powierzchni płytek»). «Rozmiar» снимает двусмысленность «dobierasz pergolę do mebli» (подбор по стилю). Ударение фразы теперь падает на правильный ответ «do stołu i krzeseł», а не на ошибочный «tarasu».
2. **Ф. 4 «Za krzesłem zostaw 80–90 cm» — неверная точка отсчёта.** «Za krzesłem» на слух значит «позади спинки стула». Тогда 80–90 см — это расстояние от спинки, то есть ≈ 130+ см от стола. В источниках 80–90 см отсчитываются **от края стола** (Selsey «od krawędzi stołu do ściany», IKEA «between your table and…», NKBA, Studio Matrx «table edge to the nearest obstruction», Meven «od krawędzi blatu»). Размерная линия в кадре S4 тоже идёт «от кромки стола». Из-за этого и ф. 5 («metr dziesięć…») слышится как «за стулом ещё 1,1–1,2 м», хотя имеется в виду «от стола». → **«Wokół stołu zostaw…»**. Это формулировка Meven и Homeyard («Wokół stołu zostaw co najmniej 70 cm … od krawędzi blatu»), естественная разговорная речь, и обе цифры (ф. 4 и 5) теперь привязаны к столу. В досье (п. 2) формула «Za krzesłem» взята у bkameble, но большинство источников и кадр с ней расходятся.
3. **Ф. 5 — длина и повтор «A jeśli».** «A jeśli» уже звучит в RVN-0001 («A jeśli tak, to czym?»). Длинное условное придаточное ставит ключевое слово в середину. → вопрос отдельным коротким предложением (`rivon_voice.json` → style.emphasis) + ответ: **«Ktoś ma przechodzić za plecami? Wtedy raczej metr dziesięć, metr dwadzieścia.»** «Ktoś ma przechodzić» — слова источника (Meven: «Jeśli za krzesłami ktoś ma przechodzić»). Эти два предложения — самостоятельный блок синтеза ≈ 4,5 с. Он допустим: в нём 2 предложения, а не одно изолированное.
4. **Ф. 6 «Dopiero wtedy» — дословный повтор RVN-0005** («Dopiero wtedy skręcaj»). Кроме того, «ustaw słupy» на слух может значить «столбы ставь в последнюю очередь», то есть порядок стройки, а это неверно: физически столбы ставят первыми, речь о планировании. «Poza miejscem na krzesła i przejście» на слух тоже двусмысленно: «poza» = и «вне», и «кроме», а «i przejście» может прицепиться к глаголу. → **«Miejsce na słupy wybierasz dopiero na końcu, nie za krzesłami i nie w przejściu.»** Глагол планирования. «Nie za krzesłami» — прямо из bkameble («unikać słupów ustawionych tuż za krzesłami») и замыкает хук. Ключевое «w przejściu» стоит в конце.
5. **Ф. 7 «taśmą» → «miarką»; «zanim cokolwiek zamówisz» → «zanim cokolwiek kupisz».** Отдельное «taśma» польское ухо слышит прежде всего как «taśma klejąca» (скотч). «Taśma miernicza» в бытовой речи почти не говорят, «miara zwijana» — слово из каталога магазина, «metrówka» регионально значит складной метр. Домовладелец говорит **«miarka»**. «Zanim … zamówisz» повторяет первую фразу RVN-0001 («Zanim zamówisz drewno na pergolę»). → **«Sprawdź to miarką, zanim cokolwiek kupisz.»**

**Желательные правки — 1:**
- **Ф. 3, «Na każdą osobę licz…» → «Licz … na osobę».** При порядке «Na każdą osobę licz…» начало слышится как «licz na każdą osobę» (= «рассчитывай на каждого», «полагайся на»). Двусмысленность снимается только через 4 слова. Перестановка убирает её и экономит слог (опущено «każdą»). Падеж «około sześćdziesięciu centymetrów» (Gen. после «około») верен и звучит естественно. Ошибку «około sześćdziesiąt», типичную для живой речи, не допускаем.

**Без изменений:** ф. 1 (хук).

## Разбор по фразам: было → стало → почему

| # | Было (v1) | Стало (v2) | Почему |
|---|---|---|---|
| 1 | Odsuwasz krzesło, a oparcie uderza w słup. | **без изменений** | Хорош как хук. Узнаваемая бытовая неудача, понятна по картинке без звука, движение с первого кадра. «A» передаёт неожиданность, ключевое «w słup» стоит в конце. «Uderzać oparciem w ścianę» — живая коллокация (wnetrzazpazurem: «każdy, kto wstaje, uderza oparciem w ścianę»). 13 слогов ≈ 2,7–2,9 с — укладывается в S1 0–3 с. Первое слово «Odsuwasz» уникально. Условие для кадра: «uderza» требует слышимого глухого стука (он есть в звуке), а не беззвучного «мягкого упора». |
| 2 | Pergolę mierzy się od stołu, a nie od tarasu. | **Rozmiar pergoli dobierasz nie do tarasu, tylko do stołu i krzeseł.** | Обязательная правка 1. «Nie … tylko» — обычная разговорная пара, ударение на правильном ответе. Ty-форма. По силе утверждение равно v1 и MODU («nie od krawędzi tarasu»), не сильнее. |
| 3 | Na każdą osobę licz około sześćdziesięciu centymetrów blatu. | **Licz około sześćdziesięciu centymetrów blatu na osobę.** | Желательная правка («licz na…»). «Około» сохранено: в источниках разброс 50–70 см. «Blatu» оставлено, чтобы 60 см не путались с запасом за стулом. Первое слово «Licz» уникально. |
| 4 | Za krzesłem zostaw osiemdziesiąt, dziewięćdziesiąt centymetrów, żeby swobodnie wstać. | **Wokół stołu zostaw osiemdziesiąt, dziewięćdziesiąt centymetrów, żeby wstać.** | Обязательная правка 2 (точка отсчёта). «Osiemdziesiąt, dziewięćdziesiąt centymetrów» (Acc.) — так поляки реально называют диапазон в речи, сама пара чисел уже значит «примерно». «Swobodnie» снято ради длины блока B (−3 слога, см. ниже). Источники: Selsey (70–80 мин., ок. 90 удобно), IKEA 80, NKBA 81, Homeyard/MDR 90–100. Первое слово «Wokół» уникально. |
| 5 | A jeśli ktoś ma przechodzić za plecami, raczej metr dziesięć, metr dwadzieścia. | **Ktoś ma przechodzić za plecami? Wtedy raczej metr dziesięć, metr dwadzieścia.** | Обязательная правка 3. «Metr dziesięć, metr dwadzieścia» — именно так говорят поляки (не «jeden i jedna dziesiąta metra», не «sto dziesięć centymetrów»). «Raczej» сохранено: IKEA даёт 80 см, DIN ≈ 150, консенсус 110–120 (Selsey, Ładny Dom, NKBA 112, Studio Matrx ~1100 мм). Отсчёт «от стола» теперь следует из ф. 4. «Za plecami» после «wstać» однозначно значит «за спинами сидящих». Идиому «za czyimiś plecami» (тайком) не вызывает: в ней нужен владелец. |
| 6 | Dopiero wtedy ustaw słupy, poza miejscem na krzesła i przejście. | **Miejsce na słupy wybierasz dopiero na końcu, nie za krzesłami i nie w przejściu.** | Обязательная правка 4. Источники: bkameble, IB-Max («nie blokować przejścia»), MODU, Polywood. Не обещает «ставь где хочешь»: шаг опор ограничен конструкцией (IB-Max, вопрос 2 к руководству в `script.md` остаётся). «Dopiero» в середине фразы, а не в начале, конструкция другая — это не повтор RVN-0005. Первое слово «Miejsce» уникально. |
| 7 | Sprawdź to taśmą, zanim cokolwiek zamówisz. | **Sprawdź to miarką, zanim cokolwiek kupisz.** | Обязательная правка 5. Источник смысла — Homeyard («Zmierz odsunięte krzesła i przejście przy siedzących osobach»). Запасной вариант без «zanim»: «Sprawdź to miarką przy swoim stole.» (8 слогов). Он конкретнее как домашний тест, но слабее как финал перед логотипом. Выбор за владельцем. |

## Проверка по списку

- **Ty-форма:** odsuwasz, dobierasz, licz, zostaw, wybierasz, sprawdź, kupisz. Безличное «mierzy się» убрано. «Ktoś ma przechodzić» описывает ситуацию, ty-форму не нарушает.
- **Грамматика и числительные:** «około sześćdziesięciu centymetrów» — około + Gen., верно. «Zostaw osiemdziesiąt, dziewięćdziesiąt centymetrów» — Acc. = Nom., при числительном ≥ 5 существительное в Gen. pl., верно. «Metr dziesięć, metr dwadzieścia» — живая норма для 1,10 / 1,20 м. «Dobierać do + Gen.», «nie za krzesłami (Instr.) i nie w przejściu (Loc.)» — верно.
- **Двусмысленности на слух — сняты:** «mierzy się od tarasu», «Za krzesłem» (точка отсчёта), «Na każdą osobę licz» (= «licz na»), «ustaw słupy» (порядок стройки), «poza … i przejście» («вне» / «кроме»), «taśmą» (скотч).
- **Канцелярит и калька с русского:** в v1 калькой было «Pergolę mierzy się od stołu» (рус. «меряют от стола»), убрано. «Strefa jadalniana», «ciąg komunikacyjny», «przestrzeń użytkowa» в голос не попали.
- **Штампы ИИ / кликбейт:** нет «W dzisiejszym filmie», «Odkryj», «Gotowy na…?», «To zmieni wszystko», «błąd, który robi 90%», «sekret».
- **Не усилено относительно досье:** нет «norma», «przepisy», «zawsze», «musisz», «minimum». Везде, где в источниках разброс, стоят «około» / пара чисел / «raczej». Нет м², высоты, пролётов и размеров RIVON, «bez pozwoleń». IKEA «80 cm i ktoś przejdzie» не используется.
- **Первые слова (v2):** Odsuwasz / Rozmiar / Licz / Wokół / Ktoś / Miejsce / Sprawdź, внутри фраз — «Wtedy». Совпадений нет с RVN-0001 (Zanim, Pierwsze, Mokre, I, Drugie, Bo, Trzecie, A, Od, Trzy), RVN-0005 (Tego, Końce, Pędzlem, Dlatego, Najstaranniej, Poczekaj, Dopiero) и RVN-0009 (Jedno, Impregnat, Każde, Obficie, Skracasz, Tnij, Bo).
- **Повторы формулировок соседей — убраны:** «Dopiero wtedy» (0005), «A jeśli» (0001), «zanim … zamówisz» (0001), «…, a nie do/od…» (0001). Осталось общее «zostaw» (0009: «zostaw na dole»), но в другом значении и конструкции. Остался приём «вопрос? → совет» (0001, 0009), это стиль голоса марки, а не повтор текста.
- **Одна мысль:** сначала стол и отодвинутые стулья → запас вокруг → проход → только потом место для столбов → проверь. Ф. 3 (60 см на человека) — про длину стола, а не про перголу. Это самое слабое звено «одной мысли», но кадр S3 и логика «от стола» её держат. Оставлено.

## TTS-риски (проверять транскрипцией Whisper + check_voice.py, artifacts.py, spk_sim.py)

- **«sześćdziesięciu»:** скопление ś-ć-dź. Риски — «sześdziesięciu» / «sześćdziesiąt». Окончание «-ęciu» обязательно (падеж). Проверять в первую очередь.
- **«osiemdziesiąt, dziewięćdziesiąt»:** запятая внутри пары чисел. Риск — длинная пауза («перечисление» VoxCPM2, ср. RVN-0009). Нужна короткая, почти слитная. Если все 3 сида дают паузу > 0,3 с, убрать запятую в тексте для синтеза: «osiemdziesiąt dziewięćdziesiąt centymetrów». Whisper может писать «80-90» — это нормализация, не ошибка.
- **«metr dziesięć, metr dwadzieścia»:** то же про паузу. Whisper может писать «1,10» / «metr 10» — это не ошибка.
- **«Licz»** в начале блока B — короткое слово на старте вызова, может проглотиться или превратиться в «Lic» / «Ich». Проверить min word conf ≥ 0,8.
- **«pergoli»** — не должно стать «pergolę» (это был бы другой падеж). **«krzeseł»** (Gen. pl.) — риск «krzesł». **«w przejściu»** — предлог «w» не должен пропасть.
- **«Ktoś ma przechodzić za plecami?»** — нужна вопросительная интонация. Начальное «Ktoś» не должно звучать как «Gdoś» / «Toś».
- **«miarką»** в конце фразы: денасализация до «miarko» (звательный падеж) исказит смысл сильнее, чем знакомое «-ę → -e». Проверить на слух владельца.
- **«uderza w słup»:** «w» перед «s» звучит как [f]. Это норма, не ошибка.
- Ключевые слова в конце фраз: w słup / do stołu i krzeseł / na osobę / wstać / za plecami? · dwadzieścia / w przejściu / kupisz.

## Блоки синтеза (по `rivon_voice.json` → blocks: 2–3 предложения, ≤ ≈ 8 с, без одиночных предложений)

v1 по слогам: 1+2 = 28 сл. (≈ 6 с) / **3+4 = 43 сл. (≈ 9,0–9,6 с — больше предела, хотя всего 17 слов)** / 5+6 = 40 сл. (≈ 8,3–8,9 с) / 6+7 = 31. Предложенная в v1 схема не проходит, и проблема не только в 5+6.

| Блок | Фразы | Предложений | Слов | Слогов | Оценка, с (4,8–4,5 сл/с) |
|---|---|---|---|---|---|
| A | 1+2 | 2 | 18 | 34 | 7,1–7,6 |
| B | 3+4 | 2 | 15 | 39 | 8,1–8,7 * |
| C | 5 | 2 (вопрос + ответ) | 11 | 20 | 4,2–4,4 (+ пауза после вопроса ≈ 4,6) |
| D | 6+7 | 2 | 20 | 34 | 7,1–7,6 |

\* Блок B по слогам равен блоку A RVN-0005 (39 слогов, дубль 8,16 с синтезирован и принят). Если по RAM не влезает, его не дробить, а сократить ф. 3 до «Licz około sześćdziesięciu centymetrów na osobę.» (−2 слога, B = 37, ≈ 7,7–8,2 с). Числа в кадре S3 («≈ 60 cm» у кромки) держат смысл «blatu».

**Итог:** 64 слова, 127 слогов. Речь ≈ 26,5–28,3 с, плюс паузы между блоками 3 × 0,34 ≈ 1,0 с, плюс задержка старта 0,4 с — голос заканчивается на ≈ 28–29,7 с. С хвостом логотипа ≈ 1,5 с ролик идёт **≈ 30–31 с** (Akademia 20–45 с, в рамках плана 28–32 с).

**Синхрон с кадрами (для раскадровки):** ф. 1 ≈ 0,4–3,2 (S1 ✓) · ф. 2 ≈ 3,2–7,5 (S2 ✓) · ф. 3 ≈ 7,9–11,7 (S3 ✓) · ф. 4 ≈ 11,7–16,1 (S4, сдвиг +1 с) · ф. 5 ≈ 16,4–20,8 (S5, сдвиг +1 с) · ф. 6 ≈ 21,2–26,0 (S6, сдвиг +1 с) · ф. 7 ≈ 26,0–28,5 (S7 ✓). Окончательно — по `words.json` после синтеза.

---

## Итоговый текст голоса (PL) — одна строка = одна фраза

1. Odsuwasz krzesło, a oparcie uderza w słup.
2. Rozmiar pergoli dobierasz nie do tarasu, tylko do stołu i krzeseł.
3. Licz około sześćdziesięciu centymetrów blatu na osobę.
4. Wokół stołu zostaw osiemdziesiąt, dziewięćdziesiąt centymetrów, żeby wstać.
5. Ktoś ma przechodzić za plecami? Wtedy raczej metr dziesięć, metr dwadzieścia.
6. Miejsce na słupy wybierasz dopiero na końcu, nie za krzesłami i nie w przejściu.
7. Sprawdź to miarką, zanim cokolwiek kupisz.

Русская калька: 1) Отодвигаешь стул — а спинка бьётся о столб. 2) Размер перголы подбираешь не под террасу, а под стол со стульями. 3) Считай около 60 см столешницы на человека. 4) Вокруг стола оставь 80–90 см, чтобы встать. 5) За спинами кто-то должен проходить? Тогда скорее 1,1–1,2 м. 6) Место для столбов выбираешь только в самом конце — не за стульями и не в проходе. 7) Проверь это рулеткой, прежде чем что-то покупать.

### Рекомендуемые вызовы синтеза

```json
["Odsuwasz krzesło, a oparcie uderza w słup. Rozmiar pergoli dobierasz nie do tarasu, tylko do stołu i krzeseł.", "Licz około sześćdziesięciu centymetrów blatu na osobę. Wokół stołu zostaw osiemdziesiąt, dziewięćdziesiąt centymetrów, żeby wstać.", "Ktoś ma przechodzić za plecami? Wtedy raczej metr dziesięć, metr dwadzieścia.", "Miejsce na słupy wybierasz dopiero na końcu, nie za krzesłami i nie w przejściu. Sprawdź to miarką, zanim cokolwiek kupisz."]
```
Паузы между блоками 0,30–0,38 с.

### Субтитры (≤ 32 знака в строке, ≤ 2 строки; числа цифрами, как на экране)

| # | Строка 1 | Строка 2 |
|---|---|---|
| 1 | Odsuwasz krzesło, (17) | a oparcie uderza w słup. (24) |
| 2 | Rozmiar pergoli dobierasz (25) | nie do tarasu, (14) |
| 3 | tylko do stołu i krzeseł. (25) | — |
| 4 | Licz około 60 cm blatu (22) | na osobę. (9) |
| 5 | Wokół stołu zostaw 80–90 cm, (28) | żeby wstać. (11) |
| 6 | Ktoś ma przechodzić za plecami? (31) | — |
| 7 | Wtedy raczej 110–120 cm. (24) | — |
| 8 | Miejsce na słupy wybierasz (26) | dopiero na końcu, (17) |
| 9 | nie za krzesłami (16) | i nie w przejściu. (18) |
| 10 | Sprawdź to miarką, (18) | zanim cokolwiek kupisz. (23) |

В субтитре 7 стоит «110–120 cm», как в аннотации S5, а не «1,1–1,2 m»: на экране одна система единиц.

### Альтернатива без цифр (если руководство не разрешит внешние цифры)

Вместо ф. 3–5 одним блоком (3 предложения, 20 слов, 36 слогов ≈ 7,5–8 с): «Zostaw przy stole tyle miejsca, żeby każdy mógł odsunąć krzesło i wstać. Ktoś ma przechodzić za plecami? Wtedy jeszcze więcej.» «A jeśli…» из v1-альтернативы заменено на вопрос: это тот же повтор RVN-0001. Блоки: A (1+2) / B (альтернатива) / D (6+7).

## Вопросы к координатору (не правки текста)

1. Ф. 7: финал «zanim cokolwiek kupisz» (стимул перед покупкой) или «przy swoim stole» (конкретный домашний тест)? Предлагаю первое.
2. Ф. 6 «Miejsce na słupy wybierasz» предполагает, что столбы можно сдвинуть за зону стульев. Если ответ руководства про пролёты RIVON (вопрос 2 в `script.md`) это ограничит, фразу оставить, но в кадре S6 показывать только реально допустимый шаг.
