#!/bin/zsh
# Ставит сторож чистовиков как службу macOS (t-final-button, её «да» 15.11): `factory video finals --loop` живёт без чата и после перезагрузки.
# Запуск: zsh tools/install_finals_agent.sh      Убрать: launchctl unload ~/Library/LaunchAgents/local.content-factory.finals.plist && rm тот же файл
P=~/Library/LaunchAgents/local.content-factory.finals.plist
mkdir -p ~/Library/Logs/content-factory ~/Library/LaunchAgents
cat > $P <<X
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>local.content-factory.finals</string>
  <key>ProgramArguments</key><array><string>/bin/zsh</string><string>-lc</string><string>cd \$HOME/content-factory &amp;&amp; exec tools/factory video finals --loop</string></array>
  <key>RunAtLoad</key><true/><key>KeepAlive</key><true/><key>ThrottleInterval</key><integer>300</integer>
  <key>StandardOutPath</key><string>$HOME/Library/Logs/content-factory/finals.log</string>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/content-factory/finals.log</string>
</dict></plist>
X
launchctl unload $P 2>/dev/null; launchctl load $P && sleep 3 && pgrep -fl "video finals" && echo "сторож чистовиков работает"
