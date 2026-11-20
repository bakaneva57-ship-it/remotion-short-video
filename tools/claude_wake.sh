#!/bin/zsh
# Будильник Claude (20.11, её «да»): раз в 30 мин. Если открытого чата Claude нет,
# а Codex закончил задания после прошлого пробуждения — запускает Claude без окна
# (режим auto, те же правила дома) доделать хвосты по HANDOFF. Один запуск за раз.
H=$HOME/content-factory; S=$H/.claude/wake-stamp; L=$H/.claude/wake.lock
cd $H || exit 0
[ -e $L ] && kill -0 $(cat $L) 2>/dev/null && exit 0
pgrep -qf "claude.*(vscode|--resume|^claude$)" && pgrep -qx claude && exit 0   # она в чате — не мешать
[ -e $S ] || touch -t 202611200000 $S
new=$(find knowledge/queue -name '0*.md' -newer $S -exec grep -l '^status: done' {} + 2>/dev/null)
[ -z "$new" ] && exit 0
echo $$ > $L; touch $S
/usr/local/bin/claude -p --permission-mode auto "Будильник: Codex закончил задания: $new. Работай по CLAUDE.md: прочитай последний HANDOFF, приими результаты Codex (картинки, проверки, Критик), поставь Codex следующие задания, обнови HANDOFF и CHANGELOG, закоммить. Без трат, установок, удалений и публикаций." >> $HOME/Library/Logs/content-factory/claude-wake.log 2>&1
rm -f $L
