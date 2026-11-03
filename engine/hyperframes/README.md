# HyperFrames (HTML → MP4)

Статус: **установлен 2026-11-03**, версия CLI `0.9.7` (закреплена в `package.json` каждого проекта), телеметрия выключена
(`npx hyperframes telemetry disable`). Проверено: `starter/` → MP4 1080×1920, 10 с, рендер 10,5 с.

Что это: открытый фреймворк HeyGen (Apache 2.0): ролик пишется как HTML/CSS + анимации GSAP, CLI показывает его в браузере
и рендерит в MP4/WebM/MOV с альфой. Репозиторий https://github.com/heygen-com/hyperframes, документация https://hyperframes.heygen.com.
Требования: Node.js 22+ (у нас 24.15), FFmpeg (9.0).

## Как устроено у нас
- `starter/` — учебный проект (портрет 1080×1920), образец для новых. Каждый ролик HyperFrames = своя папка здесь.
- Навыки Claude Code (общие для всех чатов, `~/.claude/skills/`): `hyperframes` (читать первым), `hyperframes-cli`,
  `hyperframes-registry` (~450 готовых блоков: переходы, титры, кинетическая типографика, субтитры), `media-use` (медиа, звук).
  Доп. навыки по запросу: `npx hyperframes skills update remotion-to-hyperframes` (перенос наших Remotion-сцен), `reverse-any-video`.
- Паспорт и партитура ролика — как всегда, в `projects/<проект>/videos/<ролик>/`. Рендеры — в `~/Movies/Ролики` (`-o`).

## Команды (из папки ролика)
```bash
export npm_config_cache=/tmp/npm-cache-hf   # у ~/.npm права root (knowledge/pitfalls.md)
npx hyperframes@0.9.7 init <имя> --resolution=portrait --non-interactive --skip-skills
npx hyperframes@0.9.7 preview --background     # предпросмотр в браузере
npx hyperframes@0.9.7 check                    # lint + проверка в headless Chrome
npx hyperframes@0.9.7 render -o ~/Movies/Ролики/<имя>.mp4 -q draft    # черновик; -q delivery для финала
```

## Правила
- **Платные пути только после «да» пользователя:** HeyGen (аватары, озвучка, `billing`, облачный рендер), Gemini/Lyria в
  `media-use`, `publish` (выкладывает проект по ссылке). Бесплатно и локально: всё остальное.
- Пути к медиа передавать аргументами или брать из `engine/remotion/scripts/paths.py`; в HTML относительные `assets/`.
- Полезные команды для анализа рефов: `hyperframes measure <видео>` (склейки, события, движения) — сравнить с `tools/moodboard.py`.
