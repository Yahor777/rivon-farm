# RVN-0061 «Trzy sposoby na pergolę z RIVON» — польская редактура, голос и пакет поста (Polish Editor, 25.12.2026)

Источники: `script.md` v1, `idea.md`; `AUTOMATION/PLAN_XMAS.md` (высший приоритет), `CLAUDE.md`; `AUDIO_LIBRARY/voice/rivon_voice.json` (метод v3); `BRAND/brand_standard.md` §2–3. Сверка повторов: первые строки, вопросы и хэштеги во всех `READY/*/post.md` и `IN_PRODUCTION/*/polish_edit.md`, начала голосов RVN-0001/0004/0005/0007/0009/0010/0019. Темп сверен с `words_final.json` записей RVN-0004 и RVN-0007.

## 0. Вердикт
Голос — 3 блока, 7 коротких предложений, 31 слово, 63 слога. Каждый блок начинается с вопроса и звучит на своей станции: «Masz już drewno?» → «A jeśli nie masz?» → «Wolisz gotową?». Ответы — три утверждённых способа. Последняя фраза даёт счёт из названия и общий знаменатель: łączniki те же. Блоки v1 и v3 кончаются словом «łączniki»: кольцо. Цифр, цен и сравнений нет.

## 1. Разбор по фразам

**1. «Masz już drewno na pergolę?»** Хук-вопрос: 1,6 с, тема («drewno», «pergola») ясна сразу, зритель сам себя относит к одной из групп. С «Masz» в серии не начинался ни один голос (Zanim, Pusty, Tego, Wkopany, Jedno, Wieczór, Odsuwasz). «Już» делает вопрос живым: у многих брус действительно уже лежит.

**2. «Wtedy bierzesz same łączniki.»** «Bierzesz» — разговорное слово плотника, без «zamów» и «kup». Ударные «same łączniki» в конце, пока станция 1 ещё в кадре. О подготовке своего дерева голос молчит (размер и строгание не называем), одна нейтральная фраза есть в посте.

**3. «A jeśli nie masz?»** Возвращает к первому вопросу. Ложится на переезд к станции 2, поэтому пауза не пустая.

**4. «Weź łączniki z naszym drewnem, impregnowanym zanurzeniowo.»** Формула серии «łączniki z naszym drewnem» и один проверенный факт. Согласование: «z drewnem impregnowanym» (твор. падеж). «Zanurzeniowo» в конце — специальное слово, но понятное: «zanurzyć» знает каждый. Без «lepiej», «chroni», «na lata». «Dołożymy nasze drewno» отклонено: «dołożyć» слышится как «дадим в подарок».

**5. «Wolisz gotową?»** Женский род однозначно указывает на перголу («drewno» дало бы «gotowe»), и она в этот момент входит в кадр. Вопрос не требует рода от зрителя, в отличие от «Nie chcesz robić tego sam?».

**6. «Zrobimy całość z montażem.»** Утверждённая формула с живым глаголом: видно, кто делает. Без сроков и «pod klucz».

**7. «Trzy sposoby, te same łączniki.»** Итог и название. Ударение на «łączniki», то есть на том, что RIVON и делает. Проверяется глазами: та же раскладка дважды и те же детали в перголе.

### Отклонено
- «Pergolę zamówisz u nas na trzy sposoby» в начале: звучит как реклама магазина, а интерес появляется только после третьей секунды.
- «Pierwszy… drugi… trzeci…»: схема RVN-0001, и «Drugie» модель читает с ошибками (`known_issues`).
- «Komplet / zestaw / wszystkie łączniki na pergolę»: утверждение о комплектации. Крепёж и состав заказа не подтверждены.
- «Wystarczą same łączniki»: неправда, нужны ещё фундамент и крепёж.
- «Trzy sposoby, jedna pergola»: рекламный слоган, и он обещает одинаковый результат с любым деревом.
- Бренд в голосе: есть логотип и название ролика, а «RIVON» в синтезе — лишний риск произношения.
- «Stal ocynkowana ogniowo…» в голосе: уже звучит в RVN-0010. В посте есть.

## 2. Голос — финальный текст

