# RVN-0004 «Pusty taras, a potem pergola» — польская редактура, голос и пакет поста (Polish Editor, 25.12.2026)

Источники: `script.md` v1 (25.12.2026), `idea.md`, `SCRIPT_APPROVED.md`; `AUTOMATION/PLAN_XMAS.md` (высший приоритет: «Только подтверждённые факты», «Можно / Нельзя»), `CLAUDE.md`; `AUDIO_LIBRARY/voice/rivon_voice.json` (метод v3: `blocks`, `style.emphasis`, `known_issues`, `assembly`). Формат: `IN_PRODUCTION/RVN-0010/polish_edit.md`, `IN_PRODUCTION/RVN-0010/voice_jobs_draft.json`, `READY/RVN-0010/post.md`. Сверка повторов: первые строки IG, вопросы и хэштеги во всех `READY/*/post.md` и `IN_PRODUCTION/*/polish_edit.md`, тексты голосов RVN-0001/0005/0009/0010/0019. Новых фактов не добавлено.

Монтаж (из задания): 16,0 с = 480 кадров, 30 fps. 0–4,7 с «до» (пустая терраса), шторка ≈ 3,5–4,3 с (script: f100–130) → «после» на том же движении камеры; 4,7–10,0 с подлёт к угловому Trojak 3D; 10,0–16,0 с выезд на общий план; логотип с 14,0 с. Людей и еды нет.

## 0. Вердикт

**Оба блока переписаны. Строка о трёх способах покупки идёт только в пост, в голос не входит.** Главные причины правки:
- блок v2 черновика почти дословно повторяет схему RVN-0010 («…, a w narożnikach łączniki …»);
- фраза-пуант «I nagle…» отстаёт от события (шторки) примерно на 7 с.

Новый голос построен как кольцо. v1 заканчивается словом «cienia» («ни клочка тени»). v2 заканчивается образом тени от krokwi, которую зритель в этот момент видит на общем плане. Ударные слова стоят в конце фраз (`style.emphasis`). Цифр нет, «stal ocynkowana…» в голосе не повторяется (уже звучит в RVN-0010).

Черновик (для истории):
```
v1: Pusty taras przy domu. Gołe płyty i pełne słońce.
v2: Drewniane słupy, belki i krokwie, a w narożnikach łączniki RIVON. I nagle chce się tu siedzieć.
```

### Почему три способа покупки — только в пост
1. **Не влезает.** Вариант из script.md «Same łączniki, z naszym drewnem albo całość z montażem.» — 16 слогов. Вместе с первой фразой v2 (≥ 19–21 слог) получается ≥ 35–37 слогов, то есть ≈ 7,4–8,4 с с паузой. Это больше лимита 7,5 с и почти упирается в потолок метода (8 с). Если ставить строку вместо пуанта, теряется вся мысль ролика («здесь хочется сидеть»).
2. **Слабый конец.** Фраза кончается на «z montażem»: продажная концовка с ударением на услуге, а не на образе. Это противоречит CLAUDE.md («не реклама интернет-магазина») и `style.emphasis`. Без вводного глагола («Kupisz…», ещё +2 слога) фраза на слух непонятна: перечень без сказуемого сразу после описания углов перголы.
3. **Не опережать слот 11.** В PLAN_XMAS есть отдельный ролик с голосом «Trzy sposoby na pergolę z RIVON», где этот факт — главная мысль. Если сказать его здесь мимоходом, слот 11 потеряет новизну.
4. В посте факт работает лучше: он читается, без лимита по времени, в формулировке, близкой к утверждённой.

## 1. Разбор по фразам

### Блок v1 (≈ 0,35–3,6 с, «до»)

