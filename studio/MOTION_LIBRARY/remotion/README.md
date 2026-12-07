# RIVON motion library (Remotion)

- `src/EndCards.tsx` — финальное оформление A / B / C (brand_standard.md §6), шрифт Manrope, фирменная кривая.
- `src/Composition.tsx` — первый motion-тест (04.12.2026): стеклянные карточки, чат, чек-лист, таймлайн, кинетическая типографика. Использовать как набор приёмов; оранжевый акцент и обещание «1 weekend» по новому стандарту НЕ использовать.
- Рендер: `npm ci && npx remotion render <Id> out.mp4 --concurrency=1` (при concurrency > 1 headless Chrome на 2 CPU выдаёт «мозаичные» кадры — проверено 04.12).
- Большие ассеты (`public/trojak/*.png` — вращение Trojak из STEP, `public/clips/*.mp4`) не хранятся в git: пересоздаются `SCENES/product_turntable/trojak_spin.py` и нарезкой из релизов weekly-epNNN.
- Лицензия Remotion: см. RESEARCH/licenses_and_stack.md (бесплатно только при условиях Remotion License).
