# RVN-0010 «Pergola na rodzinne kolacje» — польская редактура, голос и пакет поста (Polish Editor, 24.12.2026)

Источники: `script.md` v1 (24.12.2026), `idea.md`, `voice_jobs_draft.json` (v1-черновик), `SCRIPT_APPROVED.md`; `AUTOMATION/PLAN_XMAS.md` (высший приоритет: «Только подтверждённые факты», «Можно / Нельзя»), `CLAUDE.md`; `AUDIO_LIBRARY/voice/rivon_voice.json` (метод v3: blocks, style.emphasis, known_issues). Формат и сверка повторов: `READY/RVN-0001/post.md`, `IN_PRODUCTION/RVN-0001/polish_edit.md`, `READY/RVN-0016/post.md`, `READY/RVN-0008/post.md`, `READY/RVN-0018/post.md`, `IN_PRODUCTION/RVN-0006/polish_edit.md`, `IN_PRODUCTION/RVN-0002/polish_edit.md`, итоговые голоса `RVN-0005/0009/0019/polish_edit.md`. Новых фактов не добавлено.

## 0. Вердикт

**Нужны две обязательные правки голоса (фразы 1 и 4) и одна желательная (фраза 2).** Фраза 3 — дословный разрешённый факт, без изменений. `voice_jobs_draft.json` перезаписан (формат и метод v3 сохранены: 2 блока по 2 предложения, «trzy de» вместо «3D», без стилевых префиксов). Голос ещё не записан, поэтому правки ничего не стоят.

Прежний черновик (для истории):
```
v1: Tu wieczorem siada cała rodzina. Nad stołem drewniane krokwie, a w narożnikach łączniki Trojak trzy de.
v2: Stal ocynkowana ogniowo, malowana proszkowo na czarno. A kolacja, jak zwykle, przeciąga się do późna.
```

## 1. Разбор по фразам

### Ф. 1. «Tu wieczorem siada cała rodzina.» → **«Wieczór, długi stół i miejsce dla całej rodziny.»** (обязательно)
- **Противоречит кадру.** В сцене людей нет (script «Люди: нет», стол «накрыт и ждёт»). «Siada cała rodzina» — действие, которого зритель не видит: голос описывает одно, картинка показывает другое.
- **Звучит как история реальной семьи.** «Tu» указывает на конкретное место («вот здесь, у нас»), а вместе с «jak zwykle» в ф. 4 получается рассказ о привычках конкретных хозяев, то есть квази-отзыв о «realizacji». Новая фраза описывает картину (вечер, стол, место), а не людей. Фраза, с которой ролик начинается, теперь не может прозвучать как «nasz klient».
- **Неполнота.** «Siadać» без «do stołu / przy stole» на слух обрывается: «садится… куда?». Носитель сказал бы «siada do stołu» или «zbiera się».
- Новая фраза — запасной вариант рецензента из script.md (риск 1). Ударное слово «rodziny» в конце (style.emphasis). «Wieczór» сразу совпадает с моментом, когда загораются гирлянды (f4–12).
- Первое слово «Wieczór» не встречается в начале ни одного голоса серии (Zanim — 0001, Tego — 0005, Jedno — 0009, Odsuwasz — 0019) и ни одной первой строки поста (Zanim, Zaczynamy, Gdyby, Z bliska, Ta pergola, Niskie zimowe słońce, Gdzie tu, Po montażu, Impregnat). Проверено grep по `IN_PRODUCTION` и `READY`.
- «Miejsce dla całej rodziny» — образ, без числа мест. Относится к столу из сцены (реквизит, не RIVON) и не обещает размер перголы: «8» нигде не звучит.
- Длина: 8 слов, ≈ 14 слогов, ≈ 2,9–3,1 с. Это на ≈ 0,7 с длиннее старой фразы (11 слогов), но см. расчёт времени в §2. Резерв, если блок v1 выйдет длиннее 7,6 с: **«Długi stół i miejsce dla całej rodziny.»** (7 слов, 12 слогов).

### Ф. 2. «Nad stołem drewniane krokwie, a w narożnikach łączniki Trojak 3D.» → **«Nad nim drewniane krokwie, a w narożnikach łączniki Trojak 3D.»** (желательно)
- Теперь «stół» звучит в ф. 1, и «Nad stołem» сразу после него — повтор, который носитель на слух замечает. «Nad nim» снимает повтор: ближайшее подходящее существительное м. р. — «stół» («над вечером» быть нельзя), поэтому слушатель не запутается. Ритм тот же, на один слог короче.
- Остальное верно: «krokwie» — правильный термин (стропила перголы), «w narożnikach» — Trojak 3D действительно на всех четырёх вершинах столбов (layout.json TROJAK_C1…C4). Название изделия не склоняется, Trojak без ó. Ударное «Trojak 3D» в конце фразы совпадает с кадром f150–260.
- Если по какой-то причине ф. 1 оставят старой, вернуть «Nad stołem».