#### Ф. 1. «Pusty taras przy domu.» → **«Pusty taras.»** (обязательно, из-за времени)
- **Тайминг.** Черновик v1 — 16 слогов. При 5 слог/с и паузе между предложениями (0,2–0,3 с) это ≈ 3,4 с. Голос закончился бы ≈ 3,75 с, уже на шторке. Новый v1 — 15 слогов, и вторая фраза длиннее, но несёт смысл (см. ф. 2).
- **«Przy domu» показывает картинка:** дом с HS-дверью стоит прямо за террасой с первого кадра. Голос не должен описывать очевидное.
- **«Pusty taras.»** — хук в первую секунду (уроки RVN-0001, PLAN_XMAS) и рабочее название ролика. Ударение падает на «taras» в конце.
- Первое слово «Pusty» не встречается в начале ни одного голоса серии (Zanim — 0001, Tego — 0005, Jedno — 0009, Wieczór — 0010, Odsuwasz — 0019). Первые строки постов (Zanim, Niskie zimowe słońce, Ta pergola, Zaczynamy, Stół już nakryty, Gdyby, Z bliska, Gdzie tu) тоже начинаются иначе.
- Риск TTS: короткое предложение из двух слов модель может прочитать как «заголовок» с длинной паузой. Пауза после «taras.» должна быть ≤ 0,35 с (`assembly.gaps`), иначе взять другой seed.

#### Ф. 2. «Gołe płyty i pełne słońce.» → **«Gołe płyty i ani skrawka cienia.»** (желательно)
- «Pełne słońce» верно, но это нейтральная констатация. «Ani skrawka cienia» — живая разговорная идиома («ни клочка тени»), так плотник и сказал бы. Она называет **проблему**, которую решает картинка «после»: полосатая тень от krokwi. Голос задаёт вопрос, шторка на него отвечает, и это происходит без единого рекламного слова.
- Ударное «cienia» в конце фразы приходится на начало шторки (≈ 3,2–3,6 с). Тень появляется на экране как раз после того, как прозвучало слово «тень».
- «Gołe płyty» оставлено: так носитель и говорит о плиточной террасе без мебели.
- Факт кадра: script.md, X04B — «полуденное солнце, жёсткие тени, ни мебели, ни тени». **Проверить на рендере** (§7, риск 1): если тень от дома падает на плиты, вернуть «Gołe płyty i pełne słońce.»

### Блок v2 (≈ 5,0–12,5 с, ≤ 7,5 с речи)

#### Ф. 3. «Drewniane słupy, belki i krokwie, a w narożnikach łączniki RIVON.» → **«Słupy i belki z drewna, a w każdym rogu spina je czarny Trojak trzy de.»** (обязательно)
- **Повтор RVN-0010.** Там звучит «Nad nim drewniane krokwie, a w narożnikach łączniki Trojak trzy de.»: тот же каркас «drewniane …, a w narożnikach łączniki …». Два Projects-ролика подряд с одной и той же фразой — заметный шаблон. Новая фраза построена иначе: глагол «spina» и инверсия OVS, естественная для польского, когда ударное подлежащее стоит в конце.
- **Конец на бренде.** «…łączniki RIVON» в конце фразы звучит как рекламный тег. К тому же камера в этот момент показывает крупно **Trojak 3D**, и голос должен назвать то, что видно. «Czarny Trojak trzy de» в конце фразы совпадает с крупным планом (≈ 8,4–9,6 с при кадре 4,7–10,0 с).
- **Перечень из трёх через запятые** («słupy, belki i krokwie») — риск лишних пауз VoxCPM2 (`odd_pauses`, ср. RVN-0010 ф. 4). «Słupy i belki z drewna» — одна дуга, ударное «drewna» в конце. Krokwie названы во второй фразе, там, где их тень видна на общем плане.
- **Точность.** Trojak 3D соединяет столб и верхние балки, а krokwie сидят в Mocowanie belek 2 (CLAUDE.md, «Правила монтажа»). Поэтому «spina je» относится к «słupy i belki», не к krokwiom. «Je» — правильная форма для неличного мн. ч. «W każdym rogu» верно: Trojak стоит на всех четырёх углах (layout.json TROJAK_C1…C4 по script.md). Это не число. «Rogu» разговорнее «narożniku» и снимает повтор слова из RVN-0010.
- «Czarny» — цвет, видимый в кадре, не новый факт. «Stal ocynkowana ogniowo, malowana proszkowo na czarno» в голос не берём, как и просили (уже звучит в RVN-0010). В посте есть.
- Название изделия не склоняется: «Trojak trzy de» в именительном падеже, подлежащее.

