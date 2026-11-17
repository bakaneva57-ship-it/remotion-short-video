# HANDOFF 17.11 — второй аккаунт Instagram

Прошлый общий HANDOFF: `HANDOFF-2026-11-17-posts-uniq.md` (его пункты в силе, этот — только про Instagram).

## К чему пришли
- Задача: подключить к Студии второй аккаунт Facebook/Instagram (карточка `t-insta-2nd`, «Важное»).
- Код готов (коммит «Instagram: вход сохраняет второй аккаунт»): `tools/insta_login.py` показывает все найденные IG, второй пишет в `.env` как `INSTAGRAM_TOKEN__<ник>` / `INSTAGRAM_USER_ID__<ник>` + `INSTAGRAM_ACCOUNTS`; основной @bak.dariya не трогает. `engine/factory/insta.py` берёт второй через `INSTAGRAM_ACCOUNT=<ник>`.
- Выбран путь: основной Facebook сделан админом страницы второго Instagram (она «сделала», приглашение не нашла). Путь «второй FB тестировщиком» упёрся в верификацию телефона — брошен.
- При входе она получила «App not active». Гипотеза: в браузере был открыт второй Facebook (не роль в приложении). Она хочет, чтобы Claude сам кликал через Claude in Chrome.

## Открыто, по порядку
1. Подключить Claude in Chrome (`/chrome`), проверить, что на facebook.com главный профиль.
2. Найти/принять приглашение доступа к странице второго IG (колокольчик, facebook.com/pages/?category=invites, business.facebook.com).
3. Запуск `python3 tools/insta_login.py` — она в Терминале (секрет вводит сама); Claude в Chrome проходит окно Meta, «Изменить настройки», отмечает второй IG + страницу. Если «App not active» под главным — смотреть статус приложения в кабинете Meta (режим, ограничения).
4. Проверка: `INSTAGRAM_ACCOUNT=<ник> tools/factory insta check` + охваты.
5. Студия «Готовые» → переключатель аккаунтов в таблице «Охваты Instagram» (`/api/insta?account=`).
6. Закрыть карточку `t-insta-2nd`, запись в CHANGELOG.

Объяснять ей шаги очень просто, по одному действию, с проверкой.
