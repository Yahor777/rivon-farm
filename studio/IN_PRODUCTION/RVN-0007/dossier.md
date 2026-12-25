# RVN-0007 «Słup nad ziemią, nie w ziemi» — досье Research & Fact Checking

Дата проверки: 25.12.2026. Цитаты основных источников (GTR-215, Lebow & White, ITD/fachowydekarz, Bochemit, MKiŚ, Vidaron) сверены дословно с открытыми страницами (Exa fetch / WebFetch). FPL-097, GTR-275 и ITB/Sudoł цитируются по полному тексту из выдержек поиска Exa, сами документы отдельно не открывались. Informationsdienst Holz взят из досье RVN-0009 (проверено 09.12). Внешние источники используются только для **общих фактов о древесине**. О RIVON сказано только то, что разрешено в `AUTOMATION/PLAN_XMAS.md` и видно в CAD (`videos/rivon_film/layout.json`).

## Вывод для сценария (коротко)

1. **Мысль подтверждена.** Вкопанное в грунт дерево быстрее всего разрушается на линии грунта (USDA FPL, два независимых документа; GTR-215 прямо распространяет это на перголы). Почва — постоянный источник влаги (USDA FPL, Vidaron). Поэтому PN-EN 335 выделяет контакт с грунтом в отдельный, более тяжёлый класс использования (4), а дерево снаружи над грунтом относится к классу 3 (ITD Poznań, Bochemit). Отделение дерева от грунта — базовая конструктивная мера защиты (USDA FPL; poradnik Ministerstwa Klimatu i Środowiska).
2. **Что можно сказать о RIVON:** в перголе деревянный słup стоит в стальном łączniku Stopa, и дерево не касается земли. Источник — геометрия: `layout.json` POST_C1 низ на z 2 мм на опорной плите STOPA_C1, а Stopa — разрешённое название (PLAN_XMAS). В кадре Stopa стоит на бетонном фундаменте, поднятом над газоном. Это решение сцены (визуализация), а не спецификация монтажа RIVON.
3. **Чего не говорим:** что Stopa «защищает», «сушит» или «продлевает жизнь» столбу; что она лучше других опор; цифры (зазор, годы, классы для RIVON, влажность, «в 11 раз»). Подробно — раздел «Нельзя утверждать».

## 1. Линия грунта — самое опасное место

**USDA Forest Products Laboratory, Clausen C. A., Glass S. V. (2012). «Build Green: Wood Can Last for Centuries», FPL-GTR-215**
URL: https://research.fs.usda.gov/download/treesearch/41469.pdf
- EN: «The same principles of decay that are applicable to buildings also apply to wooden decks, fences, boardwalks, pergolas, gazebos, planters, and playground structures.»
- EN: «The greatest decay hazard exists at the ground line.»
- EN: «Soil usually provides a continuous source of moisture for decay fungi.»
- RU: те же принципы гниения, что и для зданий, относятся к настилам, заборам, **перголам**, беседкам. Наибольшая опасность гниения — на линии грунта. Почва обычно служит постоянным источником влаги для дереворазрушающих грибов.
- Тот же документ (раздел «Water Collecting Against Wood»): основания столбов, стоящих прямо на плитах и дорожках, подвержены гниению: вода из луж капиллярно уходит в торец. Совет: «posts … do not rest directly on the hard surface». Это **предупреждение и для нас**: не утверждать, что любая опора решает проблему воды (см. «Нельзя», п. 3).

