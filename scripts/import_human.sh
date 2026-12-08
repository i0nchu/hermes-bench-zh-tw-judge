#!/usr/bin/env bash
# 匯入人工盲測分數並驗證。
#   bash scripts/import_human.sh [CSV 路徑，預設 $BENCH_ROOT/human/human_scores.csv]
source "$(dirname "$0")/lib.sh"
CSV="${1:-$BENCH_ROOT/human/human_scores.csv}"
python3 "$JUDGE_KIT/report/import_human.py" --csv "$CSV" --anon-root "$BENCH_ROOT/anon"
python3 "$JUDGE_KIT/report/validate_scores.py" --anon-root "$BENCH_ROOT/anon" --layer human
