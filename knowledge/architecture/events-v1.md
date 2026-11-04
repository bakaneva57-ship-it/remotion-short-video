# Схема событий Базы, v1 — 4.11.2026 (этап А2)

Источник правды базы — журнал событий `base/events/ГГГГ-ММ.jsonl`: одна строка = одно событие, только добавление
([`base-v0.1.md`](base-v0.1.md) §2). Машинная схема: [`schema/event.schema.json`](schema/event.schema.json).
Примеры на реальных данных: [`schema/examples.jsonl`](schema/examples.jsonl) (проверены схемой, см. §6).

**Взято из open source:** «конверт» события по образцу стандарта **CloudEvents 1.0** (CNCF): `id`, `type`, `source`, `time`,
`subject`, `data`, `specversion`. Плюс наши поля: `actor`, `workspace`, `refs`, `supersedes`. Так журнал читается любыми
инструментами, понимающими CloudEvents, а мы не изобретаем формат.

## 1. Конверт (общие поля каждого события)
| Поле | Обязательно | Что | Пример |
|---|---|---|---|
| `specversion` | да | версия формата событий завода | `"factory-1"` |
| `id` | да | уникальный, сортируется по времени: `ev-ГГГГММДД-ЧЧММСС-xxxx` | `ev-20261104-153012-a1b2` |
| `type` | да | тип события (§3) | `rule.approved` |
| `time` | да | когда случилось (ISO 8601 с поясом); при импорте — дата из документа | `2026-10-29T18:00:00+07:00` |
| `actor` | да | кто: `user`, `claude`, `checker`, `critic`, `script:<имя>`, `import:<документ>` | `import:knowledge/pitfalls.md` |
| `workspace` | да | рабочая область: `own` или `client:<id>` | `own` |
| `subject` | да | о какой сущности (§2) | `video:dadaria-reels/batch28-1` |
| `data` | да | содержимое по типу (§3) | `{…}` |
| `refs` | нет | связанные сущности/события | `["style:nata", "ev-…"]` |
| `supersedes` | нет | id события, которое это **исправляет** (старое не удаляется) | `ev-…` |
| `source` | нет | откуда взято: файл, ссылка, цитата из чата | `projects/…/PASSPORT.md` |

## 2. Идентификаторы сущностей (`subject`, `refs`)
| Сущность | Формат id | Пример |
|---|---|---|
| Рабочая область | `ws:<id>` | `ws:own` |
| Движок | `engine:<id>` | `engine:real`, `engine:motion`, `engine:3d`, `engine:html`, `engine:mult` |
| Стиль | `style:<slug>` (версия в данных) | `style:nata` |
| Референс | `ref:<площадка>:<автор>:<id ролика>` | `ref:instagram:anarbachoo:nata-1` |
| План (shot) | `shot:<ролик или реф>#<номер>` | `shot:ref:instagram:anarbachoo:nata-1#12` |
| Паттерн | `pattern:<slug>` | `pattern:plates-ladder` |
| Проект | `project:<slug>` | `project:busan` |
| Ролик | `video:<проект>/<ролик>` | `video:dadaria-reels/batch28-1` |
| Элемент ролика | `el:<ролик>#<id элемента>` | `el:dadaria-reels/batch28-1#win-03` |
| Правило | `rule:<номер>` | `rule:0007` |
| Ошибка | `error:<номер>` | `error:0042` |
| Персонаж, голос, ассет | `char:<slug>`, `voice:<slug>`, `asset:<путь>` | `voice:fish-girl` |
| Задача | `job:<id>` | `job:20261104-render-b1` |

Slug — латиница, цифры, дефис. Номера правил и ошибок выдаёт база по порядку.

## 3. Типы событий и обязательные поля `data`

### 3.1 Структура
| Тип | Обязательные поля `data` | Когда |
|---|---|---|
| `workspace.created` | `name` | новая рабочая область |
| `style.created` | `name`, `engine`, `author` (у кого снят, или `own`) | новая карточка стиля |
| `style.versioned` | `version`, `params` (что изменилось), `reason` | стиль обновлён (например, утверждено правило) |
| `style.pattern_linked` | `pattern`, `role` (`core` / `optional` / `avoid`) | паттерн привязан к стилю |
| `project.created` | `name`, `style`, `style_version` | новый проект |
| `video.created` | `title`, `project` | новый ролик |
| `video.version_rendered` | `version`, `path`, `kind` (`draft` / `final`), `plan_path` | рендер версии |
| `video.variant_created` | `variant`, `axes` (что менялось), `path` | вариант для площадки |
| `character.created`, `voice.added`, `asset.added` | `name`, `path` (+ `license` у голоса и ассета, + `consent` у чужого голоса) | библиотека |

