# RVN-0063 «Cała belka, razem z końcami» — польская редактура голоса и пакет поста (Polish Editor, 26.12.2026)

Прочитано: `script.md` v1 (голос, кадры, факты), `dossier.md` (§0–§8, особенно §4 терминология, §5 красные флаги, §6 открытые вопросы, §7 безопасные фразы), `AUDIO_LIBRARY/voice/rivon_voice.json` (метод v3: ключевое слово в конце фразы, блоки 4–6 с при ≈ 145 сл/мин, `known_issues`, `assembly`), `AUTOMATION/PLAN_XMAS.md` («Можно / Нельзя»), `CLAUDE.md` (дерево RIVON — impregnacja zanurzeniowa, «вся балка, включая торцы»). Начала голосов сверены по `READY/*/captions.srt` и `voice_jobs`: 0001 «Zanim», 0004 «Pusty», 0005 «Tego», 0007 «Wkopany», 0010 «Wieczór», 0061 «Masz», 0062 «Ta». Первые строки IG/FB и заголовки YT сверены по `READY/*/post.md`. Новых фактов сверх `dossier.md` не добавлено.

Монтаж (из сценария): 17,0 с = 510 кадров. A f1–170 (0–5,67 с) балка уходит в ванну, к f120 (4,0 с) целиком под поверхностью; B f170–380 (5,67–12,67 с) макро мокрого торца; C f380–510 (12,67–17,0 с) отъезд, логотип ≈ f465 (15,5 с).

## §1. Что изменено и почему

1. **Начало v1: хук вместо термина.** В v1 «Przy impregnacji zanurzeniowej cała belka trafia do kąpieli, razem z końcami.» первые 10 слогов — термин в предложном падеже. Пока балка входит в ванну, зритель слышит учебник, а не картинку. Кроме того, «Przy» начинается с кластера [pʂ], а сама фраза звучит как определение из справочника. **Новый текст: «Cała belka idzie do kąpieli, razem z końcami.»**
   - Голос сразу говорит то, что видно на экране, и звучит живо: «belka идёт купаться». «Cała» в начале задаёт главную мысль. Ударный конец «razem z końcami» приходится на ≈ 2,3–3,2 с, когда под воду уходит торец.
   - «Trafia» → «idzie». Балку опускают на глазах у зрителя, «idzie do kąpieli» — так говорит плотник («idzie do wanny»). «Trafia» звучит как отчёт. По безопасности ничего не меняется: речь только о покрытии, всё по §7 п. 1.
   - Первое слово «Cała» не встречается в начале других голосов серии.
2. **Термин стал отдельной короткой фразой: «To impregnacja zanurzeniowa.»** Akademia должна назвать метод, и dossier §4 указывает «impregnacja zanurzeniowa» как основной термин. Теперь он стоит в именительном падеже, его легче прочитать TTS, и он называет то, что зритель уже увидел («to» = вот это). Фраза закрывает кадр A, пока балка лежит под поверхностью (≈ 3,6–5,5 с). Без неё v1 короче 4 с, и v2 со словом «widać» начался бы до макро торца.
3. **v2, предложение 1: «Końce belki to otwarte końce włókien.» → «Na czole belki widać otwarte końce włókien.»**
   - Убран повтор «końce… końce» в одной фразе.
   - Термин «czoło» введён один раз, как советует dossier §4 («końce belki» для понятности + один раз «czoła» как термин). Слово «końcami» уже прозвучало в v1, а «czoło» стоит над макро торца, поэтому связь видна.
   - «Widać» привязывает фразу к макро (кольца и поры на торце, `script.md` кадр B). Так объясняют другу, показывая пальцем, а не диктуют определение. **Условие:** поры на рендере должны читаться. Если не читаются, взять резерв из dossier §7: «Czoło belki to otwarte końce włókien.»
