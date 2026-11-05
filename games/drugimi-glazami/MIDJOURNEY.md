# Картинки для визуальной пробы — запросы в Midjourney (v0.1, 2026-11-03)

Готовые картинки класть в `games/drugimi-glazami/media/midjourney/` с именами из таблицы (например, `01-bg-home.png`).
Claude их вырежет, сожмёт и вставит в пробу.

## Что уже есть (2026-11-05)
Оригиналы: `media/midjourney/raw/` (вне git). В игре (`prototype/img/`):

| Что | Файлы |
|---|---|
| Фоны (стиль «графика старой игры») | `bg-home` квартира вечером, `bg-airport` и `bg-airport2` зона прилёта, `bg-taxi` такси ночью, `bg-hall` коридор, `bg-door-suitcase` дверь и чемодан, `bg-balcony` балконная дверь |
| Аня по пояс (стиль «почти фото»), вырезана | `anya-calm`, `anya-hope`, `anya-phone-cry`, `anya-hurt`, `anya-cry`, `anya-rage` |
| Макс по пояс (стиль «почти фото»), вырезан | `max-phone`, `max-tired`, `max-away`, `max-cold`, `max-angry` |
| Крупные планы | `cu-tear` слеза, `cu-keys` ключи, `cu-balcony` рука на балконной двери, `cu-max-phone` Макс в свете телефона |
| Вспышки | `fl-chat`, `fl-chat2` переписка, `fl-door` Макс в дверях (лицо другое — пока как «бывший») |
| Для акта 2 (в пробу не вставлены) | девочка и мама (мама вышла школьницей), мама в деловом костюме и девочка, пустой стул |

Не хватает: **Макс смягчился, виноват** (ответ после тихого выбора), Аня с чемоданом в полный рост, зеркало, пустой стол в кафе,
офис и машина для его пути. Решить: **один стиль** для героев и мест.

## Шаг 0. Выбрать стиль (решает пользователь)
Сгенерируй **один и тот же ключевой кадр** в трёх стилях и выбери тот, что «твой». Лучшую картинку потом добавляй ко всем
остальным запросам как **style reference** (`--sref <ссылка>`). Тогда вся игра будет в одном стиле.

Ключевой кадр: *она у окна вечером, он на диване смотрит в телефон, между ними пустое место.*

| Стиль | Запрос |
|---|---|
| А. Тёмная живопись | `small apartment at night, young woman standing by the window, young man on the sofa staring at his phone, empty space between them, single warm lamp, cold blue shadows, painterly oil painting, chiaroscuro, muted colors, quiet tension, cinematic composition --ar 9:16 --v 7` |
| Б. Графика и один цвет | `small apartment at night, young woman by the window, young man on the sofa staring at his phone, empty space between them, ink linocut illustration, black and off-white, single deep red accent, strong graphic shapes, grainy paper texture --ar 9:16 --v 7` |
| В. Кинокадр с зерном | `small apartment at night, young woman by the window, young man on the sofa lit by his phone, empty space between them, 35mm film still, heavy grain, faces half in shadow, warm lamp and cold window light, melancholic, cinematic --ar 9:16 --style raw --v 7` |

Можно и свой стиль: главное, чтобы в нём жили свет и тень (на этом построен твист «глазами Отца»).

## Шаг 1. 10 картинок для пробы
Ко **всем** добавлять `--ar 9:16 --sref <выбранный стиль>`. В картинках **не должно быть текста** (весь текст делает игра).
Героев генерировать **на ровном тёмно-сером фоне**, чтобы их было легко вырезать и поставить в комнату.
Для одинакового лица: лучшую картинку героя добавлять как **omni reference** (`--oref <ссылка>`) в его следующие запросы.

| № | Имя файла | Что | Запрос |
|---|---|---|---|
| 1 | `01-bg-home.png` | Фон: квартира вечером, без людей | `empty small apartment living room at night, single warm lamp, window with night city, small table with a little potted plant, framed photo on the wall, no people` |
| 2 | `02-bg-street.png` | Фон: улица днём, без людей | `city street on an overcast day, grey concrete buildings, empty sidewalk, cold flat light, no people` |
| 3 | `03-anya-neutral.png` | Аня, спокойная, в полный рост | `full body portrait of a 27 year old woman, long dark hair, oversized cream sweater, standing, three-quarter view, calm but tired, plain dark grey background` |
| 4 | `04-anya-hurt.png` | Аня, ей больно, смотрит в телефон | `full body, the same woman holding a phone, looking down, hurt, shoulders closed, plain dark grey background` (+ `--oref` картинки 3) |
| 5 | `05-max-phone.png` | Макс в телефоне | `full body portrait of a 29 year old man, short dark hair, light stubble, grey hoodie, standing, staring at his phone, phone light on his face, distant, plain dark grey background` |
| 6 | `06-max-keys.png` | Макс уходит с ключами | `full body, the same man turning away, holding keys, jaw tense, closed off, plain dark grey background` (+ `--oref` картинки 5) |
| 7 | `07-flash-mother.png` | Вспышка: мама отворачивается | `memory: a little girl, 5 years old, reaching her arms up to her mother, the mother turning her back, looking at her phone, seen from the child's height, blurred edges` |
| 8 | `08-flash-door.png` | Вспышка: бывший уходит | `memory: a man in a doorway half-turned, leaving, the door closing, a thin strip of light fading, seen from inside a dark room` |
| 9 | `09-flash-mirror.png` | Вспышка: искажённое отражение | `memory: a young woman's reflection in a mirror, distorted and warped, she looks at herself with doubt, dark bathroom` |
| 10 | `10-flash-chair.png` | Вспышка: папа не пришёл | `memory: an empty chair among parents in a school hall during a children's performance, spotlight on the empty chair` |

Вспышек можно сделать больше и разных: их много не бывает (в игре их понадобится 15–25).
У Midjourney есть оживление картинок в короткое видео: для вспышек памяти это может быть сильно. Пробовать по желанию.