| блок | станция | PL (голос = субтитры) | слов | слогов | RU |
|---|---|---|---|---|---|
| v1 | 1 | Masz już drewno na pergolę? Wtedy bierzesz same łączniki. | 9 | 8 + 9 = 17 | У тебя уже есть дерево на перголу? Тогда берёшь только соединители. |
| v2 | 2 | A jeśli nie masz? Weź łączniki z naszym drewnem, impregnowanym zanurzeniowo. | 11 | 5 + 18 = 23 | А если нет? Возьми соединители с нашим деревом, пропитанным погружением. |
| v3 | 3 | Wolisz gotową? Zrobimy całość z montażem. Trzy sposoby, te same łączniki. | 11 | 5 + 8 + 10 = 23 | Хочешь готовую? Сделаем всё целиком, с монтажом. Три способа, те же самые соединители. |

### Задания синтеза (`voice_jobs_draft.json`, записан)
```json
[
  {"id": "v1", "text": "Masz już drewno na pergolę? Wtedy bierzesz same łączniki."},
  {"id": "v2", "text": "A jeśli nie masz? Weź łączniki z naszym drewnem, impregnowanym zanurzeniowo."},
  {"id": "v3", "text": "Wolisz gotową? Zrobimy całość z montażem. Trzy sposoby, te same łączniki."}
]
```
Метод v3: continuation-клонирование, без стилевых префиксов, cfg 2.0, 10 шагов, 3 seed на блок, 2–3 предложения на вызов.

### Длительность

| блок | чистая речь при 5 слог/с | с паузами 0,25 с | рабочая (паузы 0,45 с) | медленно (4,6 слог/с, паузы 0,5 с) | место в монтаже (рабочая) |
|---|---|---|---|---|---|
| v1 | 3,4 | 3,65 | **3,85** | 4,2 | 0,30 → 4,15 (f9–125) |
| v2 | 4,6 | 4,95 | **5,15** | 5,6 | 4,50 → 9,65 (f135–290) |
| v3 | 4,6 | 5,2 | **5,6** | 6,1 | 10,00 → 15,60 (f300–468) |

- В v2 и v3 учтена запятая (0,1 с). Рабочая оценка берёт 0,45 с, потому что в RVN-0007 паузы между предложениями вышли 0,40 и 0,72 с. Между блоками 0,35 с.
- v1 на 0,15 с короче нижней границы метода (4 с). Это допустимо: два предложения, интонация не рвётся. В RVN-0004 v1 был 3,1 с и принят.
- Логотип f480 (16,0 с): запас после голоса 0,4 с. **При медленном варианте** голос кончается ≈ 16,9 с и не помещается даже в 18 с. Порядок действий: (1) другой seed; (2) подрезать паузы внутри блоков до 0,35 с; (3) логотип f495, ролик 540 кадров, голос до 16,2 с; (4) резерв текста.
- **Резервы текста:** v2 «Nie masz? Weź łączniki z naszym drewnem, impregnowanym zanurzeniowo.» (−3 слога); v3 «Wolisz gotową? Weź całość z montażem. Trzy sposoby, te same łączniki.» (−2 слога). Если голос выйдет быстрым (v3 < 5,2 с), лучше «Wolisz gotową pergolę?» (+3 слога): понятнее на слух. Менять текст — менять и субтитр.

### Произношение и проверки TTS
- **Три вопроса** («pergolę?», «masz?», «gotową?») — подъём тона. Прочитанные как утверждение ломают смысл всего блока; для выбора seed это важнее остальных метрик.
- **Короткие начала v2 и v3**: пауза после вопроса ≤ 0,6 с, иначе звучит как заголовок.
- **«Masz już»** [maʂ juʂ]: оба слова слышны. **«bierzesz»** [ˈbjɛʐɛʂ].
- **«Weź łączniki»** [vɛʑ wɔnt͡ʂˈɲiki]: «Weź» не проглотить.
- **«impregnowanym zanurzeniowo»** [imprɛɡnɔˈvanɨm zanuʐɛˈɲɔvɔ]: главный риск. «Zanurzeniowe» или «zanurzeniowa» в транскрипте — ошибка.
- **«z montażem»** [zmɔnˈtaʐɛm], **«te same»** (не «ta sama»). Конечное -ę в «pergolę» может звучать как [ɛ]: норма.

## 3. Субтитры (Manrope 600, 44 px, ≤ 2 строк × ≤ 32 знаков)
Склейка карточек дословно равна голосу (проверено Python).