4. **v2, предложение 2: «Właśnie przez nie drewno chłonie wodę najszybciej.» → «Tędy drewno chłonie wodę najszybciej.»**
   - На слух «przez nie drewno» можно разобрать как «nie drewno» (отрицание). «Tędy» («вот здесь, этим путём») такой двусмысленности не даёт и снова указывает на экран.
   - Начальное «Wł» [vw] — кластер, который TTS может проглотить («łaśnie»). «Tędy» начинается легко.
   - «Najszybciej» оставлено как есть, ударное слово в конце. Подтверждение: USDA FPL GTR-215 («ends… absorb water much more rapidly than the sides»), GTR-282 гл. 16, Lebow & White. Без «niż boki», без кратностей, без «tylko». «Chłonie wodę» — термин голоса из dossier §4. Фраза совпадает с визуалом: на торце блеск гаснет быстрее, чем на боковой грани.
5. **v3 оставлен: «Tak impregnujemy drewno RIVON.»** Это разрешённый факт компании, ключевое слово RIVON стоит в конце. «Tak» отсылает ко всему показанному способу. Связка «Dlatego…» сознательно **не** добавлена: «поэтому мы и окунаем» прозвучало бы так, будто другие методы торцы не закрывают. Это скрытое сравнение с напорной пропиткой, его запрещает dossier §5 п. 3. В TTS-тексте бренд пишется «Riwon» (см. §4).
6. **Логика трёх блоков:** действие (вся балка в ванне, с торцами, это и есть impregnacja zanurzeniowa) → почему это важно (на торце открытые волокна, через них вода входит быстрее всего) → вывод (так мы импрегнируем дерево RIVON). Ударные концы фраз: «końcami» → «zanurzeniowa» → «włókien» → «najszybciej» → «RIVON».
7. **Проверка запретов:** нет цифр, глубин, времени ванны, пород, размеров, гарантий. Нет «lepsza», «głębiej», «na wskroś», «nasyca / dokładnie nasyca», «pełna ochrona», «nie zgnije». Напорная пропитка нигде не упоминается. Утверждение о торцах — только о покрытии и о том, что торец быстрее всего впитывает воду (§7 п. 1–2). Совет про «świeże cięcie» не взят, он ждёт ответа владельца на §6.2.
8. **Открытое (не блокирует голос):** вопрос dossier §6.1 (режут ли балку RIVON в размер до ванны) остаётся у владельца. Голос не добавляет утверждений сверх сценария v1 и рамки руководства из CLAUDE.md. В постах нет явного «każda belka RIVON razem z końcami».

### Терминология (сверка с dossier §4)
| Понятие | В голосе | Вердикт |
|---|---|---|
| impregnacja zanurzeniowa | «To impregnacja zanurzeniowa.» (им. п.) | ✓ основной термин; «kąpielowa» не используется |
| kąpiel | «idzie do kąpieli» | ✓ естественный образ (Cofta, Impra, e-budownictwo) |
| końce / czoło | «razem z końcami» (v1), один раз «na czole belki» (v2) | ✓ как рекомендует §4; «przekrój poprzeczny» не используется |
| chłonie wodę | «drewno chłonie wodę najszybciej» | ✓ разговорно и точно (ARTMA, NJORD, Drewbal) |
| otwarte końce włókien | v2 | ✓ образ из §1 / §7 п. 2 |

### Правило блоков и v3
`rivon_voice.json` требует 4–6 с на блок и пишет «never single isolated sentences». v3 из сценария — одна фраза ≈ 2 с, это короткая финальная подпись перед логотипом. Текст я не удлинял: любое второе предложение либо выводит голос за логотип (f465), либо добавляет утверждение о RIVON сверх рамки. Решение для записи:
- **Основной путь:** синтезировать v3 отдельно (3 seed) и проверить на слух, что интонация завершённая и падающая, без «подвешенного» конца.
- **Резерв, если одиночная фраза звучит оторванно:** синтезировать несущий вызов из двух предложений «Tędy drewno chłonie wodę najszybciej. Tak impregnujemy drewno Riwon.» (≈ 4,5 с, правило соблюдено) и вырезать из него только второе предложение по паузе. v2 берётся из основного вызова.

## §2. Финальный текст

