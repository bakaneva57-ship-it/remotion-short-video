# Исследование: скачивание Instagram через Apify — 4.11.2026

Решение пользователя 4.11: «[Instagram] здесь нам поможет апифай». yt-dlp для Instagram почти всегда требует вход в аккаунт.

## Что такое Apify
Платформа готовых скриптов-«акторов» для сбора данных. Вызов по API с токеном: `POST /v2/acts/{actor}/run-sync-get-dataset-items`
— запускает актор и сразу возвращает результат (до 300 с) ([API](https://pr-2555.preview.docs.apify.com/api.md),
[руководство](https://use-apify.com/docs/apify-for-developers/apify-api-tutorial)). Бесплатный план даёт небольшие ежемесячные
кредиты; точную сумму и ограничения бесплатного API проверить на apify.com/pricing (в форуме 2025 — ограничения на бесплатном плане).

## Акторы для рилсов (цены из карточек, ноябрь 2026)
| Актор | Цена | Вход в аккаунт | Что отдаёт | Замечания |
|---|---|---|---|---|
| **seemuapps/instagram-video-downloader** ([карточка](https://apify.com/seemuapps/instagram-video-downloader.md)) | от $5 / 1000 видео (≈0,5 ¢) | не нужен | `videoUrl`, `thumbnailUrl`, `videoDuration`, `takenAt`, `caption`, лайки/просмотры, **автор** (ник, имя), `downloads[]` по слайдам; `saveFiles` — постоянные ссылки | 98,9% успешных запусков, 204 пользователя в месяц; оценка 1/5 (причина не указана) |
| clipminer/instagram-reels-video-downloader ([карточка](https://apify.com/clipminer/instagram-reels-video-downloader/api/python)) | $9,99 / 1000 (≈1 ¢), только за успешные | не поддерживается | только `pageUrl`, `videoUrl`, `error` | без автора — не разложить по папке автора |
| presetshubham/instagram-reel-downloader | $3 / 1000 | ? | ? | не изучен |
| onyx_quarry/instagram-reel-download | от $1 / 1000 | ? | `videoUrl` (живёт часы) | «на обслуживании» |
([поиск акторов](https://apify.com/clipminer/instagram-reels-video-downloader), [seemuapps](https://apify.com/seemuapps/instagram-video-downloader))

## Решение для завода
- Основной: **seemuapps** (автор и подпись нужны для раскладки `library/refs/instagram/<автор>/…` и разбора), вход `{"postUrls":[url],"saveFiles":false}`.
- Ссылка Instagram CDN живёт несколько часов → скачиваем файл сразу после ответа.
- Траты: каждый вызов ≈ $0,005; команда без подтверждения выходит с кодом 3 (правило «траты только после да»), с
  `--approve-spend` пишет `spend.approved` и после — `spend.made`.
- Токен: переменная окружения `APIFY_TOKEN` (как ключ Fish), в файлы и git не пишется.

## Неизвестно (проверить первым запуском)
Реальная цена списания, поведение на приватных аккаунтах, ограничения бесплатного плана.