#### Ф. 4. «I nagle chce się tu siedzieć.» → **«W cieniu krokwi aż chce się posiedzieć.»** (обязательно)
- **«Nagle» не совпадает со временем.** «Вдруг» относится к превращению (шторка ≈ 3,5–4,3 с), а фраза звучит ≈ 9,5–12 с, после подлёта к Trojak. На слух «вдруг» ни к чему не привязано. Кроме того, «i nagle» — затёртый рассказный ход.
- **Кольцо с v1.** «Ani skrawka cienia» → «W cieniu krokwi». На общем плане (с 10,0 с) зритель видит полосатую тень от krokwi на столе и плитах (script.md, кадр C). Голос называет её в тот момент, когда она на экране.
- **«Aż chce się posiedzieć»** — естественная разговорная конструкция («прямо хочется посидеть»), спокойная, без восклицания и без призыва. «Posiedzieć» мягче «siedzieć»: посидеть какое-то время. Ударное слово в конце, конец чистый, без носового гласного (ср. `known_issues`: денасализация финального -ę). Вариант «usiąść» отклонён: финал «-siąść» с ą + ść — риск артикуляции.
- Это образ, не утверждение о продукте: ни «защищает от солнца», ни процентов тени. Слово «nasz» и «klient» не звучат, рассказа о реальных хозяевах нет.

### Ритм и регистр
- 4 предложения, ни одного обращения к зрителю, ни одного штампа («Wyobraź sobie», «Idealne miejsce», «Odkryj», «Zobacz, jak…», «metamorfoza»), без восклицаний.
- Ход голоса повторяет монтаж: пусто, без тени (A, «до») → шторка (без голоса) → углы, Trojak 3D (B) → тень krokwi, хочется сесть (C).

## 2. Голос — финальный текст

| блок | # | PL (голос = субтитры) | слов | ≈ слогов | RU |
|---|---|---|---|---|---|
| v1 | 1 | Pusty taras. | 2 | 4 | Пустая терраса. |
| v1 | 2 | Gołe płyty i ani skrawka cienia. | 6 | 11 | Голые плиты и ни клочка тени. |
| v2 | 3 | Słupy i belki z drewna, a w każdym rogu spina je czarny Trojak 3D. | 15 | 21 | Столбы и балки из дерева, а в каждом углу их соединяет чёрный Trojak 3D. |
| v2 | 4 | W cieniu krokwi aż chce się posiedzieć. | 7 | 10 | В тени стропил прямо хочется посидеть. |

Всего 30 слов, ≈ 46 слогов (черновик: 25 слов, ≈ 44 слога). Слоги посчитаны Python, «i» перед гласной считается неслоговым.

### Задания синтеза (`voice_jobs_draft.json`, записан)
```json
[
  {"id": "v1", "text": "Pusty taras. Gołe płyty i ani skrawka cienia."},
  {"id": "v2", "text": "Słupy i belki z drewna, a w każdym rogu spina je czarny Trojak trzy de. W cieniu krokwi aż chce się posiedzieć."}
]
```
- Метод v3 (`rivon_voice.json`): continuation-клонирование, prompt_wav = live-клип, reference_wav = опора тембра, **без стилевых префиксов в тексте**, cfg 2.0, 10 шагов, 3 seed на блок. Действует правило `blocks` (2–3 предложения на вызов), а не устаревшее `params.one_sentence_per_call`, как в RVN-0010.
- **Осознанное отступление по v1.** `blocks` требует 4–8 с на блок, а v1 по монтажу должен уложиться в 0,35–3,6 с, то есть ≈ 3,0–3,25 с речи. Главная цель правила — не синтезировать одиночные предложения (ломается интонация) — выполнена: в блоке 2 предложения. Короче 4 с по RAM и интонации — не проблема. Если в 3 seed интонация v1 окажется «обрубленной», взять 3 дополнительных seed (4–6), текст не менять.
- **Оценка длительности** (≈ 5 слог/с по заданию; нижняя граница — 4,6 слог/с, калибровка RVN-0010/0019; пауза между предложениями 0,2–0,3 с). В записях RVN-0001/0005 (words.json) живой темп ≈ 5,5–5,7 слог/с, так что оценка с запасом.

| блок | слогов | речь, с (5,0 → 4,6 слог/с) | с паузой, с | окно | старт → конец (оценка) |
|---|---|---|---|---|---|
| v1 | 15 | 3,0 → 3,3 | 3,2 → 3,5 | 0,35–3,6 | 0,35 → 3,55 (… 3,85 в худшем случае) |
| v2 | 31 | 6,2 → 6,7 | 6,45 → 7,0 | 5,0–12,5 (≤ 7,5) | 5,00 → 11,45 (… 12,0) |