### Ф. 3. «Stal ocynkowana ogniowo, malowana proszkowo na czarno.» — **без изменений**
- Дословная формулировка из PLAN_XMAS «Можно». Не перефразируется. 7 слов (в script.md ошибочно указано 6).
- Безглагольная фраза после Trojak 3D естественна: «stal» однозначно относится к только что названным łącznikom.

### Ф. 4. «A kolacja, jak zwykle, przeciąga się do późna.» → **«A kolacja przeciąga się do późna.»** (обязательно)
- «Jak zwykle» — главный маркер «истории реального клиента» («у нас как всегда…»). Без него остаётся общее настоящее время, которое описывает картину, а не чью-то жизнь.
- Две запятые вокруг вставки в VoxCPM2 дают две паузы подряд в короткой фразе. Это риск `odd_pauses` и рваного финала. Без вставки фраза идёт одной дугой к ударному «późna».
- «A» после технической фразы о стали даёт мягкий поворот от конструкции к жизни: «сталь такая-то, а ужин всё равно затягивается». Это пуант ролика, он не рекламный и без призыва. «Przeciągać się do późna» — естественная идиома.
- Запасной вариант рецензента «A kolacja może trwać do późna» отклонён: «może trwać» звучит как разрешение («можно сидеть допоздна»), а не как образ.

### Ритм и регистр
- Четыре коротких предложения ≤ 10 слов, ни одного обращения к зрителю, ни одного штампа («Wyobraź sobie», «Idealne miejsce», «Odkryj» и т. п.), без восклицаний.
- Ход фраз совпадает с камерой: стол (A) → вверх к krokwiom и углу (B) → вниз по столбу, сталь (C) → общий план, пуант (D).

## 2. Голос — финальный текст

| # | PL (голос = субтитры) | слов | ≈ слогов | RU |
|---|---|---|---|---|
| 1 | Wieczór, długi stół i miejsce dla całej rodziny. | 8 | 14 | Вечер, длинный стол и место для всей семьи. |
| 2 | Nad nim drewniane krokwie, a w narożnikach łączniki Trojak 3D. | 10 | 19 | Над ним деревянные стропила, а в углах — соединители Trojak 3D. |
| 3 | Stal ocynkowana ogniowo, malowana proszkowo na czarno. | 7 | 19 | Сталь горячеоцинкованная, окрашена порошковой краской в чёрный цвет. |
| 4 | A kolacja przeciąga się do późna. | 6 | 11 | А ужин затягивается допоздна. |

Всего 31 слово (было 33), ≈ 63 слога (было ≈ 64).

### Задания синтеза (`voice_jobs_draft.json`, перезаписан)
```json
[
  {"id": "v1", "text": "Wieczór, długi stół i miejsce dla całej rodziny. Nad nim drewniane krokwie, a w narożnikach łączniki Trojak trzy de."},
  {"id": "v2", "text": "Stal ocynkowana ogniowo, malowana proszkowo na czarno. A kolacja przeciąga się do późna."}
]
```
- Метод v3 (`rivon_voice.json`): continuation-клонирование, prompt_wav = live-клип, reference_wav = опора тембра, **без стилевых префиксов в тексте**, cfg 2.0, 10 шагов, 3 seed на блок. Поле `params.one_sentence_per_call: true` в json устарело: действует правило `blocks` (2–3 предложения на вызов, без одиночных фраз), как в RVN-0005/0009/0019.
- Блоки: v1 ≈ 33 слога → 6,9–7,3 с; v2 ≈ 30 слогов → 6,3–6,7 с (калибровка 4,5–4,8 слога/с из RVN-0019). Оба меньше ≈ 8 с (RAM).
- Время (оценка до записи): старт 0,40 → v1 до ≈ 7,3–7,7 → пауза 0,30–0,38 → v2 до ≈ 14,3–14,8 с. Логотип с f465 = 15,50 с, запас ≥ 0,7 с (правило ≥ 0,3 с выполнено). «łączniki Trojak trzy de» ≈ 6,0–7,6 с, Trojak C1 в кадре f150–260 = 5,0–8,7 с. Синхрон держится. Ф. 4 начинается ≈ 12,0–12,4 с, на выезде D (с 11,73). После записи все тайминги пересчитать по faster-whisper, как требует script.md.

