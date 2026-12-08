# RVN-0001 «3 pytania do sprzedawcy drewna» — Polish Editor

Источник текста: `voice_script_v3.json` (5 фраз, ~31 с). Озвучка уже записана, поэтому правки предлагаются только для реальных ошибок или явно неестественных мест.

## Вердикт

**Обязательных правок нет.** Грамматических ошибок нет, ty-форма выдержана везде (zamówisz, zadaj, zabezpieczysz, ci), штампов ИИ нет, тон «спокойный специалист объясняет другу» попадает. Перезапись голоса не нужна.

Одна необязательная стилистическая правка (фраза 2, «na konstrukcji»): делать только если голос всё равно будут перезаписывать по другой причине.

## Разбор по фразам

### 1. «Zanim zamówisz drewno na pergolę, zadaj sprzedawcy trzy proste pytania. Pierwsze: jaka jest jego wilgotność?»
**Оставить как есть.**
- Грамматика верна. «Zanim zamówisz…» — естественный, не рекламный заход; хук сразу даёт пользу.
- «jego» формально может относиться и к «sprzedawcy» (м. р.), и к «drewno» (ср. р.), но у продавца «wilgotności» не бывает, поэтому слушатель однозначно понимает «влажность древесины». На слух заминки нет. Вариант «jaka jest wilgotność drewna?» был бы чуть точнее, но ради этого перезаписывать не стоит.
- «Pierwsze:» без слова «pytanie», а дальше «Drugie pytanie / Trzecie pytanie» — асимметрия естественна для устной речи (слово «pytania» только что прозвучало).

### 2. «Mokre belki schną dopiero na konstrukcji. I wtedy potrafią się skręcić, a nawet pęknąć.»
**Оставить как есть (необязательная правка: «na konstrukcji» → «w konstrukcji»).**
- О балках, которые сами являются частью конструкции, по-польски точнее «w konstrukcji» (ср. «drewno wbudowane w konstrukcję»); «na konstrukcji» звучит скорее как «лежат сверху на каркасе». Это неточность стиля, не ошибка: смысл понятен, носитель не споткнётся. В текстах публикаций ниже используется «w konstrukcji».
- «Mokre belki» — так говорят плотники и продавцы, нормально. «potrafią się skręcić, a nawet pęknąć» — живая разговорная конструкция («drewno potrafi się wypaczyć»), «skręcić się» — точный термин (кручение балки). Хорошо.
- Начало с «I wtedy» в устной речи нормально и даёт паузу перед последствием.

### 3. «Drugie pytanie: jaki wymiar mają belki po struganiu? Bo łącznik musi pasować do prawdziwego przekroju, a nie do tego z cennika.»
**Оставить как есть.**
- «jaki wymiar mają belki po struganiu» — именно так спросил бы покупатель на składzie drewna. «Bo…» — разговорно, подходит под тон «другу».
- «prawdziwego przekroju, a nie do tego z cennika» — живая и понятная формулировка (технически: «rzeczywisty» vs «nominalny», но «prawdziwy» для устной речи лучше).
- **Термин «łącznik»:** правильный. В устной речи одного слова «łącznik» достаточно, контекст (кадр с изделием) снимает неоднозначность. Полная форма «łączniki konstrukcyjne do drewna» нужна в описаниях и дескрипторе бренда, а не в живой фразе: в голосе она прозвучала бы как реклама. Плотницкий синоним — «łącznik ciesielski», но фирменный термин RIVON лучше не размывать.

### 4. «Trzecie pytanie: czy drewno było impregnowane? A jeśli tak, to czym? Od tego zależy, jak i kiedy je zabezpieczysz.»
**Оставить как есть.**
- Грамматика верна, «je» однозначно = drewno. Короткий уточняющий вопрос «A jeśli tak, to czym?» хорошо держит ритм. «zabezpieczysz» — естественный глагол (zabezpieczyć drewno = защитить покрытием).

### 5. «Trzy pytania. A oszczędzą ci sporo nerwów.»
**Оставить как есть.**
- «oszczędzić komuś nerwów» — правильная идиома (родительный падеж), «sporo nerwów» — разговорно и естественно. «A» здесь означает «а ведь», противопоставление «всего три вопроса — а сэкономят нервы»; с точкой это передаёт устную паузу. Не штамп, не призыв.

### Ритм и регистр в целом
- Ритм хороший: вопрос → короткое следствие → следующий вопрос. Фраза 1 самая длинная (~17 слов), но в ней две смысловые части, и пауза перед «Pierwsze:» её делит.
- Регистр: ty-форма везде, без канцелярита и без «радийной» интонации. Штампов вроде «W dzisiejszym filmie», «Odkryj», «To zmieni wszystko» нет.
- Первые слова «Zanim zamówisz…» — первый ролик серии, повторов нет. Последующим роликам не начинать с «Zanim…».

### Для Research (не правка текста)
Утверждения в голосе требуют записей в `sources`: (1) сырая древесина при высыхании в конструкции может скручиваться и растрескиваться; (2) размер после строгания меньше номинального или может отличаться от прайса; (3) от вида пропитки зависит способ и срок последующей защиты (например, после пропитки под давлением). Цифры влажности в текстах не приводятся сознательно, пока нет источника.

---

## (a) Заголовок хука (≤ 5 слов)

**Основной:** `3 pytania do sprzedawcy drewna` (5 слов). Перенос для 92–120 px Manrope 700: `3 pytania do` / `sprzedawcy drewna`.

