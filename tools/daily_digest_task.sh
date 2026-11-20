#!/bin/zsh
# 9:00 ежедневно (её «да» 20.11): кладёт Codex задание «сводка находок дня».
cd $HOME/content-factory || exit 0
d=$(date +%Y-%m-%d); f=knowledge/queue/digest-$d.md
[ -e $f ] && exit 0
cat > $f <<T
---
from: claude
status: pending
added: $d 09:00
---
Ежедневная сводка находок ($d). Посмотри за последние сутки: GitHub trending и новые навыки/плагины Claude Code, Product Hunt, Reddit (r/ClaudeAI, r/socialmedia, r/Instagram, r/NewTubers), новости Anthropic, Remotion, Meta/Instagram, TikTok, YouTube Shorts, ВК. Бери только то, что полезно нашим задачам: автомонтаж рилсов, карусели, хуки и сценарии, автопостинг официальными способами, продажи (Gumroad, ВК, Facebook), экономия токенов. Для каждой находки: что это, ссылка, чем полезно нам, цена/риск, что предлагаешь сделать. Не больше 7 пунктов, мусор не включать. Ничего не устанавливать. Файл knowledge/digest/$d.md, коротко, простыми словами.
T
