#!/bin/bash
# Обёртка для фоновых запусков Claude (21.11, её «да, настрой»).
# Использование: tools/claude_job.sh <имя-задачи> "<промпт>"
#  1) по одному фоновому Claude за раз (CF_MAX_JOBS, по умолчанию 1), модель Sonnet (CF_MODEL), см. knowledge/rules/models.md — остальные ждут очереди;
#  2) если лимит уже кончился (флаг .claude/limit-until) — не запускает впустую;
#  3) каждая задача ведёт свой PROGRESS-файл; при обрыве по лимиту пишет передачу
#     в knowledge/queue/limit/<имя>.md и, если задан CF_FALLBACK_CMD, отдаёт её другому агенту.
# Срок в местном времени: CF_DUE=ЧЧ:ММ; при отсутствии — оценка +60 минут.
# Необязательно: CF_DIR — папка запуска Claude (по умолчанию дом); CF_TOOLS — список --allowedTools через «;» (по умолчанию все в режиме auto).
# 25.11: bash читает скрипт по ходу работы — правка файла (Codex 400) ломала уже запущенные задачи. Работаем с копии.
if [ -z "$CF_JOB_COPY" ]; then C=$(mktemp -t cfjob) && cp "$0" "$C" && CF_JOB_COPY="$C" exec bash "$C" "$@"; fi
JOB_COPY=$CF_JOB_COPY; unset CF_JOB_COPY  # дочерние перезапуски снова делают свою копию
H=$HOME/content-factory; cd "$H" || exit 1
NAME="$1"; PROMPT="$2"; if [ -z "$NAME" ] || [ -z "$PROMPT" ]; then echo "нужно: имя и промпт"; exit 2; fi
case "$NAME" in */*|.|..|.*|*[[:space:]]*) echo "имя задачи должно быть одним именем файла"; exit 2;; esac
if [ -n "$CF_DUE" ] && [[ ! "$CF_DUE" =~ ^([01][0-9]|2[0-3]):[0-5][0-9]$ ]]; then
  echo "CF_DUE: ожидается время ЧЧ:ММ (00:00–23:59)" >&2
  exit 2
fi
MAX=${CF_MAX_JOBS:-1}; MODEL=${CF_MODEL:-sonnet}; SLOTS=$H/.claude/job-slots; FLAG=$H/.claude/limit-until
[ -z "$CF_FALLBACK_CMD" ] && [ -z "$CLAUDE_CONFIG_DIR" ] && [ ! -f "$H/.claude/fallback-off" ] && [ -d "$HOME/.claude-b" ] && CF_FALLBACK_CMD="env CLAUDE_CONFIG_DIR=$HOME/.claude-b /usr/local/bin/claude -p --model sonnet --permission-mode auto" && CF_FALLBACK_DIR="$HOME/.claude-b"  # второй аккаунт Claude (21.11)
LOG=$HOME/Library/Logs/content-factory/claude-job.log; mkdir -p "$SLOTS" knowledge/queue/limit "$(dirname "$LOG")"
PROG=knowledge/queue/progress/$NAME.md; mkdir -p "$(dirname "$PROG")"
# 28.11 замок: одна задача = один процесс (было ~10 копий night-work, мешали друг другу). Имя без -fallback — общий замок.
LOCK=".claude/job-locks/${NAME%-fallback}.lock"; mkdir -p .claude/job-locks
if [ -f "$LOCK" ] && kill -0 "$(cat "$LOCK")" 2>/dev/null; then echo "$(date '+%d.%m %H:%M') [$NAME] уже идёт (pid $(cat "$LOCK")) — второй запуск не нужен" >>"${LOG:-/dev/null}"; exit 0; fi
echo $$ >"$LOCK"; trap 'rm -f "$LOCK"' EXIT
log(){ echo "$(date '+%d.%m %H:%M') [$NAME] $*" >>"$LOG"; }

ROLE=
[ -r "$H/tools/roles_map.txt" ] || { log "карта ролей недоступна"; exit 1; }
while IFS='|' read -r pattern role; do
  case "$pattern" in ''|\#*) continue;; esac
  if [[ "$NAME" == $pattern ]]; then
    ROLE="knowledge/roles/$role.md"
    break
  fi
done <"$H/tools/roles_map.txt"
ROLE_TEXT=
if [ -n "$ROLE" ]; then
  ROLE_TEXT=$(cat "$ROLE") || { log "не удалось прочитать роль $ROLE"; exit 1; }
fi

DUE_DIR=$H/.claude/job-due
PENDING=$SLOTS.pending
mkdir -p "$DUE_DIR" "$PENDING" || exit 1
write_due(){
  local tmp
  tmp=$(mktemp "$DUE_DIR/.due.XXXXXX") || return 1
  printf '%s\n' "$DUE" >"$tmp" && mv -f "$tmp" "$DUE_DIR/$NAME"
}
DUE=${CF_DUE:-$(date -v+60M '+%H:%M')}
write_due || exit 1
if [ -z "$CF_DUE" ]; then
  log "CF_DUE не задан: предварительно готово к $DUE, оценка будет уточнена при старте"
fi
WAIT=$SLOTS.wait
trap 'rm -f "$PENDING/$NAME.$$" "$WAIT/$NAME.$$" "$SLOTS/$NAME.$$"' EXIT
echo $$ >"$PENDING/$NAME.$$" || exit 1

task_context(){
  printf 'SMART. Исполнитель: Claude (%s). Готово к %s по местному времени (%s). Статус и результаты: %s. В плане и каждом статусе укажи конкретный результат, критерий готовности, исполнителя, где смотреть и срок. К этому времени запиши результат либо текущий статус. Если её работа ждёт твоего результата, поставь эту часть первой. При конфликте приоритетов уточни у неё. Новое правило сразу внеси в файл ответственной роли.\n' \
    "$MODEL" "$DUE" "$1" "$PROG"
  if [ -n "$ROLE_TEXT" ]; then
    printf '\nИнструкция роли (%s)\n%s\n' "$ROLE" "$ROLE_TEXT"
  fi
}

handoff(){  # $1 — причина
  f=knowledge/queue/limit/$NAME.md
  { echo "status: open"; echo "причина: $1 ($(date '+%d.%m %H:%M'))"; echo
    echo "## Задача"; echo "$PROMPT"; echo
    echo "Готово к $DUE (${DUE_KIND:-предварительная оценка})"; echo
    echo "## Что уже сделано (из $PROG)"; cat "$PROG" 2>/dev/null || echo "(записей нет)"; } >"$f"
  log "передача → $f"
  if [ -n "$CF_FALLBACK_CMD" ]; then
    FB_PROMPT="Продолжи задачу из файла $f с места, где остановились. Работай по CLAUDE.md/AGENTS.md. Дописывай шаги в $PROG."
    if [ -n "$CF_FALLBACK_DIR" ]; then
      # 24.11: запасной аккаунт тоже строго по одному и монтаж первым — через ту же очередь claude_job.sh
      log "отдаю запасному агенту через очередь: ${NAME}-fallback"
      CLAUDE_CONFIG_DIR="$CF_FALLBACK_DIR" CF_FALLBACK_CMD="" CF_FALLBACK_DIR="" \
        bash "$H/tools/claude_job.sh" "${NAME}-fallback" "$FB_PROMPT" >>"$LOG" 2>&1 &
    else
      log "отдаю запасному агенту напрямую: $CF_FALLBACK_CMD"
      $CF_FALLBACK_CMD "$FB_PROMPT

$(task_context "${DUE_KIND:-предварительная оценка}")" >>"$LOG" 2>&1 &
    fi
    sed -i '' 's/^status: open/status: taken-by-fallback/' "$f"
  fi
}

# лимит уже кончился? — не жечь запуск
# 25.11 её «да» (пункт 2): у запасного аккаунта свой флаг лимита — раньше он видел флаг основного и сразу выходил, задача пропадала.
[ -n "$CLAUDE_CONFIG_DIR" ] && FLAG="$FLAG-$(basename "$CLAUDE_CONFIG_DIR")"
# Лимит кончился: если есть запасной — отдать ему; если нет — НЕ выходить, а дождаться сброса и продолжить по $PROG.
if [ -f "$FLAG" ] && [ "$(date +%s)" -lt "$(cat "$FLAG")" ]; then
  if [ -n "$CF_FALLBACK_CMD" ]; then handoff "лимит Claude ещё не обновился"; exit 0; fi
  log "лимит: жду сброса до $(date -r "$(cat "$FLAG")" '+%H:%M'), потом продолжу"
  while [ -f "$FLAG" ] && [ "$(date +%s)" -lt "$(cat "$FLAG")" ]; do sleep 60; done
  [ -s "$PROG" ] && PROMPT="$PROMPT

ПРОДОЛЖЕНИЕ после лимита: часть уже сделана — читай $PROG и продолжай с первого незаконченного шага."
fi

# приоритет монтажа (её решение 23.11): задачи монтажа ждут в $SLOTS.wait, остальные не берут слот, пока там кто-то есть
mkdir -p "$WAIT"; PRIO=0
echo "$NAME" | grep -qiE 'монтаж|черновик|чистовик|юджиси|yujisi|ролик|выкладчик' && PRIO=1
# 25.11 её правило приоритета: задача, от которой зависит её работа прямо сейчас, — CF_PRIO=1 (наравне с монтажом)
[ "${CF_PRIO:-0}" = 1 ] && PRIO=1
[ $PRIO = 1 ] && echo $$ >"$WAIT/$NAME.$$"
# очередь: ждём свободный слот (освобождаем слоты умерших процессов)
while :; do
  for w in "$WAIT"/*; do [ -e "$w" ] && ! kill -0 "$(cat "$w")" 2>/dev/null && rm -f "$w"; done
  [ $PRIO = 0 ] && [ -n "$(ls "$WAIT")" ] && { sleep $(( 30 + RANDOM % 30 )); continue; }
  for s in "$SLOTS"/*; do [ -e "$s" ] && ! kill -0 "$(cat "$s")" 2>/dev/null && rm -f "$s"; done
  # 24.11: защёлка, оставшаяся после перезагрузки/убитого процесса (23:56), держала всю очередь до утра — старше 2 мин снимаем
  [ -d "$SLOTS.mutex" ] && [ $(( $(date +%s) - $(stat -f %m "$SLOTS.mutex") )) -gt 120 ] && rmdir "$SLOTS.mutex" 2>/dev/null
  if mkdir "$SLOTS.mutex" 2>/dev/null; then   # атомарно: 7 запусков в одну секунду не проскочат вместе
    got=0; [ "$(ls "$SLOTS" | wc -l)" -lt "$MAX" ] && echo $$ >"$SLOTS/$NAME.$$" && got=1
    rmdir "$SLOTS.mutex"; [ $got = 1 ] && break
  fi
  # 24.11 её «почему ты не сказал, что не можешь?»: задача ждёт старта > 45 мин (10 мин давало ложные тревоги, пока шла соседняя задача — её жалоба 24.11 18:20) — сразу 🛑 в Telegram, один раз
  W0=${W0:-$(date +%s)}; if [ -z "$WARNED" ] && [ $(( $(date +%s) - W0 )) -gt 2700 ]; then WARNED=1
    tools/notify_phone.sh "🛑 Задача не стартует" "«$NAME» ждёт очереди больше 45 мин — очередь, похоже, застряла, Claude разберётся. Занято: $(ls "$SLOTS" | tr '\n' ' ') Ждут: $(ls "$WAIT" | tr '\n' ' ')"; log "ждёт > 45 мин — сообщил ей"; fi
  sleep $(( 30 + RANDOM % 30 ))
done
if [ -z "$CF_DUE" ]; then
  DUE=$(date -v+60M '+%H:%M')
  DUE_KIND="оценка: старт + 60 минут"
  write_due || exit 1
else
  DUE_KIND="заданный срок"
fi
rm -f "$WAIT/$NAME.$$" "$PENDING/$NAME.$$"

log "старт, модель $MODEL, готово к $DUE ($DUE_KIND)"
OUT=$(mktemp)
TOOLS=(); [ -n "$CF_TOOLS" ] && { IFS=';' read -ra T <<<"$CF_TOOLS"; TOOLS=(--allowedTools "${T[@]}"); }
# 25.11 её «почему снова эта ошибка»: batch25 написал ГОТОВО в 01:09 и 6 ч держал очередь (фоновые шеллы не дают claude -p выйти).
# Сторож: в прогрессе последняя строка ГОТОВО и файл не менялся 15 мин → закрыть этот claude, очередь идёт дальше.
# 27.11 её «постоянно что-то зависает и блокирует задачи»: жёсткий срок на любой фоновый запуск (CF_MAX_MIN, по умолчанию 90 мин).
# Дольше — закрыть, записать передачу в knowledge/queue/limit/ (её подхватят «Оборванные задачи»), очередь идёт дальше. Ей не писать.
T0=$(date +%s); MAXS=$(( ${CF_MAX_MIN:-90} * 60 ))
( while sleep 120; do
    if [ $(( $(date +%s) - T0 )) -ge $MAXS ]; then
      pkill -f "claude -p.*$PROG" && log "сторож: дольше ${CF_MAX_MIN:-90} мин — закрыт, продолжение в очередь"
      printf 'status: open\n# %s — снята по сроку %s\n\n## Задача\nПродолжить по %s с места, где остановилась. Исходное задание:\n%s\n' "$NAME" "$(date '+%d.%m %H:%M')" "$PROG" "$PROMPT" > "knowledge/queue/limit/$NAME.md"
      break
    fi
    [ -f "$PROG" ] || continue
    [ "$(stat -f %m "$PROG")" -ge "$T0" ] || continue  # 27.11: «ГОТОВО» от прошлого запуска не считается (закрывало новый через 2 мин)
    tail -1 "$PROG" | grep -q "ГОТОВО" || continue
    [ $(( $(date +%s) - $(stat -f %m "$PROG") )) -ge 900 ] || continue
    pkill -f "claude -p.*$PROG" && log "сторож: ГОТОВО >15 мин, процесс висел — закрыт"; break
  done ) & WD=$!
( cd "${CF_DIR:-$H}" && /usr/local/bin/claude -p --model "$MODEL" --permission-mode auto "$PROMPT

$(task_context "$DUE_KIND")

ПРОГРЕСС (обязательно): после каждого законченного шага дописывай одну строку в $PROG: «ЧЧ:ММ — что сделано — где лежит». Первая строка — план шагов. Перед «ГОТОВО» обязательно: python3 tools/verify_ready.py <каждый готовый ролик или папка карусели> и вставь его вывод в $PROG; если там «НЕ ГОТОВО» — не пиши ГОТОВО, а исправь. Последняя строка при завершении — «ГОТОВО». Лимит может оборвать тебя в любой момент: следующий исполнитель продолжит только по этому файлу." "${TOOLS[@]}" ) 2>&1 | tee "$OUT" >>"$LOG"

parse_limit_reset(){
  python3 - "$@" <<'PY'
from datetime import datetime, timedelta
import re
import sys

months = "jan feb mar apr may jun jul aug sep oct nov dec".split()
pattern = re.compile(
    r"\bresets\s+(?:(?P<month>" + "|".join(months) + r")\s+"
    r"(?P<day>[0-9]{1,2})\s+at\s+)?"
    r"(?P<hour>0?[1-9]|1[0-2])(?::(?P<minute>[0-5][0-9]))?"
    r"(?P<period>am|pm)\b",
    re.IGNORECASE,
)
now = datetime.fromtimestamp(int(sys.argv[2])) if len(sys.argv) > 2 else datetime.now()
with open(sys.argv[1], encoding="utf-8", errors="replace") as output:
    for line in output:
        match = pattern.search(line)
        if match:
            break
    else:
        sys.exit(1)

hour = int(match["hour"]) % 12 + 12 * (match["period"].lower() == "pm")
reset = now.replace(hour=hour, minute=int(match["minute"] or 0), second=0, microsecond=0)
if match["month"]:
    month = months.index(match["month"].lower()) + 1
    day = int(match["day"])
    year = now.year + ((month, day) < (now.month, now.day))
    try:
        reset = reset.replace(year=year, month=month, day=day)
    except ValueError:
        sys.exit(1)
elif reset < now:
    reset += timedelta(days=1)

print(int(reset.timestamp()))
PY
}

if grep -qiE "hit your (5-hour )?limit|out of extra usage|usage limit" "$OUT"; then
  # При неизвестном времени сброса ждём час. В обоих случаях добавляем две минуты.
  T=$(parse_limit_reset "$OUT" 2>/dev/null)
  echo $(( ${T:-$(( $(date +%s) + 3600 ))} + 120 )) >"$FLAG"
  log "оборвано лимитом"; handoff "кончился лимит Claude"; [ -z "$CF_FALLBACK_CMD" ] && { log "перезапуск после сброса лимита"; ( sleep 5; bash "$H/tools/claude_job.sh" "$NAME" "$PROMPT" >>"$LOG" 2>&1 ) & }; [ -n "$CF_FALLBACK_CMD" ] && LT="Лимит: задача передана второму аккаунту" || LT="🛑 Работа встала: лимит основного аккаунта, запасной $( [ -n "$CLAUDE_CONFIG_DIR" ] && echo "тоже в лимите" || echo "выключен флагом .claude/fallback-off" )"; tools/notify_phone.sh "$LT" "Задача «$NAME» передана ${CF_FALLBACK_CMD:+второму аккаунту}${CF_FALLBACK_CMD:-в очередь knowledge/queue/limit}. Что сделано: $PROG"
else
  rm -f "$FLAG"; log "конец"
fi
kill $WD 2>/dev/null; rm -f "$OUT"
