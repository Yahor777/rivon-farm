# RVN-0013 «Gdzie są łączniki w gotowej pergoli?» (Detail, без голоса): досье фактчекинга

Дата: 2026-12-22. Роль: Research & Fact Checking. Проверен сценарий `IN_PRODUCTION/RVN-0013/script.md` v1.
Источники: только файлы репозитория. Веб не понадобился: общих фактов, которым нужен внешний источник, в ролике нет.
- `studio/AUTOMATION/PLAN_XMAS.md`: главный источник для серии, список «можно / нельзя», стр. 11–13.
- `studio/CLAUDE.md`: правила и факты владельца.
- `videos/rivon_film/layout.json`: пергола, которая реально рендерится. Сцена X13 строит её через `FL.build_pergola` (`studio/SCENES/akademia_wood/xmas_shots.py`, стр. 4, 58–72).
- `videos/rivon_film/NOTES.md`.

Итог в трёх строках:
1. Все утверждения на экране (три названия, две подписи, финальный список) и обе фразы поста подтверждены источниками. Запрещённых фактов в тексте нет.
2. В рендере ровно **3 типа** деталей RIVON: Stopa ×4, Trojak 3D ×4, Mocowanie belek 2 ×**22** (всего 30). Другая сталь в кадре — только 196 обычных крепёжных элементов светлого цинка. Они не подписаны и не выдаются за RIVON. Кровельных листов и клиньев в X13 нет. В `NOTES.md` записано «Mocowanie belek 2 x18»: запись устарела. Количество деталей в ролике не называем.
3. Нужно исправить три вещи: (а) тезис «вся работа держится на трёх типах узлов» не выносить в пост и на экран; (б) в списке «Не говорим» сценария не хватает пунктов из PLAN_XMAS; (в) **дефект сцены:** плитка террасы на 10 мм выше низа перголы, поэтому опорная пластина Stopa и анкеры утоплены в плитку. Это видно в кадре Stopa, раздел 3.

---

## 1. Утверждения сценария: вердикт и источник

