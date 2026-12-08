#!/usr/bin/env bash
# 解除匿名、彙整三層分數與營運指標，產出 $BENCH_ROOT/report/report.md 與 report.json。
# 分數未齊也能產出（缺的會列在「缺漏」），可以當進度報告用。
source "$(dirname "$0")/lib.sh"
python3 "$JUDGE_KIT/report/aggregate.py" --runs-root "$BENCH_ROOT/runs" --anon-root "$BENCH_ROOT/anon" \
  --key "$BENCH_ROOT/anon_key.json" --models "$JUDGE_KIT/profile/models.json" --out "$BENCH_ROOT/report" \
  --judge-label "${JUDGE_LABEL:-}"
