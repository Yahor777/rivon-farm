# RVN-0005: проверка фактов v3, финальный текст голоса (Research & Fact Checking, 25.12.2026)

Проверен финальный текст из `polish_edit.md` («Итоговый текст голоса», 6 фраз) по `sources.json`, `dossier.md`, `factcheck_script.md` и по правилам `PLAN_XMAS.md` («Только подтверждённые факты»). Шесть ключевых URL я открыл заново 25.12.2026. Брал только URL из `sources.json`.

## Фразы голоса

| # | Фраза | Вердикт | Источник | Комментарий |
|---|---|---|---|---|
| 1 | Tego miejsca po montażu już nie pomalujesz, chyba że wszystko rozkręcisz. | **GO** | OBI; Vidaron (Renowacja); ITB/Książek | Общий совет. Правка из v1 («только после разборки») учтена. |
| 2 | Końce belek chowają się w łącznikach, a słup siedzi w stopie. | **GO** | Аналог: OBI («końce słupów osadzone w … kotwie»). Геометрия по CAD | Это не совет, а описание узла на экране. Названия изделий разрешены (PLAN_XMAS). Цифр нет, глубины не названы. Свойств RIVON фраза не утверждает. |
| 3 | Pędzlem tam nie dojdziesz. | **GO** | OBI («niewidoczne po złożeniu»); ITB | Общий совет. |
| 4 | Dlatego zabezpiecz drewno jeszcze przed montażem, ze wszystkich stron. | **GO** | OBI («jeszcze przed montażem», почти дословно); Vidaron («na każdej powierzchni/stronie elementu»); NHBC 9.5.5; BRANZ | Это совет в повелительной форме. Фраза не говорит, что RIVON требует покрытия. |
| 5 | Najstaranniej końce, bo chłoną wodę szybciej niż boki. | **GO** | USDA FPL AH 647; Osmo UK (end grain); kb.pl; Holzbau Deutschland | Сравнивается торец с пластью и кромкой, как в источниках. «Najstaranniej» опирается на OBI («szczególnie końcówki belek i słupów»), FPL («particularly the end grain») и kb.pl (толще слой на концах). Цифр нет. |
| 6 | Poczekaj, aż powłoka wyschnie. Dopiero wtedy skręcaj. | **GO** | Vidaron («Po wyschnięciu ponownie skręcić»); Osmo UK (hidden surfaces) | Часов нет, марок средств нет. |

**Проверка запретов.** В тексте нет цифр, часов сушки, сроков службы, марок средств и слов «RIVON требует покрытия». О влаге или гнили внутри узла тоже ничего нет. Что сталь держит влагу, не утверждается. **Обязательных правок нет.**

## Повторная проверка URL (25.12.2026)

| Источник | URL | Дословная цитата | Доступен |
|---|---|---|---|
| OBI, пергола | https://www.obi.pl/porady-i-inspiracje/ogrod-i-wypoczynek/garaze-i-domki-ogrodowe/pergola-ogrodowa-z-drewna-jak-zbudowac-drewniana-pergole-krok-po-kroku | «Najlepszym momentem na impregnację i malowanie pergoli jest etap przed montażem – jeszcze zanim drewno zostanie połączone w konstrukcję. To pozwala dokładnie zabezpieczyć wszystkie powierzchnie, również te niewidoczne po złożeniu (np. końce słupów osadzone w gruncie lub kotwie).»; «Poszczególne elementy pergoli najlepiej impregnować jeszcze przed montażem» | да (200; с UA бота отдаёт 404) |
| Vidaron (Śnieżka), TDS | https://www.karty-techniczne.sniezka.pl/pl/VIDARON_IMPREGNAT_OCHRONNO-DEKORACYJNY_POW%c5%81OKOTW%c3%93RCZY.pdf | «Impregnowanie wykonać na każdej powierzchni/stronie elementu – nie dopuścić do pozostawienia surowej powierzchni drewna.»; «elementy poddane odnowieniu należy rozmontować»; «Po wyschnięciu ponownie skręcić.» | да (200) |
| USDA FPL AH 647 | https://www.fpl.fs.usda.gov/documnts/usda/ah647.pdf | «The end grain of wood absorbs moisture faster than the face grain, and finishes generally fail in this area first»; «it must be applied to all wood surfaces, particularly the end grain.» | **нет из этой среды** (403 на весь домен fpl.fs.usda.gov). Цитаты сверены по сохранённой копии, дата копии неизвестна |
| Osmo UK, end grain | https://osmouk.com/faq/products/best-end-grain-wood-sealer-for-cut-ends/ | «When unprotected, these exposed ends or cuts act like straws, pulling in moisture far quicker than the face or edge grain.» | да (200) |
| Osmo UK, hidden surfaces | https://osmouk.com/faq/application-for-hidden-wooden-surfaces/ | «For optimal results, please apply Osmo products to all hidden wooden surfaces prior to installation and weathering.»; «Once the final Osmo product is dry, you may complete the installation of your project» | да (200) |
| kb.pl | https://kb.pl/materialy-budowlane/lakiery-i-impregnaty/malowanie-drewna-na-zewnatrz-tarasy-i-mala-architektura-ogrodowa-_wp26/ | «niedokładnie zabezpieczone końce desek błyskawicznie chłoną wodę opadową»; «Pamiętaj o nałożeniu grubszej warstwy preparatu na zakończeniach drewnianych elementów.» | да (200) |

Фраза 5 держится и без FPL: Osmo UK и kb.pl доступны и подтверждают её. В посте как источник для торцов указывать Osmo UK, а FPL оставить только в `sources.md`.

## Блок фактов для post.md (PL)

- Drewno najlepiej zabezpieczyć jeszcze przed montażem – wtedy dojdziesz też do miejsc, których po złożeniu nie widać. — https://www.obi.pl/porady-i-inspiracje/ogrod-i-wypoczynek/garaze-i-domki-ogrodowe/pergola-ogrodowa-z-drewna-jak-zbudowac-drewniana-pergole-krok-po-kroku
- Preparat nałóż na każdą stronę elementu, bez surowych miejsc. — https://www.karty-techniczne.sniezka.pl/pl/VIDARON_IMPREGNAT_OCHRONNO-DEKORACYJNY_POW%c5%81OKOTW%c3%93RCZY.pdf
- Najstaranniej końce: przez czoła drewno chłonie wodę szybciej niż przez boki. — https://osmouk.com/faq/products/best-end-grain-wood-sealer-for-cut-ends/ (oraz https://kb.pl/materialy-budowlane/lakiery-i-impregnaty/malowanie-drewna-na-zewnatrz-tarasy-i-mala-architektura-ogrodowa-_wp26/)
- Skręcaj dopiero, gdy powłoka wyschnie – czas schnięcia podaje karta techniczna Twojego preparatu. — https://osmouk.com/faq/application-for-hidden-wooden-surfaces/
- wizualizacja 3D
- Głos: AI

Примечание. URL Vidaron и Osmo содержат марки средств, а текст пунктов их не называет. `CLAUDE.md` запрещает чужие бренды, а `SCRIPT_APPROVED.md` — бренды средств. Поэтому в теле `post.md` оставьте только текст пунктов и две обязательные строки, а все URL вынесите в `sources.md`.