### Произношение и проверки TTS (Whisper + check_voice.py)
- **«Trojak trzy de»**: [ˈtrɔjak tʂɨ dɛ], ударение TRO-jak. Не «three-di», не «trzy-di». В транскрипте сравнивать с «trzy de» / «3D».
- **«Wieczór,»**: ó = [u], не «wieczor» с [ɔ]. После запятой короткая пауза, не провал. Если модель делает из «Wieczór» отдельный «заголовок» с длинной паузой (> 0,35 с), взять другой seed.
- **«Nad nim»**: два носовых [n] подряд, проверить, что «nim» не проглочено (Whisper иногда пишет «nadnim»/«nad nią» — «nadnim» считать омографом, не ошибкой).
- **«krokwie»** [ˈkrɔkfjɛ]: кластер «kfj», проверить уверенность ≥ 0,8.
- **«narożnikach»** [narɔʐˈɲikax], **«łączniki»** [wɔnt͡ʂˈɲiki].
- **«ogniowo»** [ɔˈɡɲɔvɔ], 3 слога. Не должно стать «ogniwo» или «o-gni-o-wo». **«ocynkowana»** — ударение на -WA-.
- **«przeciąga»** [pʂɛˈt͡ɕɔŋɡa]: ą перед g = [ɔŋ], денасализация недопустима. **«późna»** [ˈpuʑna].
- Финальное «późna» под пуант: без подъёма интонации (не вопрос), спокойное завершение.

## 3. Субтитры (≤ 32 знака в строке, ≤ 2 строки)

Совпадают с голосом дословно (склейка блоков = текст голоса, проверено Python). Однобуквенные слова («i», «a», «w», «A») стоят в начале или внутри строки, не в конце. В субтитрах «Trojak 3D», не «trzy de».

| # | Фраза | Строка 1 | Строка 2 |
|---|---|---|---|
| 1 | 1 | Wieczór, długi stół (19) | i miejsce dla całej rodziny. (28) |
| 2 | 2 | Nad nim drewniane krokwie, (26) | — |
| 3 | 2 | a w narożnikach (15) | łączniki Trojak 3D. (19) |
| 4 | 3 | Stal ocynkowana ogniowo, (24) | malowana proszkowo na czarno. (29) |
| 5 | 4 | A kolacja przeciąga się (23) | do późna. (9) |

- Блок 3 «…łączniki Trojak 3D.» должен быть на экране, когда Trojak C1 в центре кадра (≈ f190–213). Субтитры у y ≈ 1360, Trojak в верхней половине, перекрытия нет.
- Блок 5: «do późna.» на отдельной строке — пуант. Субтитр уходит до f465 (логотип).

## 4. Чем отличается от предыдущих постов
- **Первая строка IG** «Stół już nakryty, lampki się palą, brakuje tylko gości.» — три коротких предложения-наблюдения с глаголами и честное «гостей нет» (в кадре нет людей). Не повторяет схему 0002 «Niskie zimowe słońce i jeden narożnik pergoli.» (номинатив + «i»), нет вопроса (0013), «gdyby» (0016), «zanim» (0001), «zaczynamy» (0008), «z bliska» (0018), «ta pergola» (0006). Первая строка не совпадает с первой фразой голоса, поэтому текст поста не дублирует звук.
- **Вопросы к зрителю — новые, про людей и вечер, а не про конструкцию:** IG «Kto u was zostaje przy stole najdłużej?», FB «Lampki nad stołem czy same świece – jak jest u was?». Не повторены: «co ma stać pod twoją pergolą» (канапа или стол) и «o której porze dnia» (0008), «żwir czy trawa / co wolisz» и «który moment lepszy» (0016), «zestawienie / zbliżenia» (0018), «gdzie u ciebie stanęłaby / w głębi czy przy domu» (0006), «jak wygląda twój ogród zimą / zaglądasz zimą» (0002), «który z nich zauważasz» (0013), «o co jeszcze pytasz» (0001). Оба вопроса без рода («u was»), в праздничную неделю естественно зовут рассказать о своей семье.
- **Хэштеги**: новые #kolacjawogrodzie, #ogródwieczorem, #girlandyświetlne. Нет #taras, #drewno, #asmr, #animacja3d, #timelapse, #ogródzimą. Наборы FB/YT («#pergola #kolacjawogrodzie #RIVON») и TikTok («#pergola #ogródwieczorem #RIVON») не совпадают ни с одним набором серии.
- **Заголовок YT** «Pergola na rodzinne kolacje w letni wieczór» (43 знака) не повторяет схему «– animacja 3D / – timelapse 3D» (0016/0006) и «– narożnik pergoli zimą» (0002).
- Названия изделий не склоняются: «łączniki Trojak 3D», «w łącznikach Stopa», «łączniki Mocowanie belek 2»; склоняется слово «łącznik».