- Синхрон (оценка): «czarny Trojak trzy de» ≈ 8,4–9,6 с, крупный план Trojak 4,7–10,0 с. «W cieniu krokwi» ≈ 9,5–10,5 с, начало выезда (10,0 с). «posiedzieć» ≈ 11,0–12,0 с, общий план с тенью. Логотип с 14,0 с, запас после голоса ≥ 2,0 с. Пауза между блоками ≈ 1,4 с: шторка и начало подлёта идут без голоса, это задано монтажом, а не `assembly.gaps` (тот регулирует паузы внутри непрерывной речи).
- **Если v1 > 3,4 с** (конец позже ≈ 3,75 с), резерв: **«Pusty taras. Płyty i ani skrawka cienia.»** (13 слогов, −0,4 с). Субтитр 2: «Płyty i ani skrawka cienia.» (27). Пост не меняется.
- **Если v2 > 7,5 с**, резерв: убрать «czarny» → «…a w każdym rogu spina je Trojak trzy de.» (29 слогов, −0,4 с). Субтитр 4: «a w każdym rogu spina je» / «Trojak 3D.».
- После записи все тайминги пересчитать по faster-whisper (words.json).

### Произношение и проверки TTS (Whisper + check_voice.py)
- **«Pusty taras.»** [ˈpustɨ ˈtaras]: пауза после точки ≤ 0,35 с, без подъёма интонации «заголовком».
- **«Gołe płyty»** [ˈɡɔwɛ ˈpwɨtɨ]: ł = [w] дважды, не [l].
- **«skrawka»** [ˈskrafka]: «w» перед «k» оглушается в [f]. **«cienia»** [ˈt͡ɕɛɲa], 2 слога. Не должно стать «cenia»/«ciemna».
- **«z drewna»** [zˈdrɛvna]. Whisper может склеить в «zdrewna» — омограф, не ошибка.
- **«w każdym rogu»** [f ˈkaʐdɨm ˈrɔɡu]: «w» оглушается. **«spina je»** [ˈspina jɛ]. Слитное «spinaje» в транскрипте — омограф.
- **«Trojak trzy de»** [ˈtrɔjak tʂɨ dɛ], ударение TRO-jak. Не «three-di», не «trzy-di». В транскрипте сверять с «trzy de» / «3D».
- **«W cieniu krokwi»** [f ˈt͡ɕɛɲu ˈkrɔkfi]: кластер «kfi», уверенность ≥ 0,8. Не «krokwie» (мн. ч. им. п.) — нужен род. п. «krokwi».
- **«aż chce się»** [aʂ xt͡sɛ ɕɛ]: «aż» не проглотить (Whisper может дать «a chce się»; если «aż» реально не слышно — другой seed). **«posiedzieć»** [pɔˈɕɛd͡ʑɛt͡ɕ], ударение -SIE-, спокойное понижение на финале, не вопрос.

## 3. Субтитры (≤ 2 строки × ≤ 32 знака, Manrope 44 px)

Совпадают с голосом дословно: склейка карточек равна тексту голоса, проверено Python. Однобуквенные слова («i», «a», «w») стоят только в начале или внутри строки, не в конце. В субтитрах «Trojak 3D», не «trzy de».

| карточка | блок | Строка 1 | Строка 2 | ≈ время, с |
|---|---|---|---|---|
| 1 | v1 | Pusty taras. (12) | — | 0,35–1,3 |
| 2 | v1 | Gołe płyty (10) | i ani skrawka cienia. (21) | 1,3–3,8 (снять до конца шторки, 4,3) |
| 3 | v2 | Słupy i belki z drewna, (23) | — | 5,0–6,5 |
| 4 | v2 | a w każdym rogu spina je (24) | czarny Trojak 3D. (17) | 6,5–9,6 |
| 5 | v2 | W cieniu krokwi (15) | aż chce się posiedzieć. (23) | 9,6–12,3 (уйти до 13,7, логотип 14,0) |

