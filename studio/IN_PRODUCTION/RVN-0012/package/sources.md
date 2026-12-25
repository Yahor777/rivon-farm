# RVN-0012 — źródła faktów

Film bez głosu i bez napisów (poza logo na końcu). Jedyne informacje: opis w poście.

- Nazwy wyrobów „Stopa”, „Trojak 3D”, „Mocowanie belek 2” — nazwy wyrobów RIVON (dane właściciela; studio/AUTOMATION/PLAN_XMAS.md, lista dozwolonych faktów 22.12.2026).
- Mocowanie belek 2 na wewnętrznej stronie belki, krokiew osadzona w łączniku — zasada montażu właściciela (studio/CLAUDE.md, „Zasady montażu RIVON”).
- „Stal ocynkowana ogniowo, malowana proszkowo na czarno” — sformułowanie zatwierdzone do publikacji przez kierownictwo RIVON 15.12.2026 (studio/CLAUDE.md, „Fakty RIVON”).
- Części na trawie to części tej samej pergoli z modelu (layout.json): nie twierdzimy, że to zestaw sprzedażowy ani jaka jest komplektacja; nie podajemy liczby elementów.
- Kolejność i kierunki montażu w animacji — sprawdzone ruchy z RVN-0006/0016 (videos/weekly/engine.py, layout.json); przeloty części z trawy na miejsce (fazy lotu, część z częścią) sprawdzone skryptem BVH co pół klatki: 0 przecięć; dosadzanie po locie = ruchy z RVN-0006 (studio/SCENES/akademia_wood/xmas_shots.py, x12_collisions).
- Geometria łączników i logo — dokładne modele STEP właściciela (videos/rivon_film/cad), bez zmian.
- „Film to wizualizacja 3D. To animacja. Dźwięki dodane w montażu.” — oznaczenie CGI i dźwięku (studio/CLAUDE.md). Dźwięki: Moodist (ptaki, wiatr w drzewach, fale; pliki z repozytorium remvze/moodist, źródła Pixabay/CC0 wg repozytorium), uderzenia Kenney CC0 (videos/weekly/sfx), syntezowane tarcie i przeloty (sfx_wood.py), sygnatura S1 zatwierdzona przez właściciela 09.12.2026.
- Otoczenie: modele i tekstury Poly Haven CC0 (fir_sapling_medium, island_tree_02, plywood, gravel_floor_02, concrete_floor_worn_001), reszta zbudowana w scenie.
- Nie podajemy: wymiarów, liczby części, gatunku drewna, obciążeń, cen, terminów montażu, certyfikatów (PLAN_XMAS.md).