| блок | # | PL — субтитры | PL — для TTS | слов / слогов | RU |
|---|---|---|---|---|---|
| v1 | 1 | Cała belka idzie do kąpieli, razem z końcami. | Cała belka idzie do kąpieli, razem z końcami. | 8 / 15 | Вся балка идёт в ванну — вместе с торцами. |
| v1 | 2 | To impregnacja zanurzeniowa. | To impregnacja zanurzeniowa. | 3 / 10 | Это импрегнация погружением. |
| v2 | 3 | Na czole belki widać otwarte końce włókien. | Na czole belki widać otwarte końce włókien. | 7 / 14 | На торце балки видны открытые концы волокон. |
| v2 | 4 | Tędy drewno chłonie wodę najszybciej. | Tędy drewno chłonie wodę najszybciej. | 5 / 11 | Именно здесь дерево быстрее всего впитывает воду. |
| v3 | 5 | Tak impregnujemy drewno RIVON. | Tak impregnujemy drewno Riwon. | 4 / 10 | Так мы импрегнируем дерево RIVON. |

Всего 27 слов, 60 слогов (подсчёт Python, «i» перед гласной неслоговое). Цифр, сокращений и латиницы в TTS-тексте нет. Единственное отличие TTS от субтитров: «Riwon» вместо «RIVON».

### Задания синтеза (метод v3, без стилевых префиксов)
```json
[
  {"id": "v1", "text": "Cała belka idzie do kąpieli, razem z końcami. To impregnacja zanurzeniowa."},
  {"id": "v2", "text": "Na czole belki widać otwarte końce włókien. Tędy drewno chłonie wodę najszybciej."},
  {"id": "v3", "text": "Tak impregnujemy drewno Riwon."},
  {"id": "v3_carrier_reserve", "text": "Tędy drewno chłonie wodę najszybciej. Tak impregnujemy drewno Riwon.", "use": "только второе предложение"}
]
```

### Длительность и место в монтаже (оценка)
| блок | слов | слогов | при 145 сл/мин | при 4,8 слог/с + пауза | окно | старт → конец |
|---|---|---|---|---|---|---|
| v1 | 11 | 25 | 4,6 с | 5,5 с | A, 0,3–5,67 | 0,30 → 4,9…5,8 |
| v2 | 12 | 25 | 5,0 с | 5,5 с | B, 5,67–12,67 | ≈ 6,0 → 11,0…11,5 |
| v3 | 4 | 10 | 1,7 с | 2,1 с | C, с 12,67 | см. ниже → конец ≤ 14,5 |

- v1 и v2 укладываются в 4–6 с.
- Если v1 выходит длиннее 5,7 с, склейку A→B сдвинуть до f175–180. Текст не меняется.
- **v3 и склейка B→C.** v2 заканчивается ≈ 11,0–11,5 с. При паузе 0,30–0,38 с (`assembly`) v3 начался бы ещё на макро. Рекомендация монтажу: перенести склейку B→C на ≈ f355–365 (11,8–12,2 с), чтобы v3 звучал на отъезде. Альтернатива: оставить f380 и пустить v3 на склейку с паузой ≈ 1 с. Это нарушает правило 0,4 с, но в READY такие паузы уже есть (RVN-0005: 0,55–0,66 с). После v3 до логотипа (15,5 с) остаётся ≥ 1 с тишины.
- Синхрон: «razem z końcami» ≈ 2,3–3,2 с (торец уходит под воду); «zanurzeniowa» ≈ 4,8–5,5 с (балка под поверхностью); «na czole belki widać» ≈ 6,0–7,6 с (торец выходит из жидкости); «najszybciej» ≈ 10,6–11,4 с (блеск гаснет на торце). Окончательные тайминги считать по пословной разметке Whisper выбранного дубля.

## §3. Субтитры (≤ 2 строк × ≤ 32 знаков)
Склейка карточек дословно совпадает с текстом голоса (в субтитрах «RIVON»), проверено Python. Однобуквенные слова («z») стоят только внутри строки. Разбивка идёт по синтаксису: группа подлежащего | сказуемое, без разрыва «chłonie wodę».