## 5. Пакет поста (post.md)

````markdown
# RVN-0010 — Pergola na rodzinne kolacje

Projects · 1080×1920 · 30 fps · 17,5 s · Głos: AI (syntetyczny, VoxCPM2)

Przed publikacją: na każdej platformie włącz oznaczenie treści AI — w filmie jest syntetyczny głos (Meta/YouTube — ujawnienie treści AI, TikTok — etykieta AI). Film to wizualizacja 3D: to nie jest realizacja klienta ani nagranie z prawdziwego ogrodu, a tło dźwiękowe dodano w montażu. Nie publikujemy automatycznie — publikuje właściciel.

## Instagram (Reels)
```
Stół już nakryty, lampki się palą, brakuje tylko gości.

Letni wieczór, niebo powoli ciemnieje. Pod pergolą stoi długi stół z ławkami po obu stronach, a nad nim palą się lampki przewieszone przez drewniane krokwie. Na stole świece w szklanych lampionach, a w głębi ogrodu pali się światło za przeszklonymi drzwiami domu.

W narożnikach pergoli są łączniki Trojak 3D. Krokwie wchodzą w łączniki Mocowanie belek 2 po wewnętrznej stronie belek, a słupy stoją w łącznikach Stopa na betonowych fundamentach.

Stal ocynkowana ogniowo, malowana proszkowo na czarno.

Film to wizualizacja 3D. Głos: AI.

Kto u was zostaje przy stole najdłużej?

#pergola #kolacjawogrodzie #ogródwieczorem #girlandyświetlne #RIVON
```

## Facebook (Reels)
```
Pergola z drewnianymi krokwiami, a pod nią długi stół nakryty do rodzinnej kolacji. Lampki przewieszone przez krokwie już się palą, świece na stole też. W narożnikach łączniki Trojak 3D, u dołu słupów łączniki Stopa.

Stal ocynkowana ogniowo, malowana proszkowo na czarno.
Film to wizualizacja 3D. Głos: AI.

Lampki nad stołem czy same świece – jak jest u was?

#pergola #kolacjawogrodzie #RIVON
```

## TikTok
```
Długi stół pod pergolą, lampki na krokwiach i kolacja, która przeciąga się do późna. W narożnikach łączniki Trojak 3D. Stal ocynkowana ogniowo, malowana proszkowo na czarno. Film to wizualizacja 3D. Głos: AI. #pergola #ogródwieczorem #RIVON
```

## YouTube Shorts
Tytuł:
```
Pergola na rodzinne kolacje w letni wieczór
```
Opis:
```
Letni wieczór, niebo powoli ciemnieje. Pod otwartą pergolą z drewnianymi krokwiami stoi długi stół z ławkami po obu stronach, nakryty do kolacji: talerze, kieliszki, lniany bieżnik i świece w szklanych lampionach. Nad stołem biegną girlandy lampek przewieszone przez krokwie, a w głębi ogrodu pali się światło za przeszklonymi drzwiami domu. Kamera wznosi się do narożnika z łącznikiem Trojak 3D, schodzi wzdłuż słupa do łącznika Stopa na betonowym fundamencie i odjeżdża, aż widać całą pergolę między żywopłotami.

Stal ocynkowana ogniowo, malowana proszkowo na czarno.
Film to wizualizacja 3D. Głos: AI.
RIVON – łączniki konstrukcyjne do drewna.

#pergola #kolacjawogrodzie #RIVON
```

Okładka: cover.jpg — symetryczny kadr wzdłuż stołu tuż przed logo (≈ kadr 440–460) albo narożnik z łącznikiem Trojak 3D w świetle lampek (≈ kadr 190–210); bez napisu lub z tytułem „Pergola na rodzinne kolacje” (numer kadru wybiera montaż).
````

