# Картинки игры — запросы в Midjourney (v0.1 2026-11-03, v0.2 2026-11-05)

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

## Шаг 1. 10 картинок для пробы (✅ сделано 5.11, дальше — «Полный список v0.2» ниже)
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


---

# Полный список v0.2 — все кадры эпизода 1 (2026-11-05)

Задача пользователя: «сейчас мне главное за сегодня сделать все кадры в миджорни тк он истечет скоро». Поэтому список на **всю игру**
(её путь, его путь, детство, примирение), с запасом. Порядок важен: **сначала эталоны**, потом всё остальное с ними.
Готовое класть в «Загрузки» — Claude заберёт сам. 🎬 — оживить в видео ~5 с (мысли, вспышки, детство). Без 🎬 — картинка.

## Как пользоваться
В каждом запросе три метки, их заменить:
- `[СТИЛЬ]` → `--sref <ссылка на картинку выбранного стиля>`. **Один и тот же во всех запросах.**
- `[АНЯ]` → `--oref <ссылка на эталон Ани> --ow 100` (эталон лица; в своей версии Midjourney — то, что держит одно лицо).
- `[МАКС]` → то же с эталоном Макса.
- `[Аня]` / `[Макс]` (строчными) → **текст внешности** из списка ниже: подставить словами прямо в запрос.
Во всех: `--ar 9:16`. Текста в картинках нет (весь текст, телефоны и сообщения рисует игра).
Героев по пояс — **на ровном тёмно-сером фоне** (их вырезаем и ставим крупно, по одному в кадр, как в новеллах на телефоне).

**Внешность (писать одними и теми же словами):**
- Аня: `27-year-old woman, long straight black hair with bangs, pale skin, oversized cream knit sweater`
- Макс: `29-year-old man, short dark brown wavy hair, light stubble, dark charcoal hoodie`
- Бывший (чтобы не путать с Максом): `man with short blond hair, light grey jacket`, чаще со спины
- Мама Ани (2000-е): `woman about 35, brown hair in a bun, grey cardigan`
- Отец Макса: `stern man about 40, short greying hair, dark sweater`; мама Макса: `tired woman about 38, faded house dress`
- Маленькая Аня: `5-year-old girl, black hair with bangs`; маленький Макс: `7-year-old boy, dark brown wavy hair`

## 0. Эталоны (первым делом)
| № | Файл | Запрос |
|---|---|---|
| 0.1 | `ref-anya` | `medium close-up portrait, chest up, [Аня], calm neutral face, looking at camera, soft cinematic light, plain dark grey background --ar 9:16 [СТИЛЬ]` |
| 0.2 | `ref-max` | `medium close-up portrait, chest up, [Макс], calm neutral face, looking at camera, soft cinematic light, plain dark grey background --ar 9:16 [СТИЛЬ]` |

Если стиль «почти фото» — эталоны уже есть: «Аня в кремовом вязаном свитере» и «Мужчина в худи со смартфоном».

## 1. Аня, по пояс, тёмно-серый фон (всё с `[АНЯ]`)
Шаблон: `medium close-up, chest up, [Аня], <эмоция>, plain dark grey background --ar 9:16 [СТИЛЬ] [АНЯ]`

| № | Файл | Эмоция (вставить в шаблон) | Есть? |
|---|---|---|---|
| 1.1 | `anya-calm` | `calm, slightly tired` | ✅ |
| 1.2 | `anya-hope` | `typing on a modern phone, small hopeful smile` | ✅ |
| 1.3 | `anya-phone-cry` | `looking at her phone, eyes full of tears` | ✅ |
| 1.4 | `anya-hurt` | `arms crossed, hurt, looking away` | ✅ |
| 1.5 | `anya-cry` | `crying quietly, hugging herself` | ✅ |
| 1.6 | `anya-rage` | `shouting in anger, hand raised` | ✅ |
| 1.7 | `anya-soft` | `speaking gently and openly, hand on her chest, vulnerable` | |
| 1.8 | `anya-scared` | `frightened, eyes wide, holding her breath` | |
| 1.9 | `anya-cold` | `cold and proud, chin up, turned half away` | |
| 1.10 | `anya-numb` | `empty, numb, staring into nothing` | |
| 1.11 | `anya-smile` | `warm genuine smile, eyes shining` | |
| 1.12 | `anya-relief` | `relieved, a tear and a smile at the same time` | |
| 1.13 | `anya-listen` | `listening carefully, head slightly tilted` | |
| 1.14 | `anya-suitcase` | **полный рост:** `full body, [Аня] with a beige coat over the sweater, pulling a suitcase, plain dark grey background` | |

