# RVN-0064 — źródła faktów

Film bez głosu i bez napisów (poza logo na końcu). Jedyne informacje: opis w poście (post.md).

## Twierdzenia w opisach

| Twierdzenie (post.md) | Gdzie | Źródło |
|---|---|---|
| Nazwy wyrobów „Trojak 3D”, „Mocowanie belek 2” | IG, FB, TikTok, YT | Nazwy wyrobów RIVON (dane właściciela; studio/AUTOMATION/PLAN_XMAS.md, lista dozwolonych faktów 22.12.2026). Geometria w filmie: dokładne modele STEP/CAD RIVON (videos/rivon_film/cad), rozmieszczenie z videos/rivon_film/layout.json (FL.build_pergola → styled_pergola w studio/SCENES/akademia_wood/xmas_shots.py), bez zmian. |
| Krokwie osadzone w łącznikach Mocowanie belek 2 | YT | Zasada montażu właściciela (studio/CLAUDE.md, „Правила монтажа RIVON”: płyta na wewnętrznej stronie belki, krokiew wchodzi w łącznik); układ z layout.json. |
| „Stal ocynkowana ogniowo, malowana proszkowo na czarno.” | IG, FB, TikTok, YT | Sformułowanie zatwierdzone do publikacji przez kierownictwo RIVON 15.12.2026 (studio/CLAUDE.md, „Факты RIVON от руководства”; PLAN_XMAS.md „Можно”). |
| „To pergola bez dachu, więc śnieg leży prosto na belkach i krokwiach.” | IG, YT | Opis sceny: pergola w filmie bez pokrycia dachowego (styled_pergola usuwa arkusze SHEET_; script.md „Кровли нет”). Opis obrazu, nie cecha wyrobu. |
| Belki, słupy i krokwie z drewna | IG, FB, YT | PLAN_XMAS.md „балки — дерево”; gatunku drewna nie podajemy. |
| Śnieg, prószenie, niskie słońce, długie cienie, ślady stóp, podmuch zdmuchujący śnieżny pył z dachu, krzewy, dom z zaśnieżonym dachem, iglaki | wszystkie | Opis obrazu z wizualizacji (shot_X64, xmas_shots.py; script.md v1.1, STATUS.md). Zdarzenie wymyślone na potrzeby filmu, nie realizacja klienta. |
| „Wizualizacja 3D.” | wszystkie | Oznaczenie CGI (studio/CLAUDE.md: nie wydawać CGI za zdjęcia/realizację). Cały film to render 3D (Blender). |
| „Dźwięki dodane w montażu.” | wszystkie | Dźwięk z montażu: studio/AUTOMATION/audio/foley_x64.py + build_mix.py, sygnatura S1. |

Trzy sposoby zakupu (same łączniki / łączniki + nasze drewno / całość z montażem) — w tym filmie NIE wspominamy.

## Nie twierdzimy (celowo pominięte)
- Że pergola „wytrzyma śnieg”, „chroni przed śniegiem”, „nie boi się zimy”, „przetrwa zimę” — brak danych o obciążeniu śniegiem.
- Obciążeń (w tym śniegiem), rozpiętości, wymiarów, grubości warstwy śniegu, liczby elementów.
- Mrozoodporności, odporności na korozję w zimie, trwałości / żywotności, gwarancji, certyfikatów.
- Niczego o dachu / pokryciu (pergola w filmie jest bez dachu; nie sugerujemy, że można ją zadaszyć ani czym).
- Gatunku drewna, impregnacji tej konkretnej pergoli, cen, terminów montażu (PLAN_XMAS.md „Нельзя”).
- Łącznika Stopa nie wymieniamy w tekstach (w scenie jest u dołu słupów, ale na planie ogólnym jest mały i częściowo w śniegu).

## Zasoby (assets)
Obraz (studio/SCENES/akademia_wood/xmas_shots.py: shot_X64; wood_scenes.py), modele i tekstury Poly Haven CC0 (lista: studio/SCENES/akademia_wood/assets.txt):
- island_tree_02 — bezlistne drzewa poza kadrem (x02_bare_trees, oszronione x64_snowify): dają tylko cienie gałęzi na śniegu;
- fir_sapling_medium — iglaki ze śniegiem;
- shrub_04 — zeskanowane gałązki (sprig_lib) w krzewach sprig_ball i żywopłocie sprig_hedge (oszronione: x62_frost_sprigs, x64_snowify);
- brick_factory_01 (HDRI) — tylko oświetlenie (day_sun → world; kamera widzi niebo proceduralne Nishita, nie zdjęcie);
- concrete_floor_worn_001 — betonowe fundamenty pod łącznikami Stopa (x16_footings; pod warstwą śniegu);
- coated_pine — drewno pergoli i płotu (wood(): pergola pine_x, płot plank_fence „_larch”);
- white_plaster_02 — tynk domu (polish_house → render_mat; dom x64_house i domy sąsiadów z neighbourhood).
Zbudowane w scenie (bez zewnętrznych zasobów): śnieg na ziemi i dachach (x64_snow_mat), śnieg na pergoli (x64_pergola_snow), rzeźba śniegu na ziemi ze śladami stóp (x64_ground_hf), podmuch zdmuchujący śnieżny pył z okapu (x64_gust), płatki śniegu (x64_flakes, deterministyczne), dom polish_house, płot plank_fence, mgiełka (x62_haze), lakier proszkowy RAL 9005 (powder_coat, powder_coat_macro).

Dźwięk (studio/AUTOMATION/audio/foley_x64.py → IN_PRODUCTION/RVN-0064/audio/sfx_bed.wav → mix.wav):
- Moodist: nature/wind.mp3, nature/wind-in-trees.mp3, animals/crows.mp3 (pliki z repozytorium remvze/moodist; kod MIT, dźwięki na licencji Pixabay Content License lub CC0 wg README repozytorium — jak w RVN-0012);
- miękki „whoosh” ruchu kamery 4,2–9,4 s — syntezowany (studio/AUTOMATION/audio/sfx_wood.py, whoosh), zatwierdzony przez właściciela 09.12.2026;
- sygnatura S1 (AUDIO_LIBRARY/signature/S1_stal_i_drewno.wav) — własna RIVON, zatwierdzona przez właściciela 09.12.2026; na logo, 13,17 s.

Logo i podpis „Łączniki konstrukcyjne do drewna” — własne RIVON (MOTION_LIBRARY/remotion/src/X64.tsx, logo_w.png).
- Dźwięk podmuchu: Moodist `public/sounds/nature/howling-wind.mp3` (github.com/remvze/moodist, licencja jak pozostałe dźwięki Moodist — Pixabay/CC0), fragment 6,0–9,6 s, filtrowany, od 9,6 s filmu (IN_PRODUCTION/RVN-0064/STATUS.md «Звук r2»).