Длины (Python `len`, с переводами строк): IG 704 с хэштегами / 635 без; FB 395 / 360; TikTok 240 / 208; YT title 43; YT opis 682 / 647. Всё в пределах лимитов площадок и в диапазоне серии.

### Заметки к тексту
- **«brakuje tylko gości»** — правда о кадре (людей нет) и одновременно ответ на риск «история реальной семьи»: пост прямо говорит, что за столом никого нет.
- **«Letni wieczór, niebo powoli ciemnieje»** — без «po zachodzie słońca»: в script.md солнце «чуть ниже горизонта (или 1–2° над ним, если Nishita не примет отрицательный угол)», и «после заката» может оказаться неправдой. «Ciemnieje» верно в обоих случаях. «Letni» — зелёные изгороди, летний вечер по idea.md. Сроков («zdążysz na lato», «do wiosny») нет (риск 8 script.md).
- **«lampki przewieszone przez krokwie»** — провод лежит на верхних гранях krokwi и провисает (script «Гирлянды»). Сознательно не пишем, чем и к чему крепить лампки: никакого совета по монтажу, и ни слова о том, что что-то крепится к łącznikom (в сцене не крепится).
- **«Krokwie wchodzą w łączniki Mocowanie belek 2 po wewnętrznej stronie belek»** — CLAUDE.md «Правила монтажа» (пластина на внутренней грани балки, krokiew вставляется в неё); в кадре B f80–150. В голосе это изделие не названо, в посте — только IG.
- **«ławki po obu stronach»** вместо «dwie ławy», **«długi stół»** вместо «stół na 8 osób»: ни одной цифры о мебели и местах (risk 2 script.md). Стол — без породы («dębowy» не пишем, хотя функция называется `oak_table`), krokwie и słupy — просто «drewniane».
- **«otwarta pergola»** (YT) — без кровли, только krokwie (script, риск 13). Про крыши ничего не утверждаем.
- **«tło dźwiękowe dodano w montażu»** — только в «Przed publikacją»: голос уже помечен «Głos: AI», а в RVN-0001 (тоже с голосом) звук отдельно не помечали. Сады и сверчки в фоне не выдаются за запись.
- Тире «–» (en dash, как во всей серии), кавычки в «Przed publikacją» польские „…”. Орфография проверена (вычитка и поиск слов без диакритики): łączniki, łącznikach, się, palą, przewieszone, świece, głębi, światło, przeszklonymi, ławkami, żywopłotami, ogródwieczorem, girlandyświetlne, późna, przeciąga, ocynkowana, wizualizacja, Głos.

## 6. Самопроверка фактов

| # | Утверждение | Где | Вердикт | Источник |
|---|---|---|---|---|
| 1 | Названия «Trojak 3D», «Stopa», «Mocowanie belek 2» (не склоняются) | голос 2 (Trojak), все тексты | OK | PLAN_XMAS «Можно»; SCRIPT_APPROVED «Факты» |
| 2 | Trojak 3D в углах (narożnikach) перголы | голос 2, все тексты | OK | layout.json TROJAK_C1…C4; script «Факты» стр. 71 |
| 3 | Krokwie деревянные, над столом | голос 2, FB, IG, YT | OK | layout.json RAFTER_0…10; PLAN_XMAS «балки — дерево» |
| 4 | Krokwie входят в Mocowanie belek 2 на внутренней стороне балок | IG | OK | CLAUDE.md «Правила монтажа»; script стр. 34, 63 |
| 5 | Słupy в Stopa на бетонных фундаментах | IG, FB, YT | OK — описание кадра, не совет по основанию | script стр. 35, 56 |
| 6 | «Stal ocynkowana ogniowo, malowana proszkowo na czarno.» | голос 3, все тексты | OK (обязательно, дословно) | PLAN_XMAS «Можно»; CLAUDE.md «Факты 15.12» |
| 7 | «Film to wizualizacja 3D.» | все тексты | OK (обязательно) | CLAUDE.md «Нельзя» (CGI не выдавать за съёмку/проект клиента); SCRIPT_APPROVED |
| 8 | «Głos: AI.» + метка AI на платформах | все тексты, «Przed publikacją» | OK (обязательно) | rivon_voice.json `labeling`; SCRIPT_APPROVED |
| 9 | «Wieczór, długi stół i miejsce dla całej rodziny» / «kolacja przeciąga się do późna» / «brakuje tylko gości» | голос 1, 4; IG, TikTok | OK — образ сцены, не утверждение о продукте и не история клиента | script «Факты» стр. 75, риск 1 |
| 10 | Окружение: синий час, лампки на krokwiach, świece w lampionach, ławki, lniany bieżnik, kieliszki, talerze, дом с освещённой стеклянной дверью, żywopłoty | IG, FB, YT | OK — окружение сцены, не RIVON (проверить на рендере, §7) | script «Окружение X10» стр. 54–58 |
| 11 | Ход камеры (вверх к Trojak 3D → вниз к Stopa → выезд на общий план) | YT | OK | script «Таблица по времени» A–D |
| 12 | «RIVON – łączniki konstrukcyjne do drewna.» | YT | OK | CLAUDE.md «Что мы делаем» |
| 13 | Цифры: число мест (8), ламп, ниток гирлянд, скамей; размеры перголы и стола | — | NOT USED | idea «Чего не утверждаем»; script риск 2. Цифры в текстах есть только в названиях изделий («Trojak 3D», «Mocowanie belek 2») и в обязательном «wizualizacja 3D» |
| 14 | Нагрузки, пролёты, сроки, цены, гарантии, сертификаты, «bez pozwoleń», «szybko / łatwo / samemu» | — | NOT ALLOWED | PLAN_XMAS «Нельзя»; CLAUDE.md «Нельзя» |
| 15 | Порода дерева (krokwie, słupy, stół, deski tarasu) | — | NOT USED | PLAN_XMAS «Нельзя» (порода дерева RIVON); для мебели — по аналогии |
| 16 | «nasz klient», «realizacja», «u nas», «jak zwykle» | — | NOT USED | script риск 1; CLAUDE.md |
| 17 | Крепление гирлянд, крыша, Mocowanie dach, способы покупки, «nasze drewno», impregnacja | — | NOT USED (в ролике не показаны) | script риски 4, 13; PLAN_XMAS |