## 2. Макс, по пояс, тёмно-серый фон (всё с `[МАКС]`)
Шаблон: `medium close-up, chest up, [Макс], <эмоция>, plain dark grey background --ar 9:16 [СТИЛЬ] [МАКС]`

| № | Файл | Эмоция | Есть? |
|---|---|---|---|
| 2.1 | `max-phone` | `staring at his phone, distant` | ✅ |
| 2.2 | `max-tired` | `exhausted, rubbing his forehead, phone in hand` | ✅ |
| 2.3 | `max-away` | `looking away, avoiding eye contact` | ✅ |
| 2.4 | `max-cold` | `arms crossed, cold, closed off` | ✅ |
| 2.5 | `max-angry` | `angry, jaw clenched, arms crossed` | ✅ |
| 2.6 | `max-guilty` | **ответ на тихий выбор:** `softened, awkward and guilty, hand on the back of his neck, glancing down` | |
| 2.7 | `max-defensive` | `defensive, palms up, "what now" expression` | |
| 2.8 | `max-shout` | `shouting, leaning forward` | |
| 2.9 | `max-fear` | `hidden fear in his eyes, swallowing hard` | |
| 2.10 | `max-overwhelmed` | `overwhelmed, both hands on his head` | |
| 2.11 | `max-listen` | `listening, looking straight at her, open face` | |
| 2.12 | `max-soft` | `small warm smile, relaxed shoulders` | |
| 2.13 | `max-keys` | **полный рост:** `full body, [Макс] in a dark jacket over the hoodie, turning to leave, keys in hand, plain dark grey background` | |

## 3. Места (пустые, без людей)
| № | Файл | Запрос | Есть? |
|---|---|---|---|
| 3.1 | `bg-airport` | `airport arrivals hall, daytime, glass roof, empty benches, no people` | ✅ в стиле игры |
| 3.2 | `bg-taxi` | `back seat of a taxi at night, view through the side window, rain drops, city lights blurred, no people` 🎬 | ✅ (вид вперёд) |
| 3.3 | `bg-home` | `small cozy apartment living room in the evening, warm floor lamp, sofa, window with night city, small plant, no people` | ✅ |
| 3.4 | `bg-home-dark` | `the same living room late at night, lamp off, only cold blue light from the window, no people` | |
| 3.5 | `bg-hall` | `narrow apartment hallway with the front door, dim light, no people` | ✅ |
| 3.6 | `bg-door-suitcase` | `apartment front door, a suitcase standing next to it, no people` | ✅ |
| 3.7 | `bg-balcony-closed` | `view from inside the living room: closed glass balcony door, outside a man's dark silhouette with his back turned, night city` 🎬 | |
| 3.8 | `bg-kitchen` | `small apartment kitchen in the evening, two mugs on the table, no people` | |
| 3.9 | `bg-bedroom-gray` | `bedroom early morning, grey cold light, unmade bed, no people` | |
| 3.10 | `bg-bedroom-warm` | `the same bedroom, warm golden morning sun, curtains glowing, no people` | |
| 3.11 | `bg-office` | `open-space office in the evening, monitors, glass meeting room, no people` | |
| 3.12 | `bg-car` | `inside a parked car at night, view from the driver seat, dark courtyard of an apartment block, no people` | |
| 3.13 | `bg-stairs` | `apartment building staircase, dim yellow light, a door on the landing, no people` 🎬 | |
| 3.14 | `bg-father-space` | `endless soft warm light, golden dust floating, calm, peaceful, abstract heavenly space, no people` 🎬 | |

