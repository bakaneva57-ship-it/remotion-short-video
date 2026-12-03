# Паспорт · Даша собирает ИИ-студию

**Решение 26.11.2026.** Перенести название и лаймовый вариант с коробкой и молнией из ВК на семь площадок. Аватары и обложки для экспорта — в [исходнике](assets/index.html). Исходный рисунок — вариант `floor` из [ВК](../vk-group/assets/index.html). Выгрузка PNG и визуальный допуск у Claude, загрузка в аккаунты у Даши.

## Опора решений

Все цитаты ниже из [вижена Даши](../../knowledge/cd/dasha-vision.md). Тексты собраны из её речи с опорой на [голос](../../knowledge/cd/her-voice.md) и [эталоны](../../knowledge/cd/etalons/etalons.md).

| Решение | Фраза из вижена |
|---|---|
| Точное название, на LinkedIn английский перевод в заголовке и на обложке | «Я собрала себе X: что он делает и сколько времени экономит» |
| Лайм, коробка с молнией, акценты и Druk из выбранного ВК | «Картинки соотносились с темой». Конкретные цвета и символ взяты из решения ВК 26.11. |
| Один знак в аватаре, название на обложке в две строки | «Не повторять одну и ту же информацию» |
| Сохранить портрет в личном профиле LinkedIn и перенести знак на баннер | «Нейронные фотки вообще не ставим» |
| Короткие био Instagram, TikTok, Facebook и Telegram своими словами | «Операционка не нравится, передаю её нейронкам» |
| Описание YouTube и Threads через конкретное действие | «Мне дают задачку, я вижу, как её решить, и автоматизирую» |
| LinkedIn About — английский перевод последовательности из распаковки | «Я просто рассказывала о том, что я делаю» и «люди хотели у меня научиться» |
| Канал первым в ссылках, где разрешён; отдельная UTM-метка для каждой площадки | «Всегда на связи» и «как только начну разгоняться — меня уберут» |

## Размеры и справки

| Площадка | PNG для экспорта | Что подтверждено |
|---|---|---|
| Instagram | `instagram-avatar.png` 320×320 | Квадрат 320×320 — размер комплекта. Штатной обложки профиля нет. [Instagram Help](https://help.instagram.com/362497417173378) · [Meta о ссылках](https://about.fb.com/ko/news/2023/04/instagram%EC%9D%B4-%EC%9E%90%EC%9C%A0%EB%A1%9C%EC%9A%B4-%EC%9E%90%EA%B8%B0%ED%91%9C%ED%98%84%EC%9D%84-%EB%8F%95%EB%8A%94-%EC%83%88%EB%A1%9C%EC%9A%B4-%EA%B8%B0%EB%8A%A5%EC%9D%84-%EC%84%A0%EB%B3%B4/) |
| TikTok | `tiktok-avatar.png` 400×400 | 400×400 — размер комплекта. Штатного баннера профиля нет. Ссылка зависит от типа и параметров аккаунта. [Справка о фото](https://support.tiktok.com/en/getting-started/setting-up-your-profile/adding-a-profile-photo-or-video) · [Справка о ссылках](https://support.tiktok.com/en/using-tiktok/growing-your-audience/switching-to-a-creator-or-business-account) |
| YouTube | `youtube-avatar.png` 800×800, `youtube-banner.png` 2560×1440 | Аватар отображается 98×98. 800×800 — размер загружаемого квадрата в комплекте. Справка рекомендует баннер 2560×1440, максимум 6 МБ, минимум 2048×1152. Безопасное окно при минимальном размере 1235×338, при нашем размере около 1544×423 по центру. [YouTube Help](https://support.google.com/youtube/answer/10456525) |
| Facebook, Страница | `facebook-avatar.png` 320×320, `facebook-banner.png` 851×315 | В справку по размерам запрос упёрся во вход. 320×320 и 851×315 — размеры выгрузки для Страницы. У её аватара круглая обрезка, баннер проверять на телефоне и компьютере. [Справка по размерам](https://www.facebook.com/help/125379114252045) · [Meta, Страницы](https://secure.facebook.com/business/learn/video/create-facebook-page) |
| LinkedIn, personal profile | `linkedin-banner.png` 1584×396; existing portrait, 400×400 px minimum | Up to 8 MB. The profile photo must reflect your likeness. [Photo requirements](https://www.linkedin.com/help/linkedin/answer/a549049/photo-won-t-upload-to-your-profile) · [Cover image](https://www.linkedin.com/help/linkedin/answer/a568217) |
| Threads | `threads-avatar.png` 320×320 | 320×320 — размер комплекта, можно использовать аватар Instagram. Штатного баннера нет. [Meta, профиль Threads](https://about.fb.com/news/2023/07/introducing-threads-new-app-text-sharing/) · [Meta, ссылки](https://about.fb.com/news/2025/03/new-threads-features-more-personalized-experience-you-control/) |
| Telegram, канал | `telegram-avatar.png` 640×640 | 640×640 — размер комплекта. Цвет и логотип обложки задаются через встроенное оформление по уровню канала. [Справка Telegram](https://telegram.org/blog/posts-in-stories-and-more?setln=en) |

Публичный канал указан в [стратегии](../../knowledge/me/STRATEGY.md). UTM различают ссылки в комплекте. Параметры в ссылке `t.me` сами по себе не дают статистику подписок в Telegram.

## Выгрузка Claude

Открыть `assets/index.html?asset=ИМЯ` для каждого имени PNG без расширения из таблицы. Дождаться `document.fonts.ready` и снять только `svg.art` при масштабе 1× в `assets/png/ИМЯ.png`. Шрифт в `library/fonts/fonts/font/DrukCyr-Heavy.woff2`. После выгрузки проверить круг аватара, размеры и вес файлов, область видимости баннеров на мобильном и компьютере, отсутствие кириллицы на баннере LinkedIn. Для LinkedIn взять действующее портретное фото Даши, если потребуется замена, и подготовить квадрат 400×400 или больше.