Запасные варианты:
- `Zanim zamówisz drewno` (3 слова; дублирует первые слова голоса, усиливает их)
- `Zapytaj o to sprzedawcę` (4 слова)

## (b) Субтитры (≤ 32 знака в строке, ≤ 2 строки)

Совпадают с текстом голоса дословно (склейка блоков фразы через пробел = исходная фраза, проверено скриптом). Перенос строки — `\n` в `captions.json`. Висячих однобуквенных слов в конце строки нет. Всего 13 блоков, 22 строки. Тайминги — по транскрипции записанного голоса (faster-whisper).

| # | Фраза | Строка 1 | Строка 2 |
|---|---|---|---|
| 1 | 1 | Zanim zamówisz drewno (21) | na pergolę, (11) |
| 2 | 1 | zadaj sprzedawcy (16) | trzy proste pytania. (20) |
| 3 | 1 | Pierwsze: (9) | jaka jest jego wilgotność? (26) |
| 4 | 2 | Mokre belki schną (17) | dopiero na konstrukcji. (23) |
| 5 | 2 | I wtedy potrafią się skręcić, (29) | a nawet pęknąć. (15) |
| 6 | 3 | Drugie pytanie: jaki wymiar (27) | mają belki po struganiu? (24) |
| 7 | 3 | Bo łącznik musi pasować (23) | do prawdziwego przekroju, (25) |
| 8 | 3 | a nie do tego z cennika. (24) | — |
| 9 | 4 | Trzecie pytanie: (16) | czy drewno było impregnowane? (29) |
| 10 | 4 | A jeśli tak, to czym? (21) | — |
| 11 | 4 | Od tego zależy, jak i kiedy (27) | je zabezpieczysz. (17) |
| 12 | 5 | Trzy pytania. (13) | — |
| 13 | 5 | A oszczędzą ci sporo nerwów. (28) | — |

Фраза 5 разбита на два блока специально: если «A oszczędzą…» появится вместе с «Trzy pytania.», пуант будет виден до паузы.

## (c) Тексты публикаций

Во всех текстах: «wizualizacja» ровно один раз, «Głos: AI» есть. Нет цен, прочности, сертификатов, сроков монтажа. Факты те же, что в голосе. На площадках дополнительно включить штатную метку ИИ-контента (TikTok требует метку для реалистичного ИИ-аудио, Meta и YouTube — раскрытие; см. `RESEARCH/licenses_and_stack.md`).

### Instagram (628 знаков с хэштегами, 587 без них; 5 хэштегов)

```
Zanim zamówisz drewno na pergolę, zadaj sprzedawcy trzy pytania.

1. Jaka jest wilgotność drewna? Mokre belki schną dopiero w gotowej konstrukcji i wtedy potrafią się skręcić albo pęknąć.
2. Jaki wymiar mają belki po struganiu? Przekrój z cennika i ten rzeczywisty mogą się różnić, a łącznik musi pasować do tego, co faktycznie przyjedzie.
3. Czy drewno było impregnowane, a jeśli tak, to czym? Od tego zależy, jak i kiedy je zabezpieczysz.

Odpowiedzi najlepiej mieć na piśmie, choćby w SMS-ie.

Film to wizualizacja 3D. Głos: AI.

O co jeszcze pytasz sprzedawcę, zanim zamówisz drewno?

#pergola #drewno #ogród #działka #RIVON
```

### Facebook (424 знака с хэштегами, 399 без них)

```
Trzy pytania do sprzedawcy, zanim zamówisz drewno na pergolę:

– Jaka jest wilgotność? Mokre belki schną dopiero w konstrukcji i mogą się skręcić albo pęknąć.
– Jaki wymiar mają belki po struganiu? Łącznik musi pasować do rzeczywistego przekroju, nie do tego z cennika.
– Czy drewno było impregnowane, a jeśli tak, to czym?

Film to wizualizacja 3D. Głos: AI.

O co jeszcze warto zapytać sprzedawcę?

#pergola #drewno #ogród
```

### TikTok (108 знаков вместе с 3 хэштегами)

```
3 pytania do sprzedawcy, zanim zamówisz drewno na pergolę. Wizualizacja 3D. Głos: AI #pergola #drewno #ogród
```

### YouTube Shorts

Название (57 знаков):
```
3 pytania do sprzedawcy, zanim zamówisz drewno na pergolę
```

Описание (437 знаков с хэштегами, 412 без них):
```
Zanim zamówisz drewno na pergolę, zapytaj sprzedawcę o trzy rzeczy: jaka jest wilgotność drewna, jaki wymiar mają belki po struganiu i czy drewno było impregnowane (a jeśli tak, to czym). Mokre belki schną dopiero w konstrukcji i mogą się skręcić albo pęknąć. Łącznik musi pasować do rzeczywistego przekroju, nie do wymiaru z cennika.

Film to wizualizacja 3D. Głos: AI.
RIVON – łączniki konstrukcyjne do drewna.

#pergola #drewno #ogród
```

Примечания:
- «wizualizacja 3D» — естественная польская формулировка для CGI; «CGI» как слово польскому домовладельцу менее понятно.
- Хэштеги с польскими буквами (#ogród, #działka) на всех площадках работают.
- Совет «Odpowiedzi najlepiej mieć na piśmie» (IG) — практическая рекомендация, не утверждение о продукте; при желании можно убрать, IG останется в пределах 400–700 (573 знака).