## 4. Аня в такси думает (сцена её мыслей)
| № | Файл | Запрос |
|---|---|---|
| 4.1 | `anya-taxi` | `[Аня] sitting in the back seat of a taxi at night, head against the window, city lights sliding over her face, lost in thoughts --ar 9:16 [СТИЛЬ] [АНЯ]` 🎬 |
| 4.2 | `anya-taxi-eyes` | `extreme close-up of [Аня]'s eyes, reflections of night city lights, a tear forming --ar 9:16 [СТИЛЬ] [АНЯ]` 🎬 |

## 5. Её мысли-«доказательства» (видео по 5 с, под каждым игра пишет расшифровку)
Расшифровки здесь черновые, финальные — по сценарию пользователя.
| № | Файл | Запрос | Расшифровка (черновик) |
|---|---|---|---|
| 5.1 | `fl-ex-leaves` | `memory: a man with short blond hair, light grey jacket, walking out of an apartment, the door closing behind him, seen from inside a dark room` 🎬 | «Он тоже ушёл. Все уходят» |
| 5.2 | `fl-ex-phone` | `memory: a man with short blond hair looking at his phone while a woman talks to him, her face out of focus` 🎬 | «Ты им неинтересна» |
| 5.3 | `fl-cafe` | `memory: a café table for two, one cup of coffee gone cold, the second chair empty, rain on the window` 🎬 | «Он опять не пришёл» |
| 5.4 | `fl-party` | `memory: a wedding party, couples dancing in warm light, one young woman with black hair sitting alone at a table, seen from behind` 🎬 | «Все парами. Тебя не выбирают» |
| 5.5 | `fl-mirror` | `memory: a young woman's reflection in a bathroom mirror, warped and distorted, doubt` 🎬 | «Со мной что-то не так» |
| 5.6 | `fl-alone-top` | `memory: a young woman sitting alone on the floor of an empty room, seen from directly above` 🎬 | «Тебя всегда оставляют» |
| 5.7 | `fl-max-shrug` | `[Макс] shrugging indifferently, looking at his phone, not at the camera --ar 9:16 [СТИЛЬ] [МАКС]` 🎬 | «"Посмотрим". Ты в его планах не значишься» |
| 5.8 | `fl-chat` | `close-up of hands holding a modern smartphone in the dark, the screen glowing, blank screen` | (сообщения рисует игра) |

## 6. Его путь: места и мысли (видео по 5 с)
| № | Файл | Запрос | Расшифровка (черновик) |
|---|---|---|---|
| 6.1 | `max-office` | `[Макс] at his desk in an evening office, a boss leaning over him shouting, [Макс] frozen --ar 9:16 [СТИЛЬ] [МАКС]` 🎬 | 14:02: «Ты опять не справился» |
| 6.2 | `max-car` | `[Макс] sitting in a parked car at night, phone light on his face, not answering --ar 9:16 [СТИЛЬ] [МАКС]` 🎬 | «Ответишь — и снова будешь виноват» |
| 6.3 | `max-door-hesitate` | `[Макс] standing at his apartment door on a dim staircase, hand near the doorbell, hesitating --ar 9:16 [СТИЛЬ] [МАКС]` 🎬 | «Сейчас начнётся» |
| 6.4 | `fl-m-boss` | `memory: an angry boss shouting across a desk, seen from the low point of view of the employee` 🎬 | «Слабак» |
| 6.5 | `fl-m-father` | `memory: a stern man about 40 at a kitchen table, disappointed look, turning away` 🎬 | «Опять ничего не добился» |
| 6.6 | `fl-m-phone-flood` | `a smartphone on a dark table lighting up again and again with notifications` 🎬 | «Все чего-то от тебя хотят» |
| 6.7 | `fl-m-walls` | `memory: the walls of a small room slowly closing in, a man sitting in the middle` 🎬 | «Тебя душат» |
| 6.8 | `fl-m-closes-door` | `a man closing his bedroom door from inside, back to the camera, darkness` 🎬 | «Уйди. Так безопаснее» |
| 6.9 | `fl-m-bills` | `unpaid bills and an empty wallet on a kitchen table, cold light` 🎬 | «Ты не потянешь. Какой июнь?» |

