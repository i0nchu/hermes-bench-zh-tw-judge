#!/usr/bin/env bash
# 顯示目前進度與下一步。只讀不寫，隨時可以執行。
#   bash scripts/status.sh [--json]
source "$(dirname "$0")/lib.sh"
exec python3 "$SCRIPTS_DIR/status.py" --bench-root "$BENCH_ROOT" --exam-repo "$EXAM_REPO" \
  --base-sha "${BASE_SHA:-}" --venv "$BENCH_VENV" --repeats "$REPEATS" --judge-cmd "${JUDGE_CMD:-}" "$@"