| карточка | блок | строка 1 (знаков) | строка 2 (знаков) | ≈ время, с |
|---|---|---|---|---|
| 1 | v1 | Cała belka idzie do kąpieli, (28) | razem z końcami. (16) | 0,30–3,40 |
| 2 | v1 | To impregnacja zanurzeniowa. (28) | — | 3,55–5,65 |
| 3 | v2 | Na czole belki widać (20) | otwarte końce włókien. (22) | 6,00–8,80 |
| 4 | v2 | Tędy drewno (11) | chłonie wodę najszybciej. (25) | 8,95–11,40 |
| 5 | v3 | Tak impregnujemy drewno RIVON. (30) | — | на v3, снять до логотипа |

- Карточку 2 снять до склейки A→B: субтитр с термином не должен «переехать» на макро.
- Карточки 3–4 идут над макро торца. Торец не должен попадать в зону субтитров, проверить на превью.

## §4. Риски произношения (проверить по транскрипту Whisper и на слух)
- **«RIVON» → TTS-текст «Riwon» [ˈrivɔn], ударение на «RI».** Нужна ли фонетическая запись: **да, рекомендую.** В голосах серии бренд ещё не звучал: в `voice_jobs` его нет. Заглавными «RIVON» модель может прочитать по буквам или по-английски («RAI-von»). «Riwon» по польской орфографии даёт однозначное [ri-wɔn]. Если на «Riwon» модель ставит ударение на второй слог, попробовать «Rivon» (с заглавной, не капсом). В транскрипте «Riwon / Rivon / RIVON» считать совпадением. «Rywon» (с [ɨ]) и «Rewon» — проверить на слух, при явном [ɨ] взять другой seed.
- **«impregnujemy»** [imprɛɡnuˈjɛmɨ]. Главная ошибка — «impregnujmy» (повелительное «давайте импрегнировать»): это смысловая ошибка, такой seed не брать. «Impregnujem» с проглоченным концом тоже не брать.
- **«chłonie»** [ˈxwɔɲɛ]. Если звучит или пишется как «płonie» («горит») или «słonie», это реальная ошибка. Уверенность ≥ 0,8.
- **«czole»** [ˈt͡ʂɔlɛ]. Ошибки: «czele», «szole», «czoło» в им. п. Ключевой термин, проверить на слух.
- **«Tędy»** [ˈtɛndɨ] в начале фразы. Ошибки: «Kiedy», «Tady», пауза после слова. «Tendy» в транскрипте — омофон, не ошибка. Резерв, если модель стабильно спотыкается: «To tędy drewno chłonie wodę najszybciej.» (+1 слог; карточка 4: «To tędy drewno» / «chłonie wodę najszybciej.»).
- **«kąpieli»** [kɔmˈpjɛli]: ą перед p звучит как [ɔm]. Ошибки: «kopieli», «kąpiel». «Do kąpieli» не должно превратиться в «do kopii».
- **«razem z końcami»** [ˈrazɛm s kɔɲˈt͡sami]: z оглушается в [s] перед k. Whisper может пропустить «z», это не ошибка, если предлог слышен. «Kończami» и «końcem» — ошибки.
- **«impregnacja zanurzeniowa»** — два длинных слова подряд, ударения impregNAcja, zanurzeNIOwa. Ошибки: «zanurzeniowo», «impregnacji», выпавший слог «-rze-». «Zanużeniowa» — омофон.
- **«włókien»** [ˈvwukʲɛn] — не «włókna», не «łokien». **«otwarte»** — не «otwarta».
- **«widać otwarte»** — без паузы между словами. **«wodę»** — денализация -ę допустима (`known_issues`).
- **«Cała belka idzie»** — «idzie» [ˈid͡ʑɛ], 2 слога, не «idzię». Начало фразы на «C» и «To / Na / Tak» мягкое, тяжёлых кластеров в начале фраз нет.

## §5. Тексты поста (PL)
Факты только из dossier: покрытие всей поверхности, включая торцы (§2, §7 п. 1, 4); торцы — открытые концы волокон, через них дерево быстрее всего впитывает воду (§1, §7 п. 2); «Nasze drewno jest impregnowane zanurzeniowo» (факт RIVON). Цифры только в метке «3D». Обращение: IG и TikTok безличные, FB и YT — на «wy» (обязательная фраза «Możecie…»). «Ty» нигде нет.