## 7. Детство — «глазами Отца» (видео по 5 с; Россия начала 2000-х: ковёр на стене, старая мебель)
**Её жизнь:**
| № | Файл | Запрос |
|---|---|---|
| 7.1 | `c-a-birth` | `newborn baby in soft golden light, tiny hand, warm and holy atmosphere` 🎬 |
| 7.2 | `c-a-mom` | `Russian apartment early 2000s, a 5-year-old girl with black hair and bangs reaching her arms up to her mother, a woman about 35 with brown hair in a bun and a grey cardigan, turning her back, busy, seen from the child's height` 🎬 (переделка) |
| 7.3 | `c-a-mom-wide` | `the same scene wider: the girl alone with her arms raised, the mother turning away, and a soft warm light standing right beside the girl` 🎬 |
| 7.4 | `c-a-chair` | ✅ есть: пустой стул в актовом зале |
| 7.5 | `c-a-14-mirror` | `14-year-old girl with black hair and bangs in front of a bathroom mirror, doubting herself, early 2000s` 🎬 |
| 7.6 | `c-seed` | `a single seed falling into dark soil, macro, dramatic light` 🎬 |
| 7.7 | `c-thorn` | `a thorny sprout growing out of a crack in dark soil, macro` 🎬 |

**Его жизнь:**
| № | Файл | Запрос |
|---|---|---|
| 7.8 | `c-m-cry` | `Russian apartment early 2000s, a 7-year-old boy with dark brown wavy hair crying, a stern man about 40 standing over him, pointing` 🎬 |
| 7.9 | `c-m-mom` | `a tired woman about 38 in a faded house dress sitting at a kitchen table, head in her hands, a little boy watching from the doorway` 🎬 |
| 7.10 | `c-m-door` | `a 7-year-old boy closing the door of his room from inside, sitting down against it in the dark` 🎬 |
| 7.11 | `c-m-16` | `a 16-year-old boy at a kitchen table, his father leaning over him, pressure, early 2000s` 🎬 |
| 7.12 | `c-m-rain` | `a teenage boy standing alone in a dark courtyard in heavy rain` 🎬 (игра добавит слова «должен») |
| 7.13 | `c-m-sport` | `a boy on a running track, a coach shouting at him, grey sky` 🎬 |
| 7.14 | `c-two-kids` | `a little girl and a little boy standing side by side in a warm endless light, seen from behind` 🎬 |

## 8. Примирение (акт 3) и детали
| № | Файл | Запрос |
|---|---|---|
| 8.1 | `anya-wake` | `[Аня] waking up in bed in grey morning light, opening her eyes --ar 9:16 [СТИЛЬ] [АНЯ]` 🎬 |
| 8.2 | `two-kitchen` | `[Аня] and [Макс] sitting at a small kitchen table opposite each other, talking quietly, warm light --ar 9:16 [СТИЛЬ]` 🎬 |
| 8.3 | `two-hands` | `close-up of a woman's and a man's hands slowly touching on a kitchen table` 🎬 |
| 8.4 | `two-hug` | `[Аня] and [Макс] hugging on a sofa, her head on his shoulder, warm lamp light --ar 9:16 [СТИЛЬ]` 🎬 |
| 8.5 | `cu-invite` | `a wedding invitation card held by a magnet on a fridge, no readable text` |
| 8.6 | `cu-phone-down` | `a smartphone lying face down on a table, dim room` |
| 8.7 | `cu-two-mugs` | `two mugs of tea on a kitchen table, one untouched and cold` |

**Итого новых:** ~75 (из них ~45 оживить). Если времени мало — порядок: 0 → 1 → 2 → 4 → 5 → 3 → 6 → 7 → 8.

---

# Герои через ChatGPT: одно лицо (2026-11-05)

В Midjourney сейчас не загружается omni reference, поэтому **всех героев делаем в ChatGPT правкой от одного эталона**: ChatGPT
лучше держит лицо, когда **меняет готовое фото**, чем когда рисует заново. Места и вспышки без героев — в Midjourney, стиль «старой игры»
через ту же ссылку `--sref https://s.mj.run/1VToy2ZDwtU` (её загружать не нужно).

**Эталоны (всегда прикладывать именно их, а не последний результат):**
- Аня — «Аня в кремовом вязаном свитере.png»
- Макс — «Мужчина в худи со смартфоном.png»

