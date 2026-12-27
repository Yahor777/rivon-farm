# RVN-0065 — źródła faktów

Film bez głosu. Napisy w filmie: nazwy pór roku „Zima”, „Wiosna”, „Lato”, „Jesień” (lewy górny róg) i logo na końcu. Pozostałe informacje: opis w poście (post.md).

## Twierdzenia w opisach

| Twierdzenie (post.md) | Gdzie | Źródło |
|---|---|---|
| Nazwy wyrobów „Trojak 3D”, „Mocowanie belek 2”, „Stopa” | IG, FB, TikTok, YT | Nazwy wyrobów RIVON (dane właściciela; studio/AUTOMATION/PLAN_XMAS.md, lista dozwolonych faktów 22.12.2026). Geometria w filmie: dokładne modele STEP/CAD RIVON (videos/rivon_film/cad), rozmieszczenie z videos/rivon_film/layout.json (FL.build_pergola → styled_pergola w studio/SCENES/akademia_wood/xmas_shots.py), bez zmian. |
| Krokwie w łącznikach Mocowanie belek 2 | IG, FB, YT | Zasada montażu właściciela (studio/CLAUDE.md, „Правила монтажа RIVON”); układ z layout.json. |
| „Stal ocynkowana ogniowo, malowana proszkowo na czarno.” | IG, FB, TikTok, YT | Sformułowanie zatwierdzone do publikacji przez kierownictwo RIVON 15.12.2026 (studio/CLAUDE.md; PLAN_XMAS.md „Можно”). |
| Belki, słupy i krokwie z drewna | IG, FB, YT | PLAN_XMAS.md „балки — дерево”; gatunku drewna nie podajemy. |
| Zmiana pór roku na cięciach, „zabieg filmowy, a nie zapis prawdziwego roku” | IG, FB, YT | Opis montażu: cztery stany tej samej sceny (shot_X65, sezon = funkcja klatki: f1–100 zima, f101–200 wiosna, f201–300 lato, f301–450 jesień), jedna ciągła ścieżka kamery. Nie jest to timelapse ani test. |
| Dom z czerwonej cegły, ogród, drzewo (gołe / kwitnące / zielone / pomarańczowe), śnieg, ślady od drzwi pod pergolę, krzewy, stół z czterema krzesłami, dzbanek, miska, donice, opadłe liście, cienie krokwi | wszystkie | Opis obrazu z wizualizacji (shot_X65; script.md). Ogród wymyślony na potrzeby filmu, nie realizacja klienta. |
| „Wizualizacja 3D.” | wszystkie | Oznaczenie CGI (studio/CLAUDE.md). Cały film to render 3D (Blender). |
| „Dźwięki dodane w montażu.” | wszystkie | Dźwięk z montażu: studio/AUTOMATION/audio/foley_x65.py + build_mix.py, sygnatura S1. |

## Nie twierdzimy (celowo pominięte)
- Że pergola „wytrzyma” zimę, śnieg, słońce, deszcz, „przetrwa lata”, „na lata”, „cały rok bez zmian” jako cecha wyrobu — brak danych. „Ta sama pergola” w tekstach opisuje montaż filmu (ta sama scena), nie trwałość.
- Obciążeń (w tym śniegiem), rozpiętości, wymiarów, liczby elementów.
- Mrozoodporności, odporności na UV/korozję, trwałości, gwarancji, certyfikatów.
- Niczego o dachu / pokryciu (pergola bez dachu).
- Gatunku drewna, impregnacji tej konkretnej pergoli, cen, terminów montażu.

## Zasoby (assets)
Obraz (studio/SCENES/akademia_wood/xmas_shots.py: shot_X65; wood_scenes.py), modele i tekstury Poly Haven CC0 (lista: studio/SCENES/akademia_wood/assets.txt):
- island_tree_02 — drzewa: zimą bez liści (x02_bare_trees, x64_snowify), wiosną/latem/jesienią liście przebarwione w shaderze (x65_recolor_leaves);
- fir_sapling_medium — iglaki za żywopłotem;
- shrub_04 — zeskanowane gałązki (sprig_lib) w krzewach sprig_ball (wiosną z kwiatami — forsycja, różowe) i żywopłotach sprig_hedge;
- large_red_bricks — cegła domu (x61_brick_mat);
- concrete_floor_worn_001 — betonowe fundamenty pod łącznikami Stopa;
- coated_pine — drewno pergoli; dark_wooden_planks / drewno płotu (plank_fence);
- brick_factory_01 (HDRI) — tylko oświetlenie (kamera widzi niebo proceduralne).
Zbudowane w scenie (bez zewnętrznych zasobów): dom polish_house z dachówką (x04_house_details), śnieg na ziemi z rzeźbą i śladami (x65_snow_ground), śnieg na pergoli (x64_pergola_snow), trawnik (varied_lawn, lawn_blades_v, stokrotki), opadłe liście (x65_leaf_mesh, x65_fallen_leaves) i spadające liście (x65_falling_leaves, deterministyczne), stół, krzesła, dzbanek, miska, donice (x65_summer_props), mgiełka (x62_haze), lakier proszkowy RAL 9005 (powder_coat, powder_coat_macro).

Dźwięk (studio/AUTOMATION/audio/foley_x65.py → IN_PRODUCTION/RVN-0065/audio/sfx_bed.wav → mix.wav):
- Moodist: nature/wind.mp3, nature/wind-in-trees.mp3, animals/crows.mp3, animals/birds.mp3, animals/crickets.mp3, animals/beehive.mp3 (repozytorium remvze/moodist; kod MIT, dźwięki na licencji Pixabay Content License lub CC0 wg README repozytorium — jak w RVN-0012/0064); każda pora roku ma własne tło, przełączane na cięciach (przenikanie 0,1 s);
- sygnatura S1 (AUDIO_LIBRARY/signature/S1_stal_i_drewno.wav) — własna RIVON, zatwierdzona przez właściciela 09.12.2026; na logo, 13,67 s.

Logo i podpis „Łączniki konstrukcyjne do drewna” — własne RIVON (MOTION_LIBRARY/remotion/src/X65.tsx, logo_w.png).