### Строки для таблицы sources (studio.db)

| url (repo-path) | fact |
|---|---|
| studio/AUTOMATION/PLAN_XMAS.md | Можно публично: названия Trojak 3D, Stopa, Mocowanie belek 2; «stal ocynkowana ogniowo, malowana proszkowo na czarno»; балки — дерево. Нельзя: размеры/цифры RIVON, нагрузки, сроки, цены, гарантии, порода дерева |
| studio/CLAUDE.md | Mocowanie belek 2 на внутренней грани балки, krokiew вставляется в него; CGI не выдавать за реальный проект клиента («wizualizacja») |
| studio/IN_PRODUCTION/RVN-0010/script.md | Trojak 3D на вершинах столбов (layout.json TROJAK_C1…C4), krokwie деревянные; людей нет; число мест не называется; пост — «Film to wizualizacja 3D. Głos: AI.» |
| studio/AUDIO_LIBRARY/voice/rivon_voice.json | Синтетический голос VoxCPM2: помечать как AI-аудио на TikTok и Meta |

## 7. Риски для записи, монтажа и QA
1. **Длина блока v1.** Если при записи v1 > 7,6 с или «łączniki Trojak trzy de» уходит позже f260 (Trojak уже вне кадра), заменить ф. 1 на резерв «Długi stół i miejsce dla całej rodziny.», и в субтитрах блок 1: «Długi stół i miejsce» (20) / «dla całej rodziny.» (18). Тексты поста от этого не меняются.
2. **Окружение в постах** берётся из script.md, сцены X10 ещё нет. После рендера сверить: «przeszklone drzwi domu» с освещением, «żywopłoty» на общем плане, «ławki po obu stronach», «lniany bieżnik», «kieliszki», «świece w szklanych lampionach». Чего нет в кадре — удалить из IG/YT (обычно это одна фраза или слово).
3. **Mocowanie belek 2** (только IG): если на 1080×1920 пластины в кадре B не читаются, удалить предложение «Krokwie wchodzą w łączniki Mocowanie belek 2 po wewnętrznej stronie belek» и оставить «W narożnikach pergoli są łączniki Trojak 3D, a słupy stoją w łącznikach Stopa na betonowych fundamentach.»
4. **Светлое небо.** Если солнце останется над горизонтом и небо на финале не тёмно-синее, «niebo powoli ciemnieje» всё равно верно, но «lampki się palą» должно быть видно (гирлянды горят с f12).
5. **Фон звука.** Если в финальном миксе не будет фона сада, убрать из «Przed publikacją» «a tło dźwiękowe dodano w montażu».
6. **Комментарии.** На вопросы о размерах перголы и стола, числе мест, крепеже лампочек, основании под Stopa и породе дерева отвечает владелец.