**USDA FPL, Lebow S. T., White R. H. (2007). «Durability of Wood in Construction»**
URL: https://www.fpl.fs.usda.gov/documnts/pdf2007/fpl_2007_lebow004.pdf
- EN: «Soil provides a continuing source of moisture. Nondurable wood in contact with the ground will decay most rapidly at the ground line where moisture from soil and the supply of oxygen within the wood support growth of decay fungi.»
- EN: «As the distance above ground increases, the decreasing moisture content limits fungal growth unless the wood is wetted through exposure to rain or from water entrapped as a consequence of design or construction practices.»
- EN (конструктивная защита): «the wood has been kept dry by a barrier over the structure (roof plus overhang), by maintaining a separation between the ground and the wood elements (foundation), and by preventing accumulation of moisture in the structure (ventilation).»
- RU: почва — постоянный источник влаги. Нестойкая древесина в контакте с грунтом быстрее всего гниёт на линии грунта: там есть и влага из почвы, и кислород. Чем выше над землёй, тем меньше влажность и тем хуже грибам, если только дерево не мокнет от дождя или от воды, задержанной конструкцией. Дерево сохраняют сухим, в том числе **отделяя элементы от грунта (фундамент)**.
- Там же: «Wood absorbs water through cut ends about 11 times faster than through lateral surfaces». Множитель в ролик **не берём** (в источниках FPL он разный: 10–100×, см. досье RVN-0009).

**Подтверждение (не основной источник):** USDA FPL Research Note FPL-097 (1965), https://www.fpl.fs.usda.gov/documnts/fplrn/fplrn97.pdf — «untreated posts and poles set in the ground are exposed to ideal conditions for fungus attack, and their service will usually be terminated by decay near the ground line».

## 2. PN-EN 335: контакт с грунтом — отдельный, более тяжёлый класс

**doc. dr hab. inż. Andrzej Fojutowski, Instytut Technologii Drewna (Poznań) — «Zabezpieczenie drewna», tabela 1 «Klasy użytkowania drewna [PN-EN 335-2]» (fachowydekarz.pl, 2012)**
URL: https://fachowydekarz.pl/zabezpieczenie-drewna/
- PL: «3.2 na zewnątrz, nad gruntem, niezabezpieczone — często > 20%»
- PL: «4.1 na zewnątrz, w kontakcie z gruntem i/lub słodką wodą — zazwyczaj lub stale > 20%»
- PL: классы идут «z narastającym ryzykiem zaatakowania drewna przez czynniki biologiczne».
- RU: класс 3 — снаружи над грунтом, влажность «часто > 20 %»; класс 4 — снаружи в контакте с грунтом, «обычно или постоянно > 20 %». Классы упорядочены по нарастанию биологического риска.
- Примечание: таблица по старой редакции PN-EN 335-2 (2007). Действующая — PN-EN 335:2013 (ITB, см. ниже), деление «3 — над грунтом / 4 — контакт с грунтом» то же.

**Bochemit (Bochemie PL), «Jaka jest legislatywa» — таблица klas użytkowania wg PN-EN 335**
URL: https://www.bochemit.pl/pl/o-impregnacji/jaka-jest-legislatywa/a-26/
- PL, класс 3: «Drewno w plenerze nad ziemią, narażone na cyklicznie podwyższoną wilgotność» / «drewno zewnętrzne, ale bez kontaktu z podłożem».
- PL, класс 4: «Drewno jest trwale w kontakcie z ziemią lub słodką wodą, narażone na działanie wilgoci» / «drewno osadzone w ziemi lub w wodzie (nawet częściowo)» / «wilgotność drewna ciągle wyższa niż 20%».

**ITB, dr inż. Ewa Sudoł, «Trwałość drewna – prawda a mity» (seminarium, Warszawa, 19.05.2025)**, gov.pl
URL: https://www.gov.pl/attachment/33c76328-cbb8-49d0-84bb-6ca00f688ca1
- Подтверждает действующую норму: «PN-EN 335:2013 Trwałość drewna i materiałów drewnopochodnych. Klasy użytkowania…», KL4 — «bezpośredni kontakt z gruntem i/lub wodą słodką»; среди способов повысить долговечность первым названо «projektowanie – rozwiązania konstrukcyjno-architektoniczne». (Текст таблицы в PDF распознаётся с перемешанными колонками, поэтому дословно цитируем только эти фрагменты.)

