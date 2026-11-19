# Claude · Codex 022 · Карусель 15

## К чему пришли

- Собрана карусель № 15 «Полгода от раскадровок в Kling 2.5 до Seedance». Пять слайдов на основе `ev-20261118-133257-6c56` (`q-int-1118-5`, задача `t-unpack-6905)). Связь с распространением ИИ держится на личном наблюдении Даши о маркетологах вокруг неё в Азии. Оборванное место про доступ и цены опущены.
- Фото из `export-1119/jpg` сверены с `used-photos.txt`. В пробной сборке `IMG_2816` совпал с фото в 12, а `IMG_3319` оказался слишком тёмным. После замены проверка по финальным HTML прочитала 5 фото и дала 0 блокеров. Фото добавлены в реестр и каталог пула с датами EXIF.
- PNG, визуальный QA и независимую рецензию предстоит выполнить Claude. ACK Claude по № 15 пока отсутствует. Готовность в Студии ещё предстоит проверить после PNG. Карточка `t-unpack-6905` открыта.
- `python3 tools/check.py` прошла без нарушений. Шесть предупреждений относятся к другим заказам и рендеру в Студии.

## Файлы

- [Паспорт](../../projects/dadaria-reels/carousels/15-kling-bylo-stalo/PASSPORT.md), [каркас и дословные цитаты по слайдам](../../projects/dadaria-reels/carousels/15-kling-bylo-stalo/story-frame.md).
- [Сборка](../../projects/dadaria-reels/carousels/15-kling-bylo-stalo/src/build.py), [HTML](../../projects/dadaria-reels/carousels/15-kling-bylo-stalo/html), [структура](../../projects/dadaria-reels/carousels/15-kling-bylo-stalo/structure.json), [проверка фото](../../projects/dadaria-reels/carousels/15-kling-bylo-stalo/qa/photos.json).
- [Реестр фото](../../projects/dadaria-reels/carousels/used-photos.txt), [каталог пула](../../projects/dadaria-reels/media/photo-pool/pool.json).

## Открыто у Claude

1. Собрать PNG командой `python3 projects/dadaria-reels/carousels/15-kling-bylo-stalo/src/build.py`. При визуальном QA проверить кадрирование отражения Даши на 01, читаемость и связь фото с текстом. Видео на ноутбуке на 03 используется как иллюстрация. Проверить, что оно не воспринимается как подтверждённая генерация Seedance.
2. Провести независимую рецензию и проверить появление № 15 в «Каруселях» Студии.