- Карточка 4 «…czarny Trojak 3D.» должна быть на экране, когда Trojak C1 крупно в кадре. Субтитры внизу (y ≈ 1360), Trojak в верхней половине, перекрытия быть не должно — проверить на превью.
- Карточка 2 во время шторки: перо шторки вертикальное и проходит сквозь субтитр. Если текст «режется» визуально, субтитр остаётся поверх (он вне сцены) — так и должно быть. Проверить, что контраст держится на обеих половинах (светлые плиты «до» и тень «после»).
- Карточка 1 короткая (≈ 1 с на 2 слова) — читается.

## 4. Чем отличается от предыдущих постов
- **Первая строка IG** «Na tych płytach w południe nikt by nie usiadł.» — разговорное наблюдение в условном наклонении, на начало «Na tych…» нет ни одного поста серии (Zanim, Niskie zimowe słońce, Ta pergola, Zaczynamy, Stół już nakryty, Gdyby, Z bliska, Gdzie tu). Не дублирует голос («Pusty taras»): пост говорит о том же другими словами. «Nikt by nie usiadł» — правда о кадре «до» (людей нет нигде в ролике) и готовит пуант голоса «aż chce się posiedzieć».
- **Вопросы — новые, про собственную террасу зрителя и солнце:** IG «A u was na tarasie da się w południe wysiedzieć?», FB «Macie przy domu taras, na którym latem nikt nie siada?». Не повторяют темы серии: мебель (0008), время дня (0008), гравий/трава (0016), место перголы (0006), зима (0002), какой łącznik виден (0013), сталь+дерево и крупные планы (0018), кто дольше сидит за столом и лампочки/свечи (0010), вопросы к продавцу (0001). Формулировка «jak jest u was» (0010) не используется.
- **Хэштеги:** новые #tarasprzydomu, #pergolanatarasie, #cieńnatarasie. Нет #taras, #drewno, #ogród, #asmr, #animacja3d, #timelapse, #kolacjawogrodzie, #ogródwieczorem. Наборы FB/YT («#pergola #tarasprzydomu #RIVON») и TikTok («#pergola #pergolanatarasie #RIVON») не совпадают ни с одним набором серии.
- **Заголовок YT** «Pusty taras przy domu, a potem drewniana pergola» (48 знаков) не повторяет схемы «– animacja 3D / – timelapse 3D» (0016/0006), «– narożnik pergoli zimą» (0002), «Pergola na…» (0010).
- **Три способа покупки** звучат в серии впервые: IG, FB, TikTok, YT. Везде одна формулировка, близкая к утверждённой: «same łączniki, łączniki z naszym drewnem albo całość z montażem». Слово «trzy» не используется (запрет на числа; к тому же «Trzy sposoby…» — название слота 11).
- Названия изделий не склоняются: «łącznik Trojak 3D», «w łącznikach Stopa», «łączniki Mocowanie belek 2». Склоняется слово «łącznik».

## 5. Пакет поста (post.md)

````markdown
# RVN-0004 — Pusty taras, a potem pergola

Projects · 1080×1920 · 30 fps · 16,0 s · Głos: AI (syntetyczny, VoxCPM2)

Перед публикацией (для владельца): на каждой площадке включить метку ИИ-контента — в ролике синтетический голос (Instagram/Facebook — «Метка ИИ» / AI info, YouTube — раскрытие изменённого или синтетического контента, TikTok — «Контент, созданный ИИ»). Ролик — 3D-визуализация: это не реализация клиента и не съёмка реальной террасы; фоновый звук добавлен при монтаже. Автоматически не публикуем — публикует владелец.

## Instagram (Reels)
```
Na tych płytach w południe nikt by nie usiadł.

Ten sam taras przy domu i to samo ujęcie, tylko w połowie ruchu kamery pojawia się drewniana pergola. Pod krokwiami stół z krzesłami, w donicach zieleń, a na płytach cień w paski.

Na szczycie każdego słupa belki schodzą się w łączniku Trojak 3D. Krokwie wchodzą w łączniki Mocowanie belek 2 po wewnętrznej stronie belek, a słupy stoją w łącznikach Stopa.

Możesz zamówić same łączniki, łączniki z naszym drewnem albo całość z montażem.

Film to wizualizacja 3D. Głos: AI.

A u was na tarasie da się w południe wysiedzieć?

#pergola #tarasprzydomu #pergolanatarasie #cieńnatarasie #RIVON
```