## 3. Конструктивная мера: дерево не должно касаться грунта

**Ministerstwo Klimatu i Środowiska, «Budownictwo drewniane. Poradnik dla inwestora» (maj 2022; aut. mgr inż. E. I. Kotwica, dr inż. P. Sulik, mgr inż. U. Kotwica, M. Beśka)**
URL: https://redakcja.samorzad.gov.pl/attachment/1bf708fc-6f39-4605-af79-20d280e6b3db
- PL (что должен учитывать проект): «rozwiązania detali, które uwzględniają specyfikę konstrukcji drewnianych – np. brak kontaktu elementów drewnianych z gruntem (konieczny dystans)…»
- PL (эксплуатация): «Szczególną uwagę zwracaj na podstawy słupów lub inne elementy drewniane usytuowane w pobliżu poziomu terenu. Nie dopuszczaj do zalegania śniegu czy wody w takich miejscach.»
- RU: в деталях проекта — отсутствие контакта деревянных элементов с грунтом (нужен зазор). Особое внимание основаниям столбов у уровня земли: не допускать, чтобы там лежал снег или стояла вода.

**Vidaron (Śnieżka, производитель средств для дерева), poradnik «Dlaczego nie powinno się osadzać drewna w ziemi?»**
URL: https://www.vidaron.pl/poradnik/dlaczego-nie-powinno-sie-osadzac-drewna-w-ziemi
- PL: «Drewno osadzone w ziemi ma nieustanny kontakt ze znajdującą się w glebie wodą i wilgocią. W związku z tym jest narażone na pleśń, korozję biologiczną i gnicie.»
- PL: «Można też posadowić drewno na specjalnych kotwach lub metalowych wspornikach wbijanych w ziemię lub osadzanych w fundamentach, aby nie miało ono kontaktu z podłożem.»
- RU: дерево в земле постоянно контактирует с почвенной водой и влагой, поэтому подвержено плесени и гниению. Можно поставить дерево на специальные анкеры или металлические опоры в фундаменте, чтобы оно не касалось основания.
- Это страница производителя покрытий (коммерческая). Используем как польское подтверждение общего принципа, не как рекомендацию бренда.

## 4. Торцы и вода у основания (контекст, в ролик не выносим)

