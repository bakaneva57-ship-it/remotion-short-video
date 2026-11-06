# Исследование: Instagram API для статистики своих роликов (6.11.2026)

Зачем: читать цифры опубликованных Reels пользователя (просмотры, удержание), чтобы учиться на них, что работает
(«суть — удержание», «аналитика опубликованных роликов»). Пользователь боится блокировки (уже была).

## Что нашли

**Путь: «Instagram API with Instagram Login» (вход через Instagram).**
- Для профессиональных аккаунтов («Автор» / «Бизнес»); у пользователя профессиональный (6.11).
- **Страница Facebook не нужна**: «This API setup does not require a Facebook Page to be linked».
- Хост `graph.instagram.com`, токен пользователя Instagram, разрешения `instagram_business_basic` +
  `instagram_business_manage_insights` (старые `business_*` выключены 27.01.2025).
- Для своего аккаунта, добавленного в приложение, хватает **Standard Access**; Advanced Access и проверка приложения
  (App Review) нужны только чтобы обслуживать чужие аккаунты.
- Создание приложения (developers.facebook.com → My Apps): Create App → Use case «Other» → тип «Business» → имя и почта →
  продукт Instagram → Set up → «API setup with Instagram login» → добавить свой аккаунт для тестов (он должен быть
  публичным, попросит войти) → сгенерировать токен.
- Аккаунт разработчика Meta, по сторонним гайдам, регистрируется через аккаунт Facebook (подтверждённый). Официально не
  подтверждено; связывать Instagram с Facebook при этом не нужно.
- Токен: короткий около 1 часа, долгий 60 дней; продлевается запросом `refresh_access_token`
  (`grant_type=ig_refresh_token`), каждый раз ещё на 60 дней. Истёк — заново войти. Продлевать по расписанию раз в месяц.

**Цифры по Reels (media insights):** views, reach, saved, shares, likes, comments, total_interactions,
`ig_reels_avg_watch_time` (среднее время просмотра), `ig_reels_video_view_total_time`, `reels_skip_rate` (доля
пролиставших в первые 3 с — прямо про хук; с 3.12.2025), crossposted_views / facebook_views.
- Задержка данных до 48 ч; хранятся 2 года; только органика (без рекламы).
- **Кривой удержания по секундам нет** — только среднее время и пропуск за первые 3 с.

**Пробные Reels (trial reels):** с 3.12.2025 API умеет *публиковать* пробные (`trial_params` при создании).
Про *чтение статистики* пробных и поле «это пробный» в официальных документах **ничего нет**. Проверим на деле после
подключения: видны ли пробные в списке роликов аккаунта и отдаются ли по ним цифры.

## Риски блокировки
- Официальный API, только чтение своих цифр, без входа логином-паролем со стороны программы и без автодействий — путь,
  который Meta сама даёт авторам. Блокируют за неофициальные «входы» (instagrapi и т. п.), скрейпинг с логином,
  автолайки, автоподписки, массовые действия. Ничего из этого не делаем.
- Публикацию через API не включаем (только чтение): разрешение `content_publish` не запрашиваем.

## Выводы
- Подключаем «вход через Instagram», только 2 разрешения на чтение; токен в Связке ключей macOS
  (`content-factory-instagram`), не в файлах и не в git; продление раз в месяц скриптом.
- Команда завода `factory insta pull`: список роликов + цифры → в Базу (`analysis.done` kind insights), в Студии — у ролика.
- Пробные — проверить сразу после подключения.

## Неизвестно
- Нужен ли именно аккаунт Facebook для регистрации разработчиком (скорее да).
- Пробные Reels: видны ли в API и их цифры.
- Что значит «in development» у views / skip_rate на деле (возможны пустые ответы).

## Источники
- https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login
- https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/create-a-meta-app-with-instagram
- https://developers.facebook.com/docs/instagram-platform/reference/instagram-media/insights
- https://developers.facebook.com/docs/instagram-platform/changelog
- https://developers.facebook.com/blog/post/2025/03/24/user-and-media-insights-on-instagram-api-with-instagram-login/
- https://my.zernio.com/blog/instagram-graph-api (сторонний: токены, аккаунт Facebook)
