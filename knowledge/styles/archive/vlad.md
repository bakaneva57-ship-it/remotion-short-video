# Архив: стиль «как Влад» / Ультра-монтаж A (объёмный iPhone 5S, слова за человеком)
Архивирован 17.11.2026. Статус на 29.10: проба, проект на паузе. Источники: `projects/vlad/README.md`, `knowledge/formats/ultra-montage/{README,rules,pitfalls,tests-log}.md`, `knowledge/sessions/2026-10-29-vlad-v3.md`, память `vlad-v3-state.md`. Связанные: ультра как @gp__multimedia (оформление отклонено), `knowledge/styles/yudzhisi-ultra.md`.

## Суть
Реальный человек + моушен: огромное слово стоит в сцене за человеком (частично закрыт им), малые слова вылетают по одному у груди в ритме речи; вставки — в объёмном iPhone 5S с тапом; whip-склейки. Первая версия (подписи поверх, стеклянные карточки) отклонена.

## Конвейер (шаги в `knowledge/formats/ultra-montage/README.md`)
Исходник в `inbox/<имя>.MOV` → ffmpeg 1080×1920 30 к/с H.264 (HEVC не годится) → слова `scripts/gigaam_transcribe.py` → маска человека `scripts/make_matte.py` (RVM, `models/rvm_mobilenetv3_fp32.onnx`, GPL-3.0) → человек на прозрачном (alphamerge) → трекинг плоскости `scripts/track_plane.py --similarity --cuts` → цвет текста по фону `scripts/pick_text_colors.py` → `src/ultra/vlad/contrast.json` → голос `models/voice-chain-outdoor.txt` / `voice-chain.txt` → звуки `public/assets/sfx/` (riser, bass-drop, counter-ticks, text-whoosh, glass-pop, click, switch), иконки `public/assets/ultra/icons/`.

## Код
`engine/remotion/src/ultra/`: `UltraReel`, `PlaneText`, `UltraOccluder`, `UltraCamera`, `UltraCards`, `UltraTypography`, `fonts.ts`, `timing.ts`; `ultra/vlad/{VladV3,VladFinal,VladReel,PhoneVariants}.tsx`, `contrast.json`; `ultra/walk/`. Композиции `Ultra-Vlad`, `Ultra-Walk`, `Ultra-PlaneTest`, `Ultra-Montage`. Скрипты `make_vlad_cut.py`. Её правки Влад: повторы = последняя версия, вырезать «э-э»/паузы, подписи не летят, ЕБШ/Threads, разнообразие вставок; не трогать файлы `vlad1*`.

## Ассеты
`public/vlad-ultra/` (136 КБ: json) остаётся; `public/vlad1*`, `walk*`, `ultra-*` (mp4/webm/json) — маски и пробы, пересоздаются шагами выше. Исходники и вставки: `~/Movies/Ролики/ВЛАД`, готовое `~/Movies/Ролики/ultra-vlad-v3.mp4`.