| карточка | блок | Строка 1 | Строка 2 | ≈ время, с | ≈ кадры |
|---|---|---|---|---|---|
| 1 | v1 | Masz już drewno na pergolę? (27) | — | 0,30–2,30 | 9–69 |
| 2 | v1 | Wtedy bierzesz same łączniki. (29) | — | 2,35–4,35 | 70–130 |
| 3 | v2 | A jeśli nie masz? (17) | — | 4,50–5,90 | 135–177 |
| 4 | v2 | Weź łączniki z naszym drewnem, (30) | impregnowanym zanurzeniowo. (27) | 5,95–9,85 | 178–295 |
| 5 | v3 | Wolisz gotową? (14) | — | 10,00–11,40 | 300–342 |
| 6 | v3 | Zrobimy całość z montażem. (26) | — | 11,45–13,40 | 343–402 |
| 7 | v3 | Trzy sposoby, (13) | te same łączniki. (17) | 13,50–15,85 | 405–475 |

Все карточки держатся ≥ 1,4 с. Карточка 7 уходит до логотипа (f480).

## 4. Подписи станций: не ставим
1. Субтитр есть на каждой станции почти всё время. Подпись рядом — второй элемент текста одновременно, а `brand_standard.md` §3 разрешает один.
2. Она повторила бы то же самое: «Same łączniki» есть в карточке 2, «Łączniki z naszym drewnem» — в 4, «Całość z montażem» — в 6. Без звука ролик понятен по субтитрам.
3. Заменить субтитры подписями нельзя: потеряются вопросы, на которых держится хук, и доступность без звука.

Слова «Trzy sposoby na pergolę» можно поставить на обложку: там это единственный текст.

## 5. Чем отличается от предыдущих постов
- Первая строка IG начинается с «Drewno»: такого начала поста в серии нет.
- Вопросы новые: IG «Który sposób byłby dla ciebie?», FB «Leży u was drewno, które czeka na swoją pergolę?».
- Новые хэштеги: #pergoladrewniana, #drewnonapergolę. Наборы не совпадают ни с одним в серии.
- Способы покупки были одной строкой в 0004 и 0007, здесь они и есть содержание, поэтому расписаны.

## 6. Пакет поста (post.md)

````markdown
# RVN-0061 — Trzy sposoby na pergolę z RIVON

Detail · 1080×1920 · 30 fps · 17,5 s · Głos: AI (syntetyczny, VoxCPM2)

Перед публикацией (для владельца): на каждой площадке включить метку ИИ-контента — в ролике синтетический голос (Instagram/Facebook — «Метка ИИ» / AI info, YouTube — раскрытие изменённого или синтетического контента, TikTok — «Контент, созданный ИИ»). Ролик — 3D-визуализация: не съёмка и не реализация клиента; двор, кирпичная стена и фоновый звук сделаны при производстве. В комментариях, скорее всего, спросят о цене, о том, что входит в заказ (крепёж), где вы делаете монтаж и подойдёт ли своё дерево, — в ролике и постах этого нет, ответы за вами. Автоматически не публикуем — публикует владелец.

## Instagram (Reels)
```
Drewno na pergolę może być twoje albo nasze. Możesz też zostawić nam całość.

Na filmie po kolei:
– same łączniki, gdy drewno masz już swoje i przygotowujesz je we własnym zakresie,
– łączniki z naszym drewnem: słupy, belki i krokwie, impregnowane zanurzeniowo,
– całość z montażem.

Za każdym razem widać te same łączniki: Stopa, Trojak 3D i Mocowanie belek 2. Stal ocynkowana ogniowo, malowana proszkowo na czarno.

To przykładowa pergola, nie realizacja u klienta.
Film to wizualizacja 3D. Głos: AI.

Który sposób byłby dla ciebie?

#pergola #pergoladrewniana #drewnonapergolę #RIVON
```

## Facebook (Reels)
```
Pod ceglaną ścianą leżą same czarne łączniki. Kawałek dalej te same łączniki i stos drewna, a na końcu stoi gotowa pergola.

To trzy sposoby na pergolę z RIVON: same łączniki, łączniki z naszym drewnem albo całość z montażem. Nasze drewno jest impregnowane zanurzeniowo, a łączniki to stal ocynkowana ogniowo, malowana proszkowo na czarno.

Film to wizualizacja 3D. Głos: AI.

Leży u was drewno, które czeka na swoją pergolę?

#pergola #pergoladrewniana #RIVON
```

