---
from: claude
status: done
added: 2026-11-25 18:20
started: 2026-11-25 18:51
exit: 0
---
Три сторожа по разбору ошибок 25.11 (knowledge/rules/ошибки-и-защиты.md):
1) tools/threads_queue.py и tools/threads_post.py: если API Threads отвечает ошибкой аккаунта (отключён/заблокирован/токен недействителен, коды 190/10/OAuthException, «disabled», «suspended») — создать knowledge/queue/threads-paused.flag с причиной и датой и один раз отправить ей уведомление через tools/notify_phone.sh. Тест — на подменённом ответе.
2) tools/queue_watch.py (launchd раз в 15 мин, plist по образцу соседних local.content-factory.*): если в очереди claude_job есть задачи, но ни одна не идёт > 20 мин — или флаг .claude/limit-until стоит — строка в knowledge/queue/STATUS.md и одно уведомление ей с причиной (лимит до ЧЧ:ММ / очередь застряла) и что делаем (Codex / чат приложения). Не повторять одно и то же уведомление чаще раза в 3 ч.
3) tools/claude_job.sh перед стартом: `claude auth status` (или аналог) — записать в лог, под каким аккаунтом идёт фоновый Claude; если отличается от ожидаемого в ~/.config/factory/claude_account — строка в лог и STATUS.md.
Не правь tools/claude_job.sh, пока он запущен (pgrep -f claude_job.sh). Проверка: bash -n / python -m py_compile, check.py, CHANGELOG.