**Заголовок (≤ 40):**
```
Cała belka, razem z końcami
```
(27 знаков)

**Instagram (Reels):**
```
Tak wygląda impregnacja zanurzeniowa. Cała belka trafia do kąpieli, razem z końcami. Preparat obejmuje każdą powierzchnię, także czoła. A to właśnie przez czoła drewno chłonie wodę najszybciej. Nasze drewno jest impregnowane zanurzeniowo.

Film to wizualizacja 3D. Głos: AI.

#pergola #impregnacjadrewna #impregnacjazanurzeniowa #ochronadrewna #drewnokonstrukcyjne #RIVON
```
(5 предложений. Начало «Tak wygląda» в первых строках серии не встречалось.)

**Facebook (Reels):**
```
Na filmie belka schodzi do kąpieli w całości, razem z końcami. Na tym polega impregnacja zanurzeniowa: preparat obejmuje każdą powierzchnię belki, także czoła. A czoła to otwarte końce włókien, przez które drewno chłonie wodę najszybciej. Nasze drewno jest impregnowane zanurzeniowo.

Możecie zamówić same łączniki, łączniki z naszym drewnem albo całość z montażem.
Film to wizualizacja 3D. Głos: AI.

#impregnacjazanurzeniowa #ochronadrewna #RIVON
```

**TikTok:**
```
Cała belka w kąpieli, razem z końcami, bo właśnie przez końce drewno chłonie wodę najszybciej. Tak impregnujemy drewno RIVON. Film to wizualizacja 3D. Głos: AI. #pergola #impregnacjazanurzeniowa #RIVON
```

**YouTube Shorts**
Tytuł (53 знака):
```
Impregnacja zanurzeniowa: cała belka, razem z końcami
```
Opis:
```
Belka schodzi do kąpieli w całości, a potem kamera pokazuje z bliska jej mokre czoło. Przy impregnacji zanurzeniowej preparat obejmuje każdą powierzchnię, także czoła, czyli otwarte końce włókien, przez które drewno chłonie wodę najszybciej. Nasze drewno jest impregnowane zanurzeniowo.

Film to wizualizacja 3D. Głos: AI.

#impregnacjazanurzeniowa #ochronadrewna #RIVON
```
(По желанию, по образцу серии, перед хэштегами можно добавить подпись «RIVON – łączniki konstrukcyjne do drewna.».)

**Хэштеги (полный набор, 6):** `#pergola #impregnacjadrewna #impregnacjazanurzeniowa #ochronadrewna #drewnokonstrukcyjne #RIVON`

### Заметки к постам
- «Preparat obejmuje każdą powierzchnię, także czoła» — dossier §2 «Можно сказать» (Bochemit «zwilżenie całej powierzchni… ze wszystkich stron», Impra, Murator).
- «przez czoła drewno chłonie wodę najszybciej», «otwarte końce włókien» — §1, §7 п. 2 (USDA FPL GTR-215, GTR-282 гл. 16, Lebow & White, Encyklopedia Leśna).
- «bo» в TikTok объясняет, почему важны торцы. Это не довод «поэтому наш метод лучше». Сравнения методов нет нигде, напорная пропитка не упоминается.
- Слова о кадре («schodzi do kąpieli», «z bliska jej mokre czoło») сверить с финальным рендером. Если макро торца уберут, удалить вторую часть первой фразы YT.
- Для владельца: в постах нет ответа на вопросы «как глубоко», «сколько держать в ванне», «какая порода», «а напорная?». Если спросят в комментариях, отвечает владелец, без сравнений с ciśnieniową. Метку ИИ на площадках включить, как в серии.


**Правка 26.12 (полноразмерный f300):** поры на торце в рендере не различимы → вместо «Na czole belki widać otwarte końce włókien.» — резерв Polish Editor/досье «Czoło belki to otwarte końce włókien.» (дубль v2b_s3, WER 0, cos 0,909). Смысл и факты те же.
