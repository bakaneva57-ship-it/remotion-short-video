status: taken-by-fallback
причина: лимит Claude ещё не обновился (03.12 00:00)

## Задача
Итог дня 02.12 для Даши в Telegram.
Данные:
- Metricool: mcp__metricool__getScheduledPosts (brandId 8241890, timezone Asia/Saigon, from 2026-12-02T00:00:00+07:00 to 2026-12-02T23:59:59+07:00). Берёшь только посты с датой 2026-12-02, draft=false, и только провайдеров со status PUBLISHED.
- ВК (вышедшие = строки «вышел», ссылка рядом):

- Threads (текстовые посты), вышли сегодня: «моя цель: чтобы студия работала без меня.»; «переделали бот-отчёт.»; «у моих роликов есть судья.»
Название ролика = youtube/tiktok title, иначе первые 5–6 слов подписи.
Формат СТРОГО такой (красиво, её образец 24.11), сеть без вышедшего пропусти, порядок сетей этот:
📊 <b>Итог дня 02.12</b>

📸 <b>Instagram</b>: вышло N роликов
— <a href="publicUrl">название</a>
— <a href="publicUrl">название</a>

🎵 <b>TikTok</b>: вышло N …
▶️ <b>YouTube</b>: вышло N …
📘 <b>Facebook</b>: вышло N …
💼 <b>LinkedIn</b>: вышло N …
🟦 <b>ВК Клипы</b>: вышло N … (ссылка из posts[].url)
🧵 <b>Threads</b>: вышло N постов, ниже названия
Пустая строка между сетями. Слово «ролик» склоняй (1 ролик, 2 ролика, 5 роликов).
НЕ писать: что не вышло, ошибки, планы, завтра, советы. Если вообще ничего не вышло — одна строка «Итог 02.12: сегодня ничего не вышло».
ОБЯЗАТЕЛЬНО вызови оба MCP-инструмента заново (не по памяти). Запиши текст в knowledge/me/day-report-last.txt, затем отправь: python3 tools/tg_send.py "📊 <b>Итог дня 01.12</b>

🎵 <b>TikTok</b>: вышло 6 роликов
— <a href="https://www.tiktok.com/@bak_dar/video/7714169157687856385">3 лайфхака для Claude Code</a>
— <a href="https://www.tiktok.com/@bak_dar/video/7714204769459539252">я всегда хейтила автоматизации</a>
— <a href="https://www.tiktok.com/@bak_dar/video/7714242919259000072">Скинь исходник — получи ролик</a>
— <a href="https://www.tiktok.com/@bak_dar/video/7714369426316856596">Парадокс: с нейросетями работы стало больше</a>
— <a href="https://www.tiktok.com/@bak_dar/video/7714370402096631048">Вещи, которые бесят в вайб-кодинге</a>
— <a href="https://www.tiktok.com/@bak_dar/video/7714370951160466706">Нейросеть написала про вас</a>

▶️ <b>YouTube</b>: вышло 6 роликов
— <a href="https://www.youtube.com/shorts/dsVX5nUT53s">3 лайфхака для Claude Code</a>
— <a href="https://www.youtube.com/shorts/-3_Fc2bTcWA">я всегда хейтила автоматизации</a>
— <a href="https://www.youtube.com/shorts/WIQb0rzdyWo">Скинь исходник — получи ролик</a>
— <a href="https://www.youtube.com/watch?v=7NsXj8UsyWA">Парадокс: с нейросетями работы стало больше</a>
— <a href="https://www.youtube.com/watch?v=xzAtc6hxv14">Вещи, которые бесят в вайб-кодинге</a>
— <a href="https://www.youtube.com/shorts/odL4DC8CnUc">Нейросеть написала про вас</a>

📘 <b>Facebook</b>: вышло 4 ролика
— <a href="https://facebook.com/reel/1129489439703057">3 лайфхака для Claude Code</a>
— <a href="https://facebook.com/reel/4514962408754214">я всегда хейтила автоматизации</a>
— <a href="https://facebook.com/reel/1413751827496420">Скинь исходник — получи ролик</a>
— <a href="https://facebook.com/reel/1154659453704870">Нейросеть написала про вас</a>

🧵 <b>Threads</b>: вышло 3 поста
— знаете, как у меня вышел запуск на 1,1 млн?
— нейронка сама по себе не сделает.
— всё можно автоматизировать, кроме одного." — нет, проще: python3 tools/tg_send.py < knowledge/me/day-report-last.txt. Потом строку «- 02.12 итог отправлен» в knowledge/queue/progress/day-report.md.

Готово к 01:00 (предварительная оценка)

## Что уже сделано (из knowledge/queue/progress/day-report.md)
# Итог дня 24.11

Шаги: 1) getScheduledPosts из Metricool → 2) разобрать published/error/draft → 3) threads log → 4) ВК → 5) отправить в TG → 6) строка в этот файл

21:00 — получены посты из Metricool (brandId 8241890, Asia/Saigon, 24.11) — Metricool API
21:00 — разобраны статусы: 6 роликов PUBLISHED, 6 ошибок Instagram Fatal, черновики пропущены — здесь
21:00 — threads-posted.log: 0 строк за 24.11 — knowledge/me/threads-posted.log
21:00 — выкладчик.md: ВК не упомянут, только IG/TT/YT/LI — knowledge/roles/выкладчик.md
21:00 — сообщение отправлено в Telegram через tg_send.py — ОК
- 24.11 итог отправлен
ГОТОВО
22:18 — план: 1) Metricool данные 2) ВК данные 3) собрать итог 4) отправить TG 5) прогресс
22:18 — Metricool данные получены — memory
22:19 — итог 24.11 отправлен в Telegram — tg_send.py
- 24.11 итог отправлен
22:19 — ГОТОВО
22:21 — CHANGELOG дополнен: 4 файла (Telegram.tsx, PhotoPick.tsx, Instagram.tsx, test_carousel_critic.py) — knowledge/CHANGELOG.md

# Итог дня 24.11 (третий запуск)
Шаги: 1) getScheduledPosts Metricool → 2) разобрать published/draft=false → 3) ВК (недоступно) → 4) Threads из параметров → 5) записать day-report-last.txt → 6) отправить TG

23:00 — Metricool данные получены (brandId 8241890, Asia/Saigon, 24.11) — Metricool API
23:00 — разобраны: Instagram 5 PUBLISHED, TikTok 1, YouTube 1, Facebook 1, LinkedIn 1; ВК-инструмент недоступен (не в deferred tools)
23:00 — Threads 2 поста из параметров задачи
23:00 — записан day-report-last.txt — knowledge/me/day-report-last.txt
23:00 — отправлено в Telegram через tg_send.py — ОК
- 24.11 итог отправлен
ГОТОВО
- 24.11 итог отправлен (финальный, 7 IG + ВК)
- 25.11 итог отправлен вручную из чата 00:15 (фоновая задача не стартовала: очередь Claude занята «Оборванные задачи из очереди» с 19:01)
- 26.11 итог отправлен вручную из чата 27.11 (фоновая задача зависла/ничего не отправила)
- 27.11 итог отправлен (28.11 00:49, из оборванной задачи fallback)
- 28.11 итог отправлен
- 29.11 итог отправлен
- 30.11 итог отправлен
- 01.12 итог отправлен