## Facebook (Reels)
```
Najpierw goły taras z płyt w pełnym słońcu, potem to samo ujęcie z drewnianą pergolą: stół z krzesłami, zieleń w donicach i cień w paski od krokwi. W narożnikach łączniki Trojak 3D, u dołu słupów łączniki Stopa.

Możesz zamówić same łączniki, łączniki z naszym drewnem albo całość z montażem.
Film to wizualizacja 3D. Głos: AI.

Macie przy domu taras, na którym latem nikt nie siada?

#pergola #tarasprzydomu #RIVON
```

## TikTok
```
Pusty taras, a potem pergola – w tym samym ujęciu. W narożnikach łączniki Trojak 3D, pod krokwiami cień w paski. Same łączniki, łączniki z naszym drewnem albo całość z montażem. Film to wizualizacja 3D. Głos: AI. #pergola #pergolanatarasie #RIVON
```

## YouTube Shorts
Tytuł:
```
Pusty taras przy domu, a potem drewniana pergola
```
Opis:
```
Taras z płyt przed domem, w pełnym słońcu, bez mebli i bez cienia. W połowie ruchu kamery obraz przechodzi w ten sam taras z drewnianą pergolą: pod krokwiami stół z krzesłami, w donicach zieleń, a na płytach i na stole cień w paski. Kamera podlatuje do narożnika, gdzie na słupie belki schodzą się w łączniku Trojak 3D, i odjeżdża na szeroki plan całego tarasu.

Krokwie wchodzą w łączniki Mocowanie belek 2, słupy stoją w łącznikach Stopa. Stal ocynkowana ogniowo, malowana proszkowo na czarno.
Możesz zamówić same łączniki, łączniki z naszym drewnem albo całość z montażem.
Film to wizualizacja 3D. Głos: AI.
RIVON – łączniki konstrukcyjne do drewna.

#pergola #tarasprzydomu #RIVON
```

Okładka: cover.jpg — szeroki plan tarasu z pergolą i cieniem w paski tuż przed logo (≈ kadr 380–415) albo narożnik z łącznikiem Trojak 3D (≈ kadr 230–280); bez napisu lub z tytułem „Pusty taras, a potem pergola” (numer kadru wybiera montaż).
````

Длины (Python `len`, с переводами строк): IG 635 с хэштегами / 570 без; FB 415 / 383; TikTok 246 / 213; YT title 48; YT opis 684 / 652. Цифр вне «Trojak 3D», «Mocowanie belek 2» и «wizualizacja 3D» нет (проверено regex). Всё в пределах лимитов площадок (IG/FB 2200, TikTok 2200/4000, YT title 100, opis 5000) и в диапазоне серии.

### Заметки к тексту
- **«Na tych płytach w południe nikt by nie usiadł»** — «w południe» — время суток сцены (script: «полуденное солнце»), не срок и не число. Условное наклонение = оценка, а не история реальных хозяев.
- **«w połowie ruchu kamery pojawia się drewniana pergola»** — честно описывает шторку до/после как монтажный приём. Не «po roku», не «po weekendzie»: никаких сроков (PLAN_XMAS «Нельзя»: сроки монтажа).
- **«Na szczycie każdego słupa belki schodzą się w łączniku Trojak 3D»** — функция Trojak (столб + верхние балки, CLAUDE.md «В Trojak две верхние балки заполняют верх гнезда»), без слова «dwie» (запрет на числа). Перефразирует голос, а не повторяет его.
- **«Krokwie wchodzą w łączniki Mocowanie belek 2 po wewnętrznej stronie belek»** — CLAUDE.md «Правила монтажа»; в кадре B (script: «krokwie na Mocowanie belek 2 на внутренней грани»). Цифра «2» — часть названия изделия, как в RVN-0010.
- **«Możesz zamówić same łączniki, łączniki z naszym drewnem albo całość z montażem.»** — утверждённые три способа (PLAN_XMAS «Можно», CLAUDE.md «Факты 15.12»). «Nasze drewno» = дерево RIVON. Порода, пропитка, сроки и цены не названы. Impregnacja zanurzeniowa разрешена, но в ролике не показана — не берём. Повтор «łączniki, łączniki» оставлен намеренно: это перечень вариантов, и он однозначен.
- **«stół z krzesłami»** вместо «stół dla czterech osób»: ни одной цифры о мебели. Мебель, доницы, зелень — реквизит сцены, не RIVON. Посуда и графин не упоминаются (их может не быть в кадре).
- **Без «przymocowana do domu / przy ścianie»:** пергола отдельно стоящая, к фасаду ничего не крепится (script, риск 3). «Przy domu / przed domem» — только расположение. Без слов о крыше: только krokwie, кровли нет.
- **«Stal ocynkowana ogniowo…»** — только в YT opis (дословно). В голосе нет, в IG/FB/TikTok тоже нет, чтобы тексты не совпадали с RVN-0010.
- **«tło dźwiękowe…»** — только в русской заметке для владельца. Голос помечен «Głos: AI».
- Тире «–» (en dash, как во всей серии), кавычки в описании обложки польские „…”. Орфография проверена вычиткой и поиском слов без диакритики: płytach, południe, usiadł, ujęcie, połowie, pojawia się, krzesłami, zieleń, cień, łączniku, łącznikach, wewnętrznej, całość, montażem, Głos, wysiedzieć, goły, słońcu, dołu, słupów, cieńnatarasie.