| # | Утверждение (где) | Вердикт | Источник: файл, строка, цитата |
|---|---|---|---|
| 1 | Заголовок **«Gdzie tu są łączniki?»** и название ролика «Gdzie są łączniki w gotowej pergoli?» | OK | Это вопрос, а не утверждение. Тема ролика есть в плане: `PLAN_XMAS.md` стр. 21: «5. RVN-0013 Detail — "Gdzie są łączniki w gotowej pergoli?" — облёт готовой перголы, метки с названиями изделий». |
| 2 | Метка **«Stopa»** | OK | `PLAN_XMAS.md` стр. 12: «Можно: названия изделий (Stopa, Trojak 3D, Trójnik 2D, Mocowanie belek 2, …)»; `CLAUDE.md` стр. 11: «Изделия: Stopa, Trojak 3D, Trójnik 2D, Mocowanie belek 2 (по CAD владельца)». |
| 3 | Подпись *«podstawa słupa»*: Stopa стоит под деревянным столбом | OK | `layout.json` стр. 4 и далее: `STOPA_C1`, `cad: "Stopa"`, `t_mm [-1750, -3000, 2.0]`. Там же `POST_C1` (стр. 786): центр z 1250,75, высота 2497,5, то есть низ столба на z 2,0 мм, ровно на Stopa. `NOTES.md` стр. 2: «Pergola = exact STEP meshes (Stopa x4, …)». `CLAUDE.md` стр. 14 запрещает металлические столбы, столб деревянный (`timber`, `kind: post`). |
| 4 | Метка **«Trojak 3D»** | OK | `PLAN_XMAS.md` стр. 12 (список названий); `CLAUDE.md` стр. 11. |
| 5 | Подпись *«narożnik: słup i dwie belki»* | OK | `CLAUDE.md` стр. 22: «В Trojak две верхние балки заполняют верх гнезда, одна заходит чуть глубже другой». `layout.json` стр. 4027 (`notes`): «Beams in Trojak 3D (owner rule): long beam runs to the corner wall … end beam butts against the long beam's inner face … both fill the upper socket space, one goes deeper than the other.» В `layout.json` `TROJAK_C1` стоит в углу (`t_mm [-1750, -2900, 2500]`) над `POST_C1` (верх столба z 2499,5) и держит `BEAM_LONG_L` и `BEAM_END_A`. |
| 6 | Метка **«Mocowanie belek 2»** | OK | `PLAN_XMAS.md` стр. 12; `CLAUDE.md` стр. 11. |
| 7 | Подпись *«krokiew przy belce»*: деталь на внутренней грани балки, стропило входит в неё | OK | `CLAUDE.md` стр. 21: «Mocowanie belek 2: пластина на ВНУТРЕННЕЙ грани балки, krokiew вставляется в него». `NOTES.md` стр. 3: «base plate screwed flat to the INNER SIDE face of the long beam, rafter 45x95 dropped into its channel (end butted to the plate, top flush with the beam - nothing sticks out above)». `layout.json` стр. 368: `MOCOW_L_3` x −1651 (внутренняя грань `BEAM_LONG_L` на x −1653), рядом `RAFTER_3`. На эту деталь и ставится метка (`xmas_shots.py` стр. 160). |
| 8 | Финал **«Stopa · Trojak 3D · Mocowanie belek 2»**, то есть в перголе три типа узлов | OK | Подсчёт по `layout.json` → `parts` (30 записей): Stopa 4, Trojak 3D 4, Mocowanie belek 2 22. Других значений `cad` нет. `film_lib.py` `build_pergola()` загружает только эти три CAD (`key = {"Stopa", "Trojak 3D", "Mocowanie belek 2"}`). |
| 9 | «Одна мысль» сценария: **«в готовой перголе вся работа держится на трёх типах стальных узлов RIVON»** | NEEDS CHANGE (только для поста и экрана) | Это внутренняя формулировка. На экран и в пост её не выносить. «Держится / вся работа» звучит как утверждение о несущей способности, а `PLAN_XMAS.md` стр. 13 запрещает: «Нельзя: … нагрузки, пролёты …»; `CLAUDE.md` стр. 12: «Выдумывать … нагрузки … Нет источника → нет утверждения». Кроме того, формулировка неточна: в модели узлы держат ещё брус и 196 шурупов и анкеров (`layout.json` `summary.fasteners: 196`), а они не изделия RIVON. Можно так: «W tej pergoli pracują trzy typy łączników RIVON» или «Trzy typy łączników — i tu są». |
| 10 | Пост: **«Stal ocynkowana ogniowo, malowana proszkowo na czarno.»** | OK | `PLAN_XMAS.md` стр. 12: «Можно: … "stal ocynkowana ogniowo, malowana proszkowo na czarno"». `CLAUDE.md` стр. 35: «Публично можно: "stal ocynkowana ogniowo, malowana proszkowo na czarno"». Фраза относится только к łącznikom, не к шурупам. |
| 11 | Пост: **«wizualizacja 3D»** | OK, обязательно | `CLAUDE.md` стр. 13: «Выдавать CGI за съёмку, испытание или реальный проект клиента [нельзя]. Помечать «wizualizacja» там, где это важно для понимания». `AUTOMATION/DAILY_RUN.md` стр. 44: в post.md обязательно «wizualizacja 3D». Рекомендация: сад фотореалистичный, а слова «gotowa pergola» можно принять за реальный проект клиента. Поэтому «wizualizacja 3D» лучше поставить в первую строку описания. По желанию её можно дать мелко на экране. |
| 12 | Сцена: новый сад, не как в RVN-0001 | OK (правило серии) | `PLAN_XMAS.md` стр. 16: «Ни один ролик не повторяет окружение предыдущего (новый двор/сад/дом)». В `xmas_shots.py` стр. 103–104, 120–153 собрана своя сцена: терраса из плитки, дубовый стол, дом слева. |
| 13 | Камера: «логотип к камере» у Trojak 3D C1 | OK, проверить на превью (это не публичное утверждение) | Подтверждённая в коде маркировка RIVON на C1 смотрит **внутрь** перголы: `film_anim_v5_lab.py` стр. 28: `LOGO_C1 = (-1.65, -2.7471, 2.5499)`, нормаль +x, «engraved RIVON mark on Trojak C1 (faces into the pergola)». Камера X13 смотрит снаружи, с −Y (`xmas_shots.py` стр. 111). По `RVN-0002/dossier.md` стр. 34 на внешней грани рукава есть рельеф, но «что именно изображено на первом месте, надо проверить рендером». Если логотипа с −Y не видно, ничего страшного: геометрию и логотип не трогаем (`CLAUDE.md` стр. 11). |
| 14 | Раздел сценария «Не говорим: размеры, нагрузки, сроки, цены, сертификаты, гарантии, "bez pozwoleń"» | NEEDS CHANGE (неполный) | `PLAN_XMAS.md` стр. 13 запрещает также: «пролёты», «ciśnieniowa как наша услуга, Mocowanie dach, узлы конька, стены беседок (ещё не в продаже), порода дерева RIVON». Добавить в сценарий, полный список ниже, раздел 2. |
| 15 | Факты сценария «только из PLAN_XMAS.md / CAD владельца» со ссылкой на «правило владельца, CLAUDE.md; layout.json» | OK | Ссылки верны: `CLAUDE.md` стр. 21–22; `layout.json` `parts` и `notes`. |

