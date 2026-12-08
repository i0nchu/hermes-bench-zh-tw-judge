#!/usr/bin/env bash
# 跑完整矩陣：所有模型 × 四題，每一輪內的順序隨機（避免固定順序造成的系統性偏差，例如機器溫度、快取）。
#   bash scripts/run_matrix.sh [重複次數=bench.env 的 REPEATS] [只跑這些模型…]
# 已有結果的 (模型, 輪, 題) 會跳過，所以中斷後直接重跑同一個指令即可續跑。
source "$(dirname "$0")/lib.sh"
REPEATS="${1:-$REPEATS}"; shift || true
if [[ $# -gt 0 ]]; then MODELS=("$@"); else mapfile -t MODELS < <(model_slugs); fi
mkdir -p "$BENCH_ROOT/runs"
ORDER_LOG="$BENCH_ROOT/runs/matrix_order.log"
for ((r = 1; r <= REPEATS; r++)); do
  mapfile -t JOBS < <(for m in "${MODELS[@]}"; do for t in task1 task2 task3 task4; do echo "$m $t"; done; done | shuf)
  for job in "${JOBS[@]}"; do
    read -r m t <<< "$job"
    if [[ -f "$BENCH_ROOT/runs/$m/r$r/$t/meta.json" ]]; then log "skip $m r$r $t（已有結果）"; continue; fi
    echo "$(date '+%F %T') r$r $m $t" >> "$ORDER_LOG"
    bash "$SCRIPTS_DIR/run_task.sh" "$m" "$t" "$r" || log "WARN：$m r$r $t 執行失敗，繼續下一題（見 $BENCH_ROOT/runs/$m/r$r/$t）"
  done
done
log "矩陣完成。下一步：bash scripts/judge_pipeline.sh"
