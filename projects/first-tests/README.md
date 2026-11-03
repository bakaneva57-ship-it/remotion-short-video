# Первые пробы (20–23.10.2026): субтитры, «Слёзы», песочница стилей

| Поле | Значение |
|---|---|
| Код проекта | `first-tests` |
| Формат / стиль | обычный B: говорящая голова + субтитры по словам; пробы стилей «стикер», «стекло» |
| Статус | закрыт (этап обучения) |
| Исходники | `media/первый/IMG_4290.MOV` (первый ролик), `media/второй/` («как учиться у популярных авторов»), `media/монтаж слезы/` (6 клипов «Слёзы» + рефы стиля), `media/проба монтаж2 исходник/` |
| Код | `engine/remotion/src/CaptionedVideo`, композиции `Slezy-*`, `Sandbox-*` в `src/Root.tsx`; медиа пересобираются `scripts/rebuild_media.sh` |
| Готовое | `media/out/` (`final.mp4`, `fonts-specimen.png`, `stock-варианты/`) |
| Документы | хроника [`knowledge/sessions/2026-10-20-session-1.md`](../../knowledge/sessions/2026-10-20-session-1.md), [`2026-10-22-session-2.md`](../../knowledge/sessions/2026-10-22-session-2.md) |

Композиции «Слёзы»/Sandbox ломают общий список (`remotion compositions`), пока не пересобраны медиа (`knowledge/pitfalls.md`).