**Правила, чтобы лицо не уплывало:**
1. Каждый раз прикладывать **эталон**, а не предыдущую картинку: от правки к правке лицо дрейфует.
2. Одна эмоция — один запрос. Лучше в **новом чате** или явно «на основе первого фото».
3. Если лицо всё же другое — ответить: «Лицо отличается от эталона. Верни черты лица точно как на первом фото, меняй только выражение».
4. Готовое — в «Загрузки», Claude проверит лица рядом с эталоном и вырежет фон.

## Шаблон для эмоции (Аня)
```
Это Аня — эталон. Сделай ту же самую девушку: то же лицо и черты (глаза, нос, губы, форма лица), та же чёлка и длина
чёрных волос, тот же кремовый вязаный свитер, тот же мягкий свет и ровный тёмно-серый фон. Кадр по пояс, вертикально 9:16.
Не делай её красивее, моложе или старше, не меняй лицо.
Меняется только: <ЭМОЦИЯ>.
```
Для Макса то же самое, вторая строка: «тот же мужчина: то же лицо и черты, та же стрижка тёмных волнистых волос и щетина, то же тёмное худи».

## Эмоции, которых не хватает (вставить вместо <ЭМОЦИЯ>)
| Файл | Аня |
|---|---|
| `anya-soft` | говорит мягко и открыто, рука на груди, уязвимая |
| `anya-scared` | испугалась, глаза широко раскрыты, затаила дыхание |
| `anya-cold` | холодная и гордая, подбородок поднят, полуоборот |
| `anya-numb` | опустошённая, смотрит в пустоту |
| `anya-smile` | тёплая настоящая улыбка, глаза светятся |
| `anya-relief` | облегчение: слеза и улыбка одновременно |
| `anya-listen` | внимательно слушает, голова чуть наклонена |
| `anya-suitcase` | **в полный рост**, бежевое пальто поверх свитера, катит чемодан |

| Файл | Макс |
|---|---|
| `max-guilty` | смягчился, ему неловко и стыдно, рука на затылке, взгляд вниз |
| `max-defensive` | защищается, ладони вверх, «ну что опять» |
| `max-shout` | кричит, подался вперёд |
| `max-fear` | скрытый страх в глазах, сглатывает |
| `max-overwhelmed` | перегружен, обе руки на голове |
| `max-listen` | слушает, смотрит прямо, лицо открытое |
| `max-soft` | маленькая тёплая улыбка, плечи расслаблены |
| `max-keys` | **в полный рост**, тёмная куртка поверх худи, разворачивается уйти, ключи в руке |

## Сцены с героями (не на сером фоне, поэтому приложить эталон и описать место)
| Файл | Приложить | Запрос |
|---|---|---|
| `anya-taxi` | Аня | Та же Аня (лицо, волосы, свитер как на фото) сидит на заднем сиденье такси ночью, голова у окна, огни города скользят по лицу, она глубоко задумалась. Вертикально 9:16, кинематографично. |
| `anya-taxi-eyes` | Аня | Очень крупно глаза этой же девушки, в них отражаются огни ночного города, наворачивается слеза. 9:16. |
| `fl-max-shrug` | Макс | Тот же Макс пожимает плечами равнодушно, смотрит в телефон, не в камеру. 9:16. |
| `max-office` | Макс | Тот же Макс за столом в вечернем офисе, над ним навис начальник и кричит, Макс застыл. 9:16. |
| `max-car` | Макс | Тот же Макс сидит в припаркованной машине ночью, свет телефона на лице, не отвечает. 9:16. |
| `max-door-hesitate` | Макс | Тот же Макс стоит у двери своей квартиры на тёмной лестничной площадке, рука у звонка, медлит. 9:16. |
| `anya-wake` | Аня | Та же Аня просыпается в постели в сером утреннем свете, открывает глаза. 9:16. |
| `two-kitchen` | Аня + Макс | Эти двое (лица точно как на фото 1 и фото 2) сидят друг напротив друга за маленьким кухонным столом, тихо говорят, тёплый свет. 9:16. |
| `two-hug` | Аня + Макс | Эти двое обнимаются на диване, её голова у него на плече, тёплый свет лампы. 9:16. |

Что из готового оживить и каким запросом — `ANIMATE.md` (с картинками).
