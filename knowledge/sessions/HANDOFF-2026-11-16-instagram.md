# HANDOFF 16.11 — Instagram: охваты в Студии (карточка t-insta)

## К чему пришли
- Исследование: официальный API — без риска бана; охваты, пробные рилсы и автопостинг доступны. `knowledge/research/2026-11-16-instagram-api-охваты-автопостинг.md`.
- Путь «вход через Instagram» (IGAA) новым приложениям закрыт → **Unified login**, ключи EAA, `graph.facebook.com`. Приложение «инст», App ID 892281753975144; IG user ID @bak.dariya = 17841441863711374.
- Код готов: `engine/factory/insta.py` (сбор цифр → База, ключ из `.env`), `tools/insta_login.py` (вход, права/срок через debug_token, запись в `.env`).
- Нынешний ключ в `.env` (INSTAGRAM_TOKEN) работает, но **без `instagram_manage_insights`**: охваты → «(#10) Application does not have permission». Лайки/комменты видны.

## Открыто (по порядку)
1. Она не хочет делать сама — **сделать через Chrome (Claude in Chrome)**: в кабинете developers.facebook.com, приложение «инст»:
   - «Разрешения и функции» → добавить `instagram_manage_insights` (и `pages_show_list`, `pages_read_engagement`, если нет);
   - «Вход через Facebook → Настройки» → Valid OAuth Redirect URIs: `https://example.com/` → сохранить.
2. Новый ключ с правом статистики. Вариант без её терминала: в Chrome открыть ссылку входа (печатает `insta_login.py`, scope `instagram_basic,instagram_manage_insights,pages_show_list,pages_read_engagement`), она жмёт «Продолжить» → взять `code` из адреса. Обмен кода требует **App secret** — его она вводит сама (скрыто, `python3 tools/insta_login.py`) или открывает «Настройки → Основное → Показать» сама; секрет в чат не просить. Пароли не вводить.
3. `tools/factory insta check` → `tools/factory insta pull` → охваты в Базе; вывести у ролика в Студии (просмотры, охват, сохранения, доля пролистываний), проверить снимком страницы.
4. Отозвать старый ключ с лишними правами (реклама/публикация).
5. Шаг 2 (позже, по её «да» на каждый ролик): автопостинг, пробные рилсы — `trial_params`, без `share_to_feed`.
