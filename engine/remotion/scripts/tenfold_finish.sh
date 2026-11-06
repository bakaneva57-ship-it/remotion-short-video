# Довести ролик партии «как Тенфолд» после плана (6.11.2026): рендер черновика → Проверяющий (отчёт critic/<код>-<N>.txt) → балл и провалы одной сводкой.
# Запуск из engine/remotion: zsh scripts/tenfold_finish.sh <код> <номер черновика>   (композиция Tenfold-<код>, план src/tenfold/<код>.json)
# Рендеры по одному (Mac 8 ГБ): скрипт не запускать параллельно с другим рендером.
set -eu
cd "$(dirname "$0")/.." && source scripts/paths.sh
code=$1; n=$2
R=ref:instagram:unknown:dervx-dtmst
out="$RENDERS/ЧЕРНОВИКИ/$code-$n-черновик.mp4"
t0=$(date +%s)
zsh scripts/render_draft.sh "Tenfold-$code" "$code-$n" > "public/$code/render-$n.log" 2>&1 < /dev/null
t1=$(date +%s)
cd ../..
mkdir -p critic
tools/factory critic "$out" --ref $R --draft --plan "engine/remotion/src/tenfold/$code.json" > "critic/$code-$n.txt" 2>&1 < /dev/null || true
echo "$code черновик $n (рендер $((t1 - t0)) с, проверка $(( $(date +%s) - t1 )) с)"
grep -E "Проверяющий|✗" "critic/$code-$n.txt"
