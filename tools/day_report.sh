#!/bin/bash
# Итог дня в Telegram в 00:00 (её слова 24.11, повторяла дважды): по каждой соцсети — какие ролики ВЫШЛИ сегодня, по названиям.
# ЭТАЛОН ФОРМАТА — отчёт 24.11 22:33 (её «делай так всегда!»): эмодзи сети, «вышло N роликов», названия списком ссылками.
# Что не вышло — НЕ писать. Планы на завтра — НЕ писать. Metricool и Postmypost читаются через MCP: короткий вызов Claude, отдельный слот (2).
# ПРАВИЛО 25.11 (её «чтобы мне в тг всегда самая актуальная инфа присылалась»): любое сообщение «что вышло» в Telegram строится ТОЛЬКО из свежих вызовов Metricool/Postmypost/vk_post list в момент отправки; plan.json, память и старые файлы как источник «вышло» запрещены. Единственный отправитель итога дня — этот скрипт.
cd ~/content-factory || exit 1
DAY=${DAY:-$(date -v-1M +%F)}; D=$(date -j -f %F "$DAY" +%d.%m)
TH=$(python3 -c "
import json;d=json.load(open('knowledge/threads.json'))
ps=[p for p in d['posts'] if str(p.get('posted_at') or p.get('published_at') or '').startswith('$DAY')]
print('; '.join('«'+p.get('text','').split(chr(10))[0][:50]+'»' for p in ps) or '-')")
P="Итог дня $D для Даши в Telegram.
Данные:
- Metricool: mcp__metricool__getScheduledPosts (brandId 8241890, timezone Asia/Saigon, from ${DAY}T00:00:00+07:00 to ${DAY}T23:59:59+07:00). Берёшь только посты с датой $DAY, draft=false, и только провайдеров со status PUBLISHED.
- ВК (вышедшие = строки «вышел», ссылка рядом):
$(python3 tools/vk_post.py list $DAY)
- Threads (текстовые посты), вышли сегодня: $TH
Название ролика = youtube/tiktok title, иначе первые 5–6 слов подписи.
Формат СТРОГО такой (красиво, её образец 24.11), сеть без вышедшего пропусти, порядок сетей этот:
📊 <b>Итог дня $D</b>

📸 <b>Instagram</b>: вышло N роликов
— <a href=\"publicUrl\">название</a>
— <a href=\"publicUrl\">название</a>

🎵 <b>TikTok</b>: вышло N …
▶️ <b>YouTube</b>: вышло N …
📘 <b>Facebook</b>: вышло N …
💼 <b>LinkedIn</b>: вышло N …
🟦 <b>ВК Клипы</b>: вышло N … (ссылка из posts[].url)
🧵 <b>Threads</b>: вышло N постов, ниже названия
Пустая строка между сетями. Слово «ролик» склоняй (1 ролик, 2 ролика, 5 роликов).
НЕ писать: что не вышло, ошибки, планы, завтра, советы. Если вообще ничего не вышло — одна строка «Итог $D: сегодня ничего не вышло».
ОБЯЗАТЕЛЬНО вызови оба MCP-инструмента заново (не по памяти). Запиши текст в knowledge/me/day-report-last.txt, затем отправь: python3 tools/tg_send.py \"$(cat knowledge/me/day-report-last.txt)\" — нет, проще: python3 tools/tg_send.py < knowledge/me/day-report-last.txt. Потом строку «- $D итог отправлен» в knowledge/queue/progress/day-report.md."
CF_MAX_JOBS=2 CF_TOOLS="mcp__metricool__getScheduledPosts;mcp__efe7a72b-c6be-491f-a19f-1d2ccd845a30__list_publications;Read;Bash(python3 tools/tg_send.py:*);Write(knowledge/me/day-report-last.txt);Edit(knowledge/queue/progress/day-report.md);Write(knowledge/queue/progress/day-report.md)" exec tools/claude_job.sh day-report "$P"
