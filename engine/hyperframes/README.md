# HyperFrames (HTML → MP4) — не установлен

Статус на 2026-11-03: **ждёт разрешения пользователя.** Попытка `npx hyperframes` остановлена защитой Claude Code
(запуск кода из интернета без явного разрешения).

Что это: открытый фреймворк HeyGen, ролик пишется как HTML/CSS/JS и рендерится в MP4. Лицензия Apache 2.0.
Репозиторий: https://github.com/heygen-com/hyperframes, документация: https://hyperframes.heygen.com.
Требования: Node.js 22+ (у нас 24.15), FFmpeg (у нас 9.0). Источник: `knowledge/research/` (запись при установке).

## Установка (после «да»)
```bash
cd ~/content-factory/engine/hyperframes
npx hyperframes init starter        # проект-образец; ставит 4 базовых навыка, если их нет
cd starter && npx hyperframes preview   # предпросмотр в браузере
npx hyperframes render                 # рендер в MP4
```
Навыки для Claude Code (по желанию): `claude plugin marketplace add heygen-com/hyperframes` и
`claude plugin install hyperframes@hyperframes`. Полезный дополнительный навык: `remotion-to-hyperframes`.

## Правила
- Каждый ролик HyperFrames = своя папка здесь; паспорт и партитура ролика в `projects/<проект>/videos/<ролик>/`.
- Пути к медиа брать из `engine/remotion/scripts/paths.py` (или передавать аргументом), рендеры в `~/Movies/Ролики`.
- После установки: запись в `knowledge/CHANGELOG.md`, исследование в `knowledge/research/`.
