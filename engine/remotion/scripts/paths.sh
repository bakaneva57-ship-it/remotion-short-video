# Пути завода для shell-скриптов: `source "$(dirname "$0")/paths.sh"`. Те же значения, что в paths.py.
ENGINE="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)"
FACTORY="${FACTORY_ROOT:-$(cd "$ENGINE/../.." && pwd)}"
KNOWLEDGE="$FACTORY/knowledge"
PROJECTS="$FACTORY/projects"
RENDERS="${FACTORY_RENDERS:-$HOME/Movies/Ролики}"
EXCHANGE="${FACTORY_EXCHANGE:-$HOME/Library/Mobile Documents/com~apple~CloudDocs/Монтаж-обмен}"
DESKTOP_MEDIA="${FACTORY_DESKTOP_MEDIA:-$HOME/Desktop/монтаж}"
