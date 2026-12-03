# Архив: стиль «как Тенфолд Марк» (@tenfoldmarc), серия tf-* и «Подкастный»
Архивирован 17.11.2026. Тенфолд отложен ещё 11.11 («не подходит… пусть будет»). Полная спецификация по слоям: `knowledge/styles/tenfold.md`; разбор неудачи: `knowledge/research/2026-11-11-почему-не-вышел-тенфолд.md`; слои правил: `knowledge/architecture/rules-layers-v0.1.md`. Тенфолд — стиль, не подкасты.

## Параметры (замеры рефа 78 с, 1080×1920)
- Подпись: Inter Tight 800 (аналог SF Pro Display Bold–Heavy), строчные, трекинг ≈ −0,05 em, белый `#FDFBFB` + мягкая тень; строка ≈ 81 px (кегль ≈ 88); 1–3 слова, держится ≈ 1,0 с; по центру, ≈ 68 % высоты.
- Появление: место под фразу считается заранее, слова встают по одному синхронно с голосом из размытия (blur 8 → 0, масштаб 0,9 → 1, 3–4 кадра). Уход мгновенный.
- Акцент: ≈ 20 % фраз, жёлтый `#F6E47E`, высота ≈ 120 px (хук/финал до 200).
- Окна: белое окно macOS (3 кружка, скругление 18 px, ширина 82 %), сверху или внизу у груди; рост 0,92 → 1 за 6–8 кадров; держится 6–17 с; подписи под/над окном.
- Ник: значок Instagram + @TENFOLDMARC ≈ 22 px, переезжает от окна; у нас `@DADARIA_AI` (но чужой ник показывать нельзя).
- Хук 0–3 с: жёлтый заголовок + две карточки-телефона; финал ~7 с: комментарий-слово, затемнение 70 %, логотип.
- Перенос на неё: окна внизу, подписи над окном, окна — интерфейсы кодом.

## «Подкастный» (принят 11.11) и Русу-вариант
«Лайфхак Opus — Подкастный» (`opus-lifehack`) принят её словами: «в будущих роликах текст чуть пониже и динамичнее музыку»; у ролика продающее описание (воронка → Telegram). Композиции: `src/tenfold/OpusLifehack.tsx`, `opus-lifehack.json`, `opus-lifehack.overrides.json`, `Blog15k.tsx`, `blog-15k.json`.

## Код
`engine/remotion/src/tenfold/`: движок `TenfoldTalk.tsx`, `inserts.tsx`, `registry.ts` (композиции `Tenfold-tf-*`), планы `tf-{wife,boardgames,tokens,results,skills,feed,trends,scripts,advice,week}.json`; генераторы `scripts/plans/tf-*.py` + `tenfold_lib.py`; конвейер `scripts/tenfold_prep.sh <список>` (подготовка: слова GigaAM, грейд, вырез), `tenfold_join.py` (склейка клипов), `tenfold_queue.sh`, `tenfold_finish.sh`; читалка слоёв `engine/factory/layers.py`.

## Ассеты `engine/remotion/public/tf-*` (всего ~1,7 ГБ, перенос в Корзину) и откуда взять
Во всех: `*-cut.mp4`, `-cut2`, `-grade`, `-graded-cut`, `-final` (промежуточные ffmpeg), `-words/-cut-words/-tight/-segments/-faces.json`, `prep.log` — всё воспроизводится командой `scripts/tenfold_prep.sh` из исходника. Исходники (хранятся в `projects/dadaria-reels/media/`):
- `tf-wife`: IMG_9642.MOV (120 с) в `media/2026-11-05-исходники/кровать/` («У меня все качества идеальной жены»)
- `tf-results`: IMG_9631.MOV (80 с) в `media/2026-11-05-исходники/дверь-чашка/`
- `tf-skills`: IMG_9629.MOV (15 с) там же
- `tf-boardgames`: IMG_9705.MOV (55 с) в `media/2026-11-06-новое/` (настолки в Дананге)
- `tf-tokens`: IMG_9714–9716 и 9719.MOV, склейка `inbox/tf-tokens/tokens.MOV` через `tenfold_join.py` (`media/2026-11-06-новое/`)
Паспорта роликов: `projects/dadaria-reels/videos/tf-*/PASSPORT.md`. Рефы: `library/refs/ЛУЧШИЙ МОНТАЖ/` (2c0ddc94….MP4 разговорный 78 с; 464748b5…, 0918939… — списки «video effects claude can create»).
Её отметки 11.11: удалены tf-skills, tf-results, tenfold-test; перемонтировать tf-trends, tf-scripts, tf-advice; берём opus-lifehack, blog-15k, tf-feed.
