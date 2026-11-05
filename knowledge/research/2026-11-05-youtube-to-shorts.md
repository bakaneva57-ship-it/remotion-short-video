# YouTube → шортсы: лучшие моменты длинного видео в вертикальные ролики (исследование, 5.11.2026, начато)

Запрос пользователя (5.11): «функция, где я тебе скидываю видео на Ютубе. Ты оттуда выбираешь самые классные моменты, упаковываешь их
в шортс и монтируешь так, как мы с тобой выберем, по какому стилю… в отдельную вообще страничку, что связано с Ютубом». Видео — **её
собственные** (ответ 5.11), значит, публиковать можно.

## Что есть в open source (первый проход, рекламные описания — проверить код перед тем, как брать)
| Проект | Что делает | Лицензия | Что взять |
|---|---|---|---|
| OpenShorts | клиппер с Docker, облако по желанию | MIT (по их сайту) | устройство конвейера, интерфейс выбора клипов |
| Clips Kitty | локальный клиппер YouTube/Twitch/Kick, моменты + подписи | AGPL-3.0 | идеи; код целиком не брать (AGPL) |
| SamurAIGPT / Anil-matcha AI-Youtube-Shorts-Generator | Whisper → LLM (GPT-4o-mini) выбирает моменты → вертикальный кроп | — | схема «расшифровка → LLM → таймкоды» (у нас LLM — Claude) |
| supoclip, autoshorts, clippyme | самостоятельные альтернативы OpusClip | — | сравнить приёмы выбора момента |
| Vertigo (SysAdminDoc) | вертикальная студия: слежение за лицом MediaPipe, панорама за человеком, «hook score» по окну | трекер AGPL | алгоритм плавного кадрирования 16:9 → 9:16 |
| halid96/reframe, clipwright-reframe | умный кроп в вертикаль (движение/центр) | AGPL / ? | — |

Готового «всё в одном» с хорошим выбором моментов на русском нет; у всех выбор моментов = LLM по расшифровке.

## Что уже есть у нас (собрать из своего)
- Скачать: `tools/factory fetch` (yt-dlp, YouTube бесплатно).
- Расшифровка по словам: GigaAM (русский) — длинное видео кусками.
- Лица: Apple Vision (`engine/factory/vision.js`), `scripts/detect_faces.py`; читалка — паузы, удары звука.
- Нарезка без пауз/«э-э»: `prep_clip.py`; монтаж в стиле: композиции Remotion (Тенфолд, Ната, Курчанов…); Проверяющий + Критик.
- **Выбор моментов делает Claude** (дирижёр): по расшифровке с таймкодами + сигналам (смех, громкость, смена темы) — без внешнего LLM.

## Набросок конвейера (до архитектуры)
ссылка → скачать (вне iCloud, диск: ~1–2 ГБ на час 1080p) → расшифровка → Claude: 5–15 кандидатов «момент 20–60 с» с хуком, причиной и
баллом → пользователь отмечает в Студии → вертикаль (кадр за лицом или сплит) → нарезка без пауз → стиль (выбирает пользователь) →
черновики → Проверяющий/Критик → пользователю.

## Что ещё неизвестно (следующий проход)
1. Посмотреть код OpenShorts и Vertigo: как выбирают «хук», как плавно ведут кадр за лицом (сглаживание, смена говорящего).
2. Горизонталь → вертикаль: кадр за лицом vs сплит «лицо сверху + экран снизу» (зависит от её видео — нужен пример).
3. Длинная расшифровка GigaAM: память Mac на 8 ГБ, кусками по 5–10 мин.
4. Страница «YouTube» в Студии: макет до кода (по правилам `rules/studio-ui.md`).

Источники: [clips-studio wiki](https://github.com/ColinGPT9/clips-studio/wiki), [github topic ai-clipping](https://github.com/topics/ai-clipping),
[highlight-extraction](https://github.com/topics/highlight-extraction), [OpenShorts](https://openshorts.84-8-216-188.sslip.io/),
[обзор AI YouTube Shorts Generator](https://blog.brightcoding.dev/2026/02/07/ai-youtube-shorts-generator-transform-long-videos-into-viral-clips),
[Vertigo](https://sysadmindoc.github.io/projects/Vertigo/), [halid96/reframe](https://github.com/halid96/reframe),
[clipwright-reframe](https://pypi.org/project/clipwright-reframe/0.4.0/), [auto-reframe topic](https://github.com/topics/auto-reframe-video?l=python).