## 6. Самопроверка фактов

| # | Утверждение | Где | Вердикт | Источник |
|---|---|---|---|---|
| 1 | Названия «Trojak 3D», «Stopa», «Mocowanie belek 2» (не склоняются) | голос 3 (Trojak), все тексты | OK | PLAN_XMAS «Можно»; SCRIPT_APPROVED «Факты» |
| 2 | Trojak 3D в каждом углу, соединяет słupy и belki | голос 3, IG, FB, TikTok, YT | OK | script.md «Факты» (layout.json TROJAK_C1…C4); CLAUDE.md «Правила монтажа» |
| 3 | Słupy, belki, krokwie деревянные | голос 3, все тексты | OK | script.md «Факты» (layout.json POST_*, BEAM_*, RAFTER_*); PLAN_XMAS «балки — дерево» |
| 4 | Krokwie входят в Mocowanie belek 2 с внутренней стороны балок | IG, YT | OK | CLAUDE.md «Правила монтажа»; script.md кадр B |
| 5 | Słupy стоят в łącznikach Stopa | IG, FB, YT | OK — проверить, что Stopa видна в кадре (§7, риск 3) | idea.md п. 2; SCRIPT_APPROVED «в кадре Stopa» |
| 6 | Три способа покупки: same łączniki / łączniki z naszym drewnem / całość z montażem | IG, FB, TikTok, YT (не в голосе) | OK | PLAN_XMAS «Можно»; CLAUDE.md «Факты 15.12» |
| 7 | «Stal ocynkowana ogniowo, malowana proszkowo na czarno.» | YT (дословно) | OK | PLAN_XMAS «Можно»; CLAUDE.md «Факты 15.12» |
| 8 | «Film to wizualizacja 3D.» | все тексты | OK (обязательно) | CLAUDE.md «Нельзя» (CGI не выдавать за съёмку/проект клиента); SCRIPT_APPROVED |
| 9 | «Głos: AI.» + метка AI на площадках | все тексты, заметка для владельца | OK (обязательно) | rivon_voice.json `labeling`; SCRIPT_APPROVED |
| 10 | «Pusty taras», «Gołe płyty i ani skrawka cienia», «nikt by nie usiadł», «W cieniu krokwi aż chce się posiedzieć», «cień w paski» | голос 1–4; IG, FB, TikTok, YT | OK — образ сцены, не утверждение о продукте и не история клиента. «Ani skrawka cienia» сверить с рендером X04B (§7, риск 1) | script.md «Одна мысль», «Таблица по времени», риск 2 |
| 11 | Окружение: дом за террасой, płyty, stół z krzesłami, donice z zielenią, ход камеры (шторка → подлёт к Trojak → выезд) | IG, FB, YT | OK — окружение и камера по script.md, не RIVON (сверить с рендером) | script.md «Таблица по времени» A–C |
| 12 | «RIVON – łączniki konstrukcyjne do drewna.» | YT | OK | CLAUDE.md «Что мы делаем» |
| 13 | Цифры: число мест (4), «trzy sposoby», «dwie belki», размеры перголы, стола, террасы | — | NOT USED | Задание редактору; PLAN_XMAS «Нельзя». Цифры в текстах только в названиях изделий («Trojak 3D», «Mocowanie belek 2») и в обязательном «wizualizacja 3D» |
| 14 | Нагрузки, пролёты, сроки, цены, гарантии, сертификаты, «bez pozwoleń», «szybko / łatwo / samemu», «chroni przed słońcem» как свойство продукта | — | NOT ALLOWED / NOT USED | PLAN_XMAS «Нельзя»; CLAUDE.md «Нельзя» |
| 15 | Порода дерева (słupy, belki, krokwie, мебель) | — | NOT USED | PLAN_XMAS «Нельзя» |
| 16 | «nasz klient», «realizacja», «metamorfoza u…», «u nas», привязка ко времени («po roku», «w weekend») | — | NOT USED | CLAUDE.md «Нельзя»; script.md «Факты» |
| 17 | Крыша, Mocowanie dach, крепление к дому, impregnacja | — | NOT USED (в ролике не показаны / запрещены) | PLAN_XMAS; script.md риск 3 |