- Торец впитывает воду намного быстрее боковых граней: USDA FPL Wood Handbook, гл. 4 (https://www.fpl.fs.usda.gov/documnts/fplgtr/fplgtr190/chapter%5F04.pdf), Lebow & White (выше). Подробно и с цитатами — `IN_PRODUCTION/RVN-0009/dossier.md` §3. В этом ролике про торцы **не говорим**: одна мысль — контакт с грунтом.
- **Важно (из досье RVN-0009):** Informationsdienst Holz, «Holz im Außenbereich»: «Der gefährdetste Punkt ist die untere Aufstandsfläche. Die korrosionsgeschützte Stahlplatte darf keinesfalls über das Holz hinausragen, da sich dort Wasser sammeln und über das Hirnholz in das Holz eindringen kann.» (https://www.hg-nord.de/konstruktiver-holzbau-bedachung.html?file=files%2Fhgnord%2Fdownload%2FKonstruktiverHolzbau%2FHolz_im+Aussenbereich.pdf). USDA FPL GTR-275 (https://research.fs.usda.gov/download/treesearch/59612.pdf): «many post footing configurations create conditions that trap moisture». Вывод: стальная опора убирает **контакт с грунтом**, но не делает основание столба «неуязвимым». Поэтому голос говорит только о контакте с землёй, а пост добавляет совет Министерства не допускать застоя воды и снега у оснований столбов.

## 5. Факты RIVON (внутренние)

| Утверждение | Где в ролике | Источник |
|---|---|---|
| Деревянный słup стоит в стальном łączniku **Stopa** | голос v2, кадр B | `videos/rivon_film/layout.json`: STOPA_C1 t_mm (−1750; −3000; 2), POST_C1 низ на z 2 мм (досье RVN-0013 п. 3); название — PLAN_XMAS «Можно» |
| Дерево не касается земли | голос v2, кадр B (низкий план) | та же геометрия: столб упирается в плиту Stopa, плита — на фундаменте; в сцене фундамент выше газона |
| Stal ocynkowana ogniowo, malowana proszkowo na czarno | пост | PLAN_XMAS «Можно» (дословно); CLAUDE.md, факты 15.12 |
| Маркировка RIVON на рукаве Stopa | кадр B (макро) | `BRAND/brand_standard.md` («маркировка на изделии из STEP»). Анализ `cad/Stopa_s0.stl`: плотный кластер мелких треугольников на грани y = 0 рукава (x ≈ 8–95 мм, z ≈ 42–84 мм), в мире это грань y = −3,00 м у C1, смотрит в −Y. **Художнику подтвердить на рендере**, что это маркировка, а не отверстия. |
| Три способа покупки | пост (одна строка) | PLAN_XMAS «Можно» |
| Анкеры Stopa в фундаменте | в кадре только в расфокусе | допущение визуализации (`rivon_config.json`: «Visualisation proposal, NOT an engineering specification», досье RVN-0013); не называем и крупно не показываем |
| Контрастный вкопанный столб | кадр A, C | **не RIVON**: обычный столбик старого соседского штакетника, без стали. В посте прямо сказано, что это обычный вкопанный столб |

## Нельзя утверждать

1. Что Stopa **защищает** дерево от влаги или гниения, «сушит» низ столба, «продлевает жизнь» перголы, «столб не сгниёт». Источники говорят о пользе отделения от грунта в целом и предупреждают о воде, задержанной у торца на стальной опоре (Informationsdienst Holz, GTR-275, досье RVN-0009 п. 7).
2. Что Stopa **лучше** других опор, анкеров или бетонирования. В ролике есть только контраст «вкопанный столб ↔ столб над землёй». Это общий принцип с источником, а не сравнение изделий. Не называть чужие изделия.
3. Что любой столб на опоре в безопасности. Вода и снег у основания остаются риском (Ministerstwo: «Nie dopuszczaj do zalegania śniegu czy wody»; GTR-215: posts on hard surfaces).
4. **Цифры:** зазор над землёй (5/15/30 см, «8 in.»), сроки службы (лет), влажность (20 %), «11× / 10–100×», номера классов и норм (EN 335, «klasa 4»). В голосе и в посте их нет. В досье и `sources` они остаются для рецензента.
5. Класс использования, сертификаты, нагрузки, размеры, гарантии RIVON; порода дерева RIVON.
6. Связь «у RIVON столб над землёй, поэтому достаточно impregnacji zanurzeniowej». Это вывод о классе использования дерева RIVON, данных нет. Импрегнацию в этом ролике не упоминаем вообще. Ciśnieniowa — не наша услуга, не упоминается.
7. Способ крепления Stopa к основанию (тип анкера, «na beton / na kostkę / bez fundamentu»), глубину фундамента.
8. Что тёмная полоса в кадре A — это гниль. В кадре показана **мокрая** полоса (влажное дерево и, максимум, лёгкий зеленоватый налёт). Голос говорит общий факт «najszybciej gnije», картинка показывает его причину (влагу).

## Предлагаемые формулировки PL

1. «Wkopany słup najszybciej gnije tam, gdzie wchodzi w ziemię.» — GTR-215 «The greatest decay hazard exists at the ground line»; Lebow & White «decay most rapidly at the ground line»; FPL-097.
2. «Gleba cały czas trzyma go w wilgoci.» — Lebow & White «Soil provides a continuing source of moisture»; GTR-215 «continuous source of moisture»; Vidaron «nieustanny kontakt ze znajdującą się w glebie wodą i wilgocią»; PN-EN 335 kl. 4 «trwale w kontakcie z ziemią… wilgotność drewna ciągle wyższa niż 20%» (без цифры).
3. «A tu drewniany słup stoi w stalowym łączniku Stopa. Drewno w ogóle nie dotyka ziemi.» — layout.json (геометрия RIVON), PLAN_XMAS (название); общий принцип: Ministerstwo «brak kontaktu elementów drewnianych z gruntem», Lebow & White «separation between the ground and the wood elements (foundation)», Vidaron «aby nie miało ono kontaktu z podłożem».
Запасная к п. 1, если рецензент сочтёт «najszybciej gnije» слишком общим для пропитанного дерева: «Wkopany słup zwykle gnije najpierw tam, gdzie wchodzi w ziemię.» (FPL-097 «terminated by decay near the ground line»).

## Строки для таблицы `sources` (studio.db)

| url | fact |
|---|---|
| https://research.fs.usda.gov/download/treesearch/41469.pdf | USDA FPL GTR-215: принципы гниения относятся и к перголам; «The greatest decay hazard exists at the ground line»; почва — постоянный источник влаги; столбы не ставить прямо на твёрдое покрытие |
| https://www.fpl.fs.usda.gov/documnts/pdf2007/fpl_2007_lebow004.pdf | USDA FPL Lebow & White 2007: дерево в контакте с грунтом быстрее всего гниёт на линии грунта; отделение элементов от грунта (фундамент) — конструктивная защита |
| https://www.fpl.fs.usda.gov/documnts/fplrn/fplrn97.pdf | USDA FPL-097: вкопанные столбы обычно разрушаются гниением у линии грунта |
| https://fachowydekarz.pl/zabezpieczenie-drewna/ | ITD (Fojutowski), PN-EN 335-2: kl. 3 nad gruntem (często >20%), kl. 4 kontakt z gruntem (zazwyczaj lub stale >20%) |
| https://www.bochemit.pl/pl/o-impregnacji/jaka-jest-legislatywa/a-26/ | PN-EN 335: kl. 4 «trwale w kontakcie z ziemią… narażone na działanie wilgoci»; kl. 3 «bez kontaktu z podłożem» |
| https://www.gov.pl/attachment/33c76328-cbb8-49d0-84bb-6ca00f688ca1 | ITB (Sudoł 2025): PN-EN 335:2013, KL4 — bezpośredni kontakt z gruntem; rozwiązania konstrukcyjne zwiększają trwałość |
| https://redakcja.samorzad.gov.pl/attachment/1bf708fc-6f39-4605-af79-20d280e6b3db | MKiŚ poradnik 2022: «brak kontaktu elementów drewnianych z gruntem (konieczny dystans)»; uwaga na podstawy słupów, nie dopuszczać zalegania śniegu i wody |
| https://www.vidaron.pl/poradnik/dlaczego-nie-powinno-sie-osadzac-drewna-w-ziemi | Vidaron: drewno w ziemi — nieustanny kontakt z wodą i wilgocią, gnicie; kotwy/wsporniki w fundamentach, żeby nie miało kontaktu z podłożem |
| https://www.hg-nord.de/konstruktiver-holzbau-bedachung.html?file=files%2Fhgnord%2Fdownload%2FKonstruktiverHolzbau%2FHolz_im+Aussenbereich.pdf | (ограничение) Informationsdienst Holz: нижняя опорная поверхность — самое уязвимое место; вода на стальной плите уходит в торец |
| studio/AUTOMATION/PLAN_XMAS.md | Название Stopa; «stal ocynkowana ogniowo, malowana proszkowo na czarno»; три способа покупки; запрет цифр RIVON, ciśnieniowej как услуги |
| videos/rivon_film/layout.json | STOPA_C1…C4 под столбами; низ POST_C1 на плите Stopa (z 2 мм) |
