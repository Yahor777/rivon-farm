# RVN-0013 — польская редактура (Polish Editor, 22.12.2026)

Источники: `script.md` v1, `AUTOMATION/PLAN_XMAS.md` («Только подтверждённые факты»), `READY/RVN-0001/post.md` (формат), `BRAND/brand_standard.md`, правило владельца о Mocowanie belek 2 (CLAUDE.md). Других фактов не добавлено.

## 1. Текст на экране (финал)

| # | Время (по script v1) | Строка на экране | Почему так |
|---|---|---|---|
| 1 | 0,0–2,3 с | **Gdzie tu są łączniki?** | Оставлен черновик: 4 слова, вопрос читается за долю секунды, «tu» указывает на перголу в кадре; порядок слов естественный разговорный («Gdzie są tu łączniki?» тоже верно, но не лучше). |
| 2a | 2,3–5,3 с | **Stopa** | Название изделия точно как в списке. |
| 2b | | Podstawa słupa | Верно по-плотницки (słup = столб), 2 слова, только место установки, без утверждений о функции (не «słup nie dotyka ziemi» — это общий факт RVN-0007, нужен источник). |
| 3a | 5,3–8,7 с | **Trojak 3D** | Название точно; **без ó** (не «Trójak»), не путать с Trójnik 2D. |
| 3b | | Słup i dwie belki w narożniku | Вместо «narożnik: słup i dwie belki»: без двоеточия-телеграммы, обычная фраза, 5 слов; соответствует факту «угол: столб + две верхние балки». |
| 4a | 8,7–12,2 с | **Mocowanie belek 2** | Название точно; «belek» со строчной. |
| 4b | | Krokiew do belki, od wewnątrz | Вместо «krokiew przy belce» («рядом с балкой» — неточно): krokiew = стропило, крепится к belka, пластина на внутренней грани. НЕ «wewnątrz belki» (= внутри тела балки, неверно). 5 слов. |
| 5 | с 13,0 с | **Stopa**<br>**Trojak 3D**<br>**Mocowanie belek 2** | Три строки столбиком, а не «Stopa · Trojak 3D · Mocowanie belek 2» в одну строку: 37 знаков не помещаются в безопасную ширину 860 px даже кеглем 52 px. Порядок = порядок появления в ролике. |
| 6 | с 14,8 с (опц.) | Łączniki konstrukcyjne do drewna | Дескриптор под логотипом (brand_standard §6), 30 px Mute. Перед логотипом убрать строку 5 (один текстовый элемент в кадре). |

Регистр: все строки — sentence case (подписи 2b/3b/4b тоже с заглавной; если шаблон меток §5 задуман строчными, менять все три одинаково).
Диакритика для проверки в рендере (Manrope latin-ext): **ł ą** в «łączniki», **ł** в «słupa/Słup», **ą** в «wewnątrz». В «Trojak» буквы ó нет.

## 2. Пакет поста (post.md)

````markdown
# RVN-0013 — Gdzie tu są łączniki?

Detail · 1080×1920 · 30 fps · ≈16,5 s (wg scenariusza v1) · bez głosu (dźwięki ogrodu, sygnatura S1)

Przed publikacją: w filmie nie ma głosu, więc dopisku „Głos: AI” nie dajemy. Film to wizualizacja 3D — ten dopisek jest w każdym opisie. Nie publikujemy automatycznie — publikuje właściciel.

## Instagram (Reels)
```
Gdzie tu są łączniki? W tej pergoli widać trzy rodzaje łączników RIVON. Kamera pokazuje je po kolei:

Stopa – u podstawy drewnianego słupa.
Trojak 3D – w narożniku, łączy słup z dwiema belkami.
Mocowanie belek 2 – na wewnętrznej stronie belki, krokiew wchodzi w nie.

Stal ocynkowana ogniowo, malowana proszkowo na czarno.

Film to wizualizacja 3D.

Który z nich zauważasz od razu, a którego trzeba poszukać?

#pergola #drewno #ogród #łącznikidodrewna #RIVON
```

