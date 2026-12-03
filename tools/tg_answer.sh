#!/bin/bash
# Мгновенный ответ Claude на её сообщение в боте (её «да» 23.11).
# Запускает tg_listen.py на каждое сообщение. Второй аккаунт (~/.claude-b), Sonnet, по одному ответу за раз,
# НЕ через очередь claude_job.sh: лёгкая задача, рендер не грузит. Тяжёлое ответчик сам ставит в claude_job.sh.
cd "$HOME/content-factory" || exit 1
MSG="$1"; LOCK=.claude/tg-answer.lock; LOG=$HOME/Library/Logs/content-factory/tg-answer.log
while ! mkdir "$LOCK" 2>/dev/null; do sleep 5; done; trap 'rmdir "$LOCK"' EXIT
CFG=$HOME/.claude-b; [ -d "$CFG" ] || CFG=$HOME/.claude
echo "$(date '+%d.%m %H:%M') ← $MSG" >> "$LOG"
ask(){ env CLAUDE_CONFIG_DIR="$1" /usr/local/bin/claude -p --model sonnet --permission-mode auto "Ты — Claude контент-завода, отвечаешь Даше в Telegram. Её сообщение: «$MSG».
Правила: CLAUDE.md и блок «ГЛАВНОЕ» в knowledge/rules/договорённости.md. Не удалять, не тратить деньги.
1) Сразу (в первые 30 секунд) отправь короткий ответ: python3 tools/tg_send.py \"<текст>\" — что понял и что делаешь.
2) Короткое (до ~10 минут: ответ на вопрос, статус, правка файла, пост в очередь) — сделай сам. Длинное (монтаж, рендер, партия) — поставь tools/claude_job.sh <имя> \"<промпт>\" и скажи, когда готово.
3) Её решение — строкой в договорённости.
4) Итог отправь через tools/tg_send.py по шаблону: ✅ Сделано / ⏳ В работе — готово к ЧЧ:ММ / 🙋 Нужно от тебя (или «ничего»). Пустая строка между разделами, по-русски, простыми словами.
5) В knowledge/queue/telegram-inbox.md поменяй status: new на status: done у этого сообщения.
6) Без имён файлов и внутренних слов. Только выводы и что ей сделать."
}
# Лимит одного аккаунта → отвечает другой (её вопрос 23.11)
OUT=$(ask "$CFG" 2>&1); echo "$OUT" >> "$LOG"
if echo "$OUT" | grep -qiE "usage limit|limit reached|rate limit|hit your limit"; then
  ALT=$HOME/.claude; [ "$CFG" = "$ALT" ] && ALT=$HOME/.claude-b
  echo "лимит $CFG → $ALT" >> "$LOG"; ask "$ALT" >> "$LOG" 2>&1 || python3 tools/tg_send.py "🛑 У обоих аккаунтов Claude кончился лимит. Твоё сообщение сохранено, отвечу, как только лимит вернётся."
fi
