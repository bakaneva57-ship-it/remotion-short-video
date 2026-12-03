#!/bin/bash
# Строка состояния Claude Code (22.11, её «да»): модель, заполненность чата, лимит 5 ч, свободно на диске.
j=$(cat)
m=$(echo "$j" | jq -r '.model.display_name // "?"')
c=$(echo "$j" | jq -r '(.context_window.used_percentage // empty) | floor | tostring + "%"' 2>/dev/null)
l=$(echo "$j" | jq -r '(.rate_limits.five_hour.used_percentage // empty) | floor | tostring + "%"' 2>/dev/null)
d=$(df -g / | tail -1 | awk '{print $4}')
echo "$m · чат ${c:-?} · лимит 5ч ${l:-?} · диск ${d} ГБ"