## 2. Что нельзя утверждать в этом ролике
Ни текстом на экране, ни в посте, ни в хэштегах:
- **Количество** деталей («22 mocowania», «4 stopy», «30 łączników»), число шурупов. Это цифры RIVON (`PLAN_XMAS.md` стр. 13), к тому же в файлах они расходятся: `NOTES.md` «x18», `layout.json` 22.
- **Размеры:** перголы (3,5 × 6 м), высоты, сечения бруса (94/96/100 мм, 45×95), толщины стали, шурупы 8×80, код цвета в цифрах (RAL 9005). Разрешена только формулировка «malowana proszkowo na czarno» (`PLAN_XMAS.md` стр. 12–13; `CLAUDE.md` стр. 34: «В роликах размер/строгание не называем»).
- **Нагрузки и надёжность:** «trzyma», «wytrzyma», «cała konstrukcja opiera się na…», снег и ветер, **пролёты** (`PLAN_XMAS.md` стр. 13).
- Сертификаты (CE, ETA, PN-EN), гарантии, цены, комплектацию, сроки монтажа («w jeden dzień», «weekend»), «bez pozwoleń» (`CLAUDE.md` стр. 12).
- Как Stopa крепится к основанию: тип анкера, «na kostkę / na beton», «bez fundamentu». Анкеры в модели — допущение визуализации (`rivon_config.json` стр. 2: «Visualisation proposal, NOT an engineering specification»).
- Порядок, инструкцию и инструменты монтажа, число шурупов на узел (вопрос открыт, см. `RVN-0002/dossier.md` §5).
- **Порода дерева** («sosna», «świerk»). В сцене материал называется `pine`, но порода дерева RIVON под запретом. Дубовый стол — реквизит, не называть его «drewno RIVON». Импрегнацию в этом ролике лучше не упоминать: она разрешена (`PLAN_XMAS.md` стр. 12), но в кадре её не видно.
- Ciśnieniowa как услугу RIVON, Mocowanie dach, узлы конька, стены беседок (`PLAN_XMAS.md` стр. 13). Крыши в X13 нет: листы удалены (`xmas_shots.py` стр. 59–62), поэтому не говорить о кровле совсем.
- Trójnik 2D и кровельные детали: в этой перголе их нет. Не называть их, чтобы не показалось, что метки к ним относятся.
- Что это реальный проект или съёмка («u naszego klienta», «realizacja»). Это CGI, обязательно «wizualizacja 3D» (`CLAUDE.md` стр. 13).
- Что шурупы и анкеры — изделия RIVON, и что «stal ocynkowana ogniowo…» относится к ним. Фраза относится только к łącznikom.
- «Głos: AI»: голоса нет, строку из шаблона post.md (`DAILY_RUN.md` стр. 44) убрать. Метку ИИ на площадке всё равно включить, потому что видео — CGI.
- Сравнения с конкурентами и чужие бренды (BUDX, SIMKA, TRYS, MBD) (`CLAUDE.md` стр. 18).