## Facebook (Reels)
```
Gdzie tu są łączniki? W tej pergoli widać trzy rodzaje:

– Stopa: u podstawy słupa,
– Trojak 3D: w narożniku, łączy słup z dwiema belkami,
– Mocowanie belek 2: na wewnętrznej stronie belki, z osadzoną krokwią.

Stal ocynkowana ogniowo, malowana proszkowo na czarno.
Film to wizualizacja 3D.

Który z nich wypatrzysz pierwszy?

#pergola #drewno #ogród
```

## TikTok
```
Gdzie tu są łączniki? Stopa, Trojak 3D i Mocowanie belek 2 w tej pergoli. Film to wizualizacja 3D. #pergola #drewno #ogród
```

## YouTube Shorts
Tytuł:
```
Gdzie są łączniki w gotowej pergoli?
```
Opis:
```
Jedno ujęcie wokół gotowej pergoli i trzy rodzaje łączników RIVON, które w niej widać: Stopa u podstawy słupa, Trojak 3D w narożniku, gdzie słup łączy się z dwiema belkami, i Mocowanie belek 2 na wewnętrznej stronie belki, w które wchodzi krokiew.

Stal ocynkowana ogniowo, malowana proszkowo na czarno.
Film to wizualizacja 3D.
RIVON – łączniki konstrukcyjne do drewna.

#pergola #drewno #ogród
```

Okładka: cover.jpg — kadr z pierwszych 2 s z tytułem „Gdzie tu są łączniki?” (numer kadru wybiera montaż).
````

Проверено по тексту пакета: нет цен, размеров, нагрузок, гарантий, сертификатов, сроков монтажа, «bez pozwoleń», нет «Głos: AI», нет восклицательных знаков и клише («Odkryj…», «W dzisiejszym filmie…», «Gotowy na…?»). Вопросы к аудитории гендерно-нейтральные («zauważasz», «wypatrzysz» — без «wypatrzyłeś/aś»). Нигде не сказано, что перголы вообще делаются только на этих трёх коннекторах — только «w tej pergoli widać».
Метки платформ о контенте AI: голоса AI нет; нужно ли отдельно помечать 3D-рендер — решение владельца (в тексте уже есть «Film to wizualizacja 3D.»).

## 3. Что неверно или рискованно в script.md

1. **Строка 4, «одна мысль»: «вся работа держится на трёх типах стальных узлов RIVON»** — утверждение о несущей работе и исключительности (а ещё есть шурупы и сама древесина). В польские тексты не переносить; формулировка поста — «w tej pergoli widać trzy rodzaje łączników».
2. **Проверить сцену X13 до QA:** если у перголы есть промежуточные столбы или T-узлы, там должен стоять Trójnik 2D — тогда «trzy rodzaje» неверно и метки/пост надо менять. Также в кадре не должно быть Mocowanie dach и узлов конька (запрещены в PLAN_XMAS); если есть кровля — только односкатная, в тексте её не упоминаем.
3. **«krokiew przy belce»** (строка 14) — по-польски «у балки, рядом», не передаёт главное правило (пластина на внутренней грани, стропило входит в неё). Исправлено → «Krokiew do belki, od wewnątrz».
4. **«narożnik: słup i dwie belki»** (строка 13) — грамматически допустимо, но телеграфный стиль с двоеточием. Исправлено → «Słup i dwie belki w narożniku».
5. **Финальная строка «Stopa · Trojak 3D · Mocowanie belek 2»** (строка 15) — 6 слов / 37 знаков в одну строку не влезет в безопасную зону; разбить на 3 строки. Логотип с 14,8 с: строку с названиями убрать до него (brand_standard §3: один текстовый элемент в кадре).
6. **Написание названий:** «Trojak 3D» без ó (в отличие от «Trójnik 2D»); «Mocowanie belek 2» — «belek» строчными. Не давать автозамене исправить.
7. Рабочее название «Gdzie są łączniki w gotowej pergoli?» — по-польски верно (w pergoli, местный падеж), использовано как заголовок YouTube.
8. Факты строк 24–27 в пределах разрешённого списка; в посте материал пишется с заглавной: «Stal ocynkowana ogniowo, malowana proszkowo na czarno.»
