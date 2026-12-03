#!/bin/bash
# Очередь фоновых задач и их сроки (местное время).
cd ~/content-factory || exit 1

show_job(){
  local name="$1" due
  if [ -s ".claude/job-due/$name" ]; then
    IFS= read -r due <".claude/job-due/$name"
  fi
  printf '  %s%s · готово к %s\n' "$2" "$name" "${due:-не указано}"
}

show_markers(){
  local marker pid name
  for marker in "$1"/*; do
    [ -f "$marker" ] || continue
    IFS= read -r pid <"$marker"
    kill -0 "$pid" 2>/dev/null || continue
    name=${marker##*/}
    name=${name%.*}
    if [ "$1" = .claude/job-slots.pending ]; then
      [ -f ".claude/job-slots/$name.$pid" ] && continue
      [ -f ".claude/job-slots.wait/$name.$pid" ] && continue
    fi
    show_job "$name" "$2"
  done
}

echo "Идёт сейчас:"
show_markers .claude/job-slots
echo "Ждут (приоритетные первыми):"
show_markers .claude/job-slots.wait '[приоритет] '
show_markers .claude/job-slots.pending
# До обновления обёртки обычные ожидающие существовали только как процессы.
while read -r pid shell script name rest; do
  case "$shell:$script" in
    bash:*claude_job.sh|*/bash:*claude_job.sh) ;;
    *) continue;;
  esac
  [ -n "$name" ] || continue
  [ -f ".claude/job-slots/$name.$pid" ] && continue
  [ -f ".claude/job-slots.wait/$name.$pid" ] && continue
  [ -f ".claude/job-slots.pending/$name.$pid" ] && continue
  # У старой обёртки вспомогательные процессы тоже могли иметь то же имя.
  printf '%s\n' "$name"
done < <(pgrep -fl 'claude_job[.]sh' 2>/dev/null) | sort -u | while IFS= read -r name; do
  for marker in .claude/job-slots/"$name".* .claude/job-slots.wait/"$name".* .claude/job-slots.pending/"$name".*; do
    [ -f "$marker" ] && kill -0 "$(cat "$marker")" 2>/dev/null && continue 2
  done
  show_job "$name"
done