### 3.2 Приём и разбор
| Тип | Обязательные поля `data` | Когда |
|---|---|---|
| `reference.added` | `url` (или `null`), `platform`, `author`, `path` | скачан/добавлен чужой ролик |
| `source.added` | `path`, `project` | исходник проекта (свой/заказчика) |
| `footage.analyzed` | `path`, `clips`, `report` | разбор папки исходников (`tools/footage.py`) |
| `analysis.done` | `kind` (`moodboard` / `score` / `transcript` / `camera` / `palette` / `fonts` / `audio` / `rhythm`), `data_path` или `data` | разбор ролика/рефа |
| `shot.detected` | `from`, `to`, `keyframe` (картинка в `base/images`) | план ролика или рефа (+ `words`, `motion`) |
| `pattern.defined` | `name`, `description`, `status` (`untested` / `trial` / `proven` / `rejected`) | новый паттерн (+ `params`) |
| `pattern.observed` | `pattern`, `where` (shot/элемент), `params` | паттерн найден в ролике/рефе |
| `pattern.status_changed` | `status`, `reason` | паттерн проверен/отклонён |

### 3.3 Обратная связь, ошибки, правила (петля обучения)
| Тип | Обязательные поля `data` | Когда |
|---|---|---|
| `edit.made` | `element`, `element_type`, `prop`, `before`, `after`, `context` (`style`, `platform`, `t`) | правка руками в редакторе |
| `feedback.said` | `quote` (дословно), `kind` (`fix` / `like` / `dislike` / `rule`) | правка/реакция словами (чат, PASSPORT) (+ `timecode`) |
| `reaction.recorded` | `quote`, `on` (паттерн/ролик), `sentiment` (`+` / `-` / `0`) | реакция на приём |
| `critic.note` | `t`, `note`, `severity` (`info` / `warn` / `block`) | замечание Критика |
| `check.result` | `check`, `passed`, `details` | результат проверки Проверяющего |
| `error.found` | `symptom`, `cause`, `fix` | ошибка/ловушка (как `pitfalls.md`) |
| `rule.proposed` | `text`, `evidence` (id событий-повторов), `scope` (`factory` / `engine:*` / `style:*` / `ws:*`), `check` (§4) | ферма предлагает правило |
| `rule.approved` | `rule` | пользователь утвердил (ссылка на proposed через `refs`) |
| `rule.rejected` | `rule`, `reason` | отклонено («так не надо» тоже знание) |
| `rule.violated` | `rule`, `video`, `details` | нарушение поймано |
| `event.retracted` | `reason` (+ `duplicate_of`); обязательно `supersedes` = отзываемое событие | событие записано по ошибке (дубль): остаётся в журнале, но выходит из поиска и таблиц (добавлено 4.11) |
| `decision.recorded` | `quote`, `topic` | решение пользователя по заводу |
| `research.recorded` | `doc`, `topic` | проведено исследование |

### 3.4 Работа
| Тип | Обязательные поля `data` | Когда |
|---|---|---|
| `job.started` / `job.finished` / `job.failed` | `step`, `args` / `outputs`, `seconds` / `error` | шаг конвейера |
| `spend.approved` / `spend.made` | `service`, `amount`, `unit` | платный вызов (только после «да») |

## 4. Проверка правила (`check` в `rule.proposed`)
| Вид | Поля | Кто исполняет | Пример |
|---|---|---|---|
| `auto` | `script` (команда Проверяющего), `params` | Проверяющий | `{"kind":"auto","script":"check_box_min","params":{"element_type":"window","min_width":400}}` |
| `critic` | `question` (что смотреть) | Критик | `{"kind":"critic","question":"Нет ли текста поверх лица?"}` |
| `manual` | `question` | пользователь при просмотре | редко, когда ни то ни другое невозможно |

## 5. Правила журнала
1. Только добавление. Исправить = новое событие с `supersedes`; отменить правило = `rule.rejected`/новое правило.
2. Каждое событие проходит схему перед записью (`factory base add` откажет неверному).
3. Цитаты пользователя — дословно, в `quote`.
4. Картинки — файлами в `base/images/<тип>/<id>.jpg`, в событии только путь.
5. Векторы в журнал не пишутся: они производные (индекс).

## 5а. Правила журнала, добавленные 4.11 (по проверке кода)
6. Номер `rule:new`/`error:new` выдаёт журнал; решение по правилу (`rule.approved/rejected`, `refs=[предложение]`) получает номер
   своего предложения. **Решение по правилу принимается один раз** (повтор отклоняется).
7. **Личность рефа/исходника** — путь к файлу, ссылка, id ролика: второй `reference.added/source.added` на то же отклоняется.
8. **Импорт узнаётся по содержимому** (источник + тип + данные, без времени и номера): повтор отклоняется, ссылки на него
   переадресуются на оригинал. Время импорта без даты в тексте — появление файла, а не последний коммит.
9. Ошибочно записанное закрывается `event.retracted` с `supersedes` (остаётся в журнале, уходит из поиска, таблиц и векторов).

## 6. Проверка шага А2
`schema/examples.jsonl` — 9 событий из реальных данных: реф и стиль Наты, паттерн «плашки лесенкой», правка пользователя по
Батч28-1 → правило «окно ≥400 px» с автопроверкой, ошибка «мигание между окнами», разбор Пусана, пример будущей ручной правки
в редакторе. Все 9 прошли `event.schema.json` (jsonschema 4.26, Draft 2020-12); событие без обязательного поля отклоняется.
