# Архив: стиль «ЭТОТ» (пастор, бежевый фон, красная узкая подпись)
Архивирован 17.11.2026. Исходная карточка: `knowledge/styles/etot-panfil.md`. ВАЖНО: код `EtotClip.tsx` и `tools/etot_build.py` — общий движок нарезок, на нём же собираются девчачьи/ультра-ролики; код НЕ архивируется, только стиль-оформление.

## Реф
`~/Desktop/ЭТОТ.MP4` (копия `projects/dadaria-reels/media/этот-реф/ЭТОТ.MP4`), 126 с, 720×1280, разобран 9.11 кадрами 0,5 к/с. Проповеди пастора как нарезки (YouTube-ID в именах папок public/etot).

## Параметры
- Лицо по центру; перебивки на бумажно-бежевый фон с зерном или тёмно-синий (3D-вставки).
- Подпись двухстрочная: мелкая строка (Montserrat/Inter Medium, чёрная ~30–40 px, первые 2 слова фразы) + крупная ниже: очень узкий жирный гротеск строчными, красный `#8B1A1F` + тонкий светлый контур (Sofia Sans Extra Condensed ExtraBold; запасные Fira Sans Extra Condensed Bold, Oswald). Antonio/Anton/Barlow Condensed/Bebas Neue не годятся: нет кириллицы. Акцент капсом реже.
- Иллюстрации: красные линии от руки, вырезанные фото с белой обводкой, полароид, 3D-иконки; окно с лицом в белой рамке вместе с иллюстрацией. Не повторять: чужой ник, иконку Instagram, чужие лица.
- Перечисления «во-первых…» / серия «А, Б и В» → список: красный кружок с цифрой, текущий пункт крупно красным, прошлые мелко белым (`detect_lists`, `ListBlock`).
- Вставки Kling на весь экран по смыслу фразы; между вставками встык, фейд 4 кадра только база↔вставка; база < 1,5 с не бывает (`schedule_inserts`, min_gap 1.5, min_base 2.0).
- Бог/Господь/Христос с заглавной (правило пастора 13.11, функция `sacred`); словарь `FIX` в etot_build.
- Параметры `DEFAULTS` в `tools/etot_build.py` (`small_size 40, big_scale 0.8, red_share 0.25, max_words 3`), правятся в Студии «Нарезка» (`montage.json` в `projects/dadaria-reels/media/clip-inserts/<источник>/<№>/`).

## Код
`engine/remotion/src/etot/EtotClip.tsx`, `UltraCaptions.tsx`, `plan04.json`; `tools/etot_build.py <источник> <№> <от_с> <до_с> [--plan-only]`, `tools/clip_edl.py`, `clip_batch.py`, `clip_extend.py`, `final_render.py`, `uniq_variants.py` (версии для платформ), `heat_guard.py`. Слова: GigaAM. Стыки/пауз правила: `knowledge/rules/`.

## Ассеты `engine/remotion/public/etot/` (1,7 ГБ, в Корзину) и откуда взять
Подпапки `<id>-NN/base.mp4`: база нарезки (слайд сверху + спикер, без пауз), создаётся автоматически `etot_build.py` из исходника, id = YouTube-ID источника (`P5ZE89AvV8w` 16 нарезок, `ciep3QN-sk` 11, `dmqlbk4awmg` 14) либо метка (`ochki-danang`, `tfwife`, `tf-ref3-boardgames`, `tf-ultra-photos`, `ultra-lenta`, `yes-park`). Также `base04.mp4`, `i1–i4.mp4` (пробные вставки), `cover-p5ze89avv8w.png`. Перекачать источник: yt-dlp по ID (`https://youtu.be/<id>`), нарезать `etot_build.py`. Вставки (Kling) и планы нарезок лежат в `projects/dadaria-reels/media/clip-inserts/`. Чистовики готовых роликов: `~/Movies/Ролики/ЧЕРНОВИКИ/нарезка/` и ЧИСТОВЫЕ.