## 3. Что реально в рендере (проверка 3D)
- `layout.json` → `parts` (стр. 2–785), 30 записей по полю `cad`: **Stopa 4** (C1–C4, низ столбов), **Trojak 3D 4** (C1–C4, углы на z 2500), **Mocowanie belek 2 22** (`MOCOW_L_0…10` на внутренней грани `BEAM_LONG_L`, x −1651; `MOCOW_R_0…10` на внутренней грани `BEAM_LONG_R`, x +1651; по одной с каждой стороны на каждое из 11 стропил). Совпадает с `summary.parts: 30` (стр. 4014). Других типов нет, Trójnik 2D нет.
- `timber` (19): 4 столба, 4 балки (2 длинные, 2 торцевые), 11 стропил. Всё из дерева, материал `pine_planed` → в X13 `pine_x`.
- `fasteners` (196): 164 шурупа по дереву (Stopa 16, Trojak 32, Mocowanie 132) и 16 анкеров Stopa. Все — одна сетка шурупа из кода `film_lib.py` с материалом `fastener_bright_zinc` (светлый цинк, не чёрный порошок). Это не изделия RIVON. Они не подписаны, и сценарий их не называет: **нарушения нет**. Только сетки из STEP (`cad/*.stl`) получают материал `RIVON_black_powder_coat`.
- Кровля: `build_pergola()` вызывает `film_roof.build_roof()`. В v6b он создаёт только листы `SHEET_*` («firring strips removed on the owner's request», `film_roof.py` стр. 92), а X13 их удаляет (`xmas_shots.py` стр. 61–62). Значит, кровли, клиньев и Mocowanie dach в кадре нет.
- Расхождение в файлах: `NOTES.md` стр. 2 «Mocowanie belek 2 x18» против 22 в `layout.json`. В ролик это не попадает, исправить запись должен владелец NOTES (я файл не менял).
- **Дефект сцены (не факт, но влияет на кадр Stopa, 2,3–5,3 с):** плита террасы `x_terrace` (`xmas_shots.py` стр. 125) — коробка высотой 0,08 с центром на z −0,03, то есть от −70 до **+10 мм**. Опорная пластина Stopa по CAD лежит на z 0…2 мм (`Stopa_s0.stl` z −2…0 плюс `t_mm` z 2), головки анкеров поднимаются примерно до 8 мм, низ столба на z 2 мм. В итоге пластина и анкеры Stopa **утоплены в плитку**, а плитка режет низ гильзы и столба на 8–10 мм. Это пересечение (`CLAUDE.md` стр. 14: «пересечения») прямо в макро Stopa. Чинить в Blender: верх плитки на z ≤ 0, например центр −0,04 вместо −0,03, или поднять всю перголу. Проверить на превью.
- Попутно для QA: соседские заборы и прочий реквизит `neighbourhood()` не должны быть чёрными стальными деталями рядом с перголой. Сам я это не проверял.

## 4. sources (для БД, `studio_db.py` → таблица `sources(video_id, url, fact)`)
```
studio/AUTOMATION/PLAN_XMAS.md | Разрешённые названия изделий: Stopa, Trojak 3D, Mocowanie belek 2 (стр. 12)
studio/AUTOMATION/PLAN_XMAS.md | Публично можно: «stal ocynkowana ogniowo, malowana proszkowo na czarno» (стр. 12)
studio/CLAUDE.md | Mocowanie belek 2: пластина на внутренней грани балки, krokiew вставляется в него (стр. 21)
studio/CLAUDE.md | Trojak 3D: две верхние балки заполняют верх гнезда над столбом (стр. 22)
studio/CLAUDE.md | CGI помечать «wizualizacja» (стр. 13)
videos/rivon_film/layout.json | Пергола в рендере: Stopa ×4 под столбами, Trojak 3D ×4 в углах, Mocowanie belek 2 ×22 на внутренних гранях длинных балок; других деталей RIVON нет
videos/rivon_film/NOTES.md | Пергола из точных STEP-сеток RIVON, 0 коллизий; стропило входит в канал Mocowanie belek 2 на внутренней грани (стр. 2–3)
```