### Строки для таблицы sources (studio.db)

| url (repo-path) | fact |
|---|---|
| studio/AUTOMATION/PLAN_XMAS.md | Можно публично: названия Trojak 3D, Stopa, Mocowanie belek 2; три способа покупки (same łączniki / łączniki + nasze drewno / całość z montażem); «stal ocynkowana ogniowo, malowana proszkowo na czarno»; балки — дерево. Нельзя: размеры/цифры RIVON, нагрузки, сроки, цены, гарантии, сертификаты, «bez pozwoleń», порода дерева |
| studio/CLAUDE.md | Trojak: верхние балки в гнезде; Mocowanie belek 2 на внутренней грани балки, krokiew вставляется в него; три способа продажи (15.12.2026); CGI не выдавать за реальный проект клиента («wizualizacja») |
| studio/IN_PRODUCTION/RVN-0004/script.md | Trojak 3D на углах (layout.json TROJAK_C1…C4); słupy, belki, krokwie деревянные; «до» — пустая терраса без тени, «после» — полосатая тень от krokwi; пергола отдельно стоящая; людей нет |
| studio/AUDIO_LIBRARY/voice/rivon_voice.json | Синтетический голос VoxCPM2: помечать как AI-аудио на TikTok и Meta |

## 7. Риски для записи, монтажа и QA
1. **«Ani skrawka cienia» и рендер X04B.** Если в кадре «до» на плитах лежит заметная тень (от дома, карниза, изгороди), фраза неправдива. Тогда v1 = **«Pusty taras. Gołe płyty i pełne słońce.»** (13 слогов), субтитр 2: «Gołe płyty» / «i pełne słońce.» (15). Кольцо с v2 ослабнет, но v2 менять не нужно: «W cieniu krokwi…» остаётся верным. В посте тогда заменить «bez mebli i bez cienia» (YT) на «bez mebli» и «goły taras z płyt w pełnym słońcu» (FB) оставить.
2. **Длина блоков.** v1 > 3,4 с → резерв из §2 («Płyty i ani skrawka cienia»); v2 > 7,5 с → убрать «czarny». Субтитры правятся вместе с голосом, тексты поста — нет.
3. **Stopa и Mocowanie belek 2 в кадре.** Если на 1080×1920 Stopa у основания столбов не видна ни в одном кадре (общий план C с газоном внизу), удалить «a słupy stoją w łącznikach Stopa» (IG), «u dołu słupów łączniki Stopa» (FB) и «słupy stoją w łącznikach Stopa» (YT). Если пластины Mocowanie belek 2 не читаются в кадре B, удалить предложение о krokwiach в IG и YT.
4. **Окружение в постах** взято из script.md: «stół z krzesłami», «donice z zielenią», «cień w paski na płytach i na stole». После рендера сверить. Чего нет в кадре — удалить (обычно одно слово или фраза).
5. **Шторка и субтитр 2.** Карточка 2 перекрывает начало шторки. Проверить на превью 540×960, что субтитр читается на обеих половинах кадра и снят не позже 4,3 с.
6. **Фон звука.** Если в финальном миксе нет фона двора, убрать из русской заметки для владельца «фоновый звук добавлен при монтаже».
7. **Комментарии.** На вопросы о цене, сроках, размерах, породе дерева, фундаментах под Stopa, креплении к дому и о том, «чей это дом», отвечает владелец. Готовый ответ «это wizualizacja 3D, nie realizacja klienta» можно давать сразу.