## TikTok
```
Własne drewno i same łączniki, łączniki z naszym drewnem albo całość z montażem. Trzy sposoby na pergolę z RIVON. Film to wizualizacja 3D. Głos: AI. #pergola #drewnonapergolę #RIVON
```

## YouTube Shorts
Tytuł:
```
Trzy sposoby na pergolę z RIVON
```
Opis:
```
Masz własne drewno, potrzebujesz drewna czy wolisz gotową pergolę? Kamera przesuwa się wzdłuż ceglanej ściany i pokazuje po kolei trzy możliwości.

1. Same łączniki: drewno masz już swoje i przygotowujesz je we własnym zakresie.
2. Łączniki z naszym drewnem: słupy, belki i krokwie, impregnowane zanurzeniowo.
3. Całość z montażem.

Na filmie są łączniki Stopa, Trojak 3D i Mocowanie belek 2. Stal ocynkowana ogniowo, malowana proszkowo na czarno.
To przykładowa pergola, nie realizacja u klienta.
Film to wizualizacja 3D. Głos: AI.
RIVON – łączniki konstrukcyjne do drewna.

#pergola #pergoladrewniana #RIVON
```

Okładka: cover.jpg — stos drewna z łącznikami na pierwszym planie (≈ kadr 200–240) albo cała pergola tuż przed logo (≈ kadr 455–478); bez napisu lub z tytułem „Trzy sposoby na pergolę” (numer kadru wybiera montaż).
````

### Заметки к тексту
- **«Za każdym razem widać te same łączniki…»** — сказано о кадре, а не о составе любого заказа: для другой конструкции набор может быть другим.
- **«we własnym zakresie»** — своё дерево готовит клиент (CLAUDE.md, 09.12). Без размера и строгания, без рода.
- **«stos drewna»**, «pod ceglaną ścianą», «po kolei» — сверить с финальным рендером. Чего в кадре нет, убрать.
- Номера 1–3 в YouTube — счёт вариантов, как «trzy».
- Тире «–» (en dash), кавычки в описании обложки „…”.

## 7. Самопроверка фактов

| # | Утверждение | Где | Вердикт | Источник |
|---|---|---|---|---|
| 1 | Три способа: same łączniki / z naszym drewnem / całość z montażem | голос, все тексты | OK | PLAN_XMAS «Можно»; CLAUDE.md 15.12 |
| 2 | Дерево RIVON — impregnowane zanurzeniowo | голос v2, IG, FB, YT | OK, без сравнений и обещаний | PLAN_XMAS «Можно»; CLAUDE.md 09.12 |
| 3 | Łączniki те же во всех вариантах | голос v3, IG, FB | OK при одинаковых раскладках | `layout.json`; проверить на рендере |
| 4 | Słupy, belki, krokwie — дерево | IG, YT | OK | `layout.json` |
| 5 | Названия изделий | IG, YT | OK | PLAN_XMAS «Можно» |
| 6 | «Stal ocynkowana ogniowo, malowana proszkowo na czarno» | IG, FB, YT | OK | PLAN_XMAS «Можно» |
| 7 | Своё дерево клиент готовит сам | IG, YT | OK | CLAUDE.md 09.12 |
| 8 | «Film to wizualizacja 3D.» / «Głos: AI.» | все тексты | OK | CLAUDE.md; `rivon_voice.json` |
| 9 | Размеры, количество деталей, цены, сроки, гарантия, сертификаты, порода, «bez pozwoleń», ciśnieniowa | — | NOT USED | PLAN_XMAS «Нельзя» |
| 10 | «Komplet», «zestaw», «wszystko w cenie», «pod klucz» | — | NOT USED | не подтверждено |

## 8. Риски для записи, монтажа и QA
1. **Интонация вопросов.** Whisper её не проверяет: сравнить F0 в конце вопросов (подъём) и отметить для прослушивания владельцем.
2. **«zanurzeniowo»** — уверенность ≥ 0,8 и точное окончание.
3. **Длина v3** — см. порядок действий в §2.
4. **Сдвиг станций.** «Same łączniki» не должно звучать, когда штабель уже в центре, а «z naszym drewnem» — пока его не видно.
5. **Субтитр на łącznikach.** Зона y ≈ 1250–1380 должна быть на брусчатке.
