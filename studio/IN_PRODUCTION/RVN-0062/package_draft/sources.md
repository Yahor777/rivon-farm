# RVN-0062 — źródła / источники фактов (проверка — `IN_PRODUCTION/RVN-0062/factcheck.md`)

| Утверждение | Источник |
|---|---|
| «Ta krokiew nie leży na belce» | CAD RIVON `videos/rivon_film/layout.json`: низ RAFTER_k 2502,0 мм = седло MOCOW_*_k 2502,0 мм; krokiew между belkami, сверху на belce не лежит |
| «Od góry wchodzi w łącznik Mocowanie belek 2» | движок сборки `videos/weekly/engine.py` (krokwie вертикально сверху, стр. 485–487, 554, 578); проверка спуска RAFTER_5 — 0 пересечений (`factcheck.md` п. 4) |
| «Łącznik przykręcasz po wewnętrznej stronie belki» | правило монтажа владельца (`studio/CLAUDE.md`: «Mocowanie belek 2: пластина на ВНУТРЕННЕЙ грани балки, krokiew вставляется в него»); layout.json: плиты всех 22 MOCOW на внутренних гранях BEAM_LONG_L/R, зазор 0,00 мм |
| «I tak przy każdej krokwi» | layout.json: 11 krokwi × 2 MOCOW (22 шт.), все одинаково |
| «Stal ocynkowana ogniowo, malowana proszkowo na czarno»; три способа покупки (в посте) | `studio/AUTOMATION/PLAN_XMAS.md` («Можно»), факты руководства 15.12.2026 |

Не утверждаем: что верх krokwi вровень с belką (сечение krokwi в модели не подтверждено владельцем), размеры, нагрузки, сроки монтажа, цены, сертификаты, породу дерева. Шурупы снизу krokwi 5 в ролике ещё не вкручены (krokiew только что положена) — это не утверждение о крепеже.
Ассеты: Poly Haven CC0 (coated_pine, leafy_grass, concrete_floor_worn_001 — фундаменты, brick_factory_01 — только HDRI-освещение, island_tree_02 без листьев, fir_sapling_medium, shrub_04 — веточки живой изгороди), Kenney CC0 impacts (`videos/weekly/sfx`), Moodist (wind, crows — лицензия Pixabay/CC0 проекта), подпись S1 — собственная, голос VoxCPM2 (Apache-2.0).
