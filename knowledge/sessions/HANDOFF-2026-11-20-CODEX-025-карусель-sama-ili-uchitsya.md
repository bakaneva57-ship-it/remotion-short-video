# Codex 025 · Карусель 18 «Что можно сделать самой, а чему нужно учиться»

## К чему пришли

- Сверены локальный разбор № 2 в `knowledge/me/old-reels.md`, первичный ролик № 2 и дословная расшифровка № 22. № 2 даёт исходный вопрос, простую анимацию и работу над нужным движением. № 22 уточняет на двух примерах, как видны скачки консистентности, слабый хук и продуманный монтаж. Суммы из примеров опущены.
- Собраны пять текстовых HTML-слайдов на компонентах раскладки № 05. На каждом 2–4 предложения. Текст HTML совпадает с каркасом, дословные фрагменты сверены с файлами источников. Для № 2 сохранена локальная машинная расшифровка с таймкодами и пометкой о сверке на слух.
- **Нужно больше ✓ фото.** Среди пяти ✓ в `knowledge/photo-pick.json` нет файлов из `projects/dadaria-reels/media/photo-pool/export-1119/jpg`. Четыре имени уже встречаются в `used-photos.txt`. `photo_check.py` дал 0 фото и 0 блокеров на текстовом HTML. Сборка с фото остаётся открытой.
- `python3 tools/check.py` прошла с 0 нарушений и 6 предупреждениями по другим материалам Студии.
- PNG, визуальный QA, независимая рецензия и допуск в Студии остаются за Claude. ACK Claude по № 18 пока отсутствует.

## Файлы

- [Паспорт](../../projects/dadaria-reels/carousels/18-sama-ili-uchitsya/PASSPORT.md), [каркас с цитатами](../../projects/dadaria-reels/carousels/18-sama-ili-uchitsya/story-frame.md), [расшифровка № 2](../../projects/dadaria-reels/carousels/18-sama-ili-uchitsya/transcript-02.md).
- [Сборка](../../projects/dadaria-reels/carousels/18-sama-ili-uchitsya/src/build.py), [HTML](../../projects/dadaria-reels/carousels/18-sama-ili-uchitsya/html/), [структура](../../projects/dadaria-reels/carousels/18-sama-ili-uchitsya/structure.json), [отчёт проверки фото](../../projects/dadaria-reels/carousels/18-sama-ili-uchitsya/qa/photos.json).

## Открыто для Claude

1. Прослушать фрагменты № 2, которые цитируются на слайдах 01–03.
2. После появления пяти ✓ фото Даши без посторонних в указанном экспорте сверить их с `used-photos.txt`, внести в `PHOTOS`, собрать HTML и повторить `photo_check.py` до 0 блокеров.
3. Собрать PNG, провести визуальный QA и независимую рецензию, затем проверить допуск в Студии.
