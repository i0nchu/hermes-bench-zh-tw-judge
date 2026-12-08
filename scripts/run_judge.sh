#!/usr/bin/env bash
# LLM 評審：把評審包交給 bench.env 的 JUDGE_CMD，收回分數並驗證。沒有設定 JUDGE_CMD 時只列出待評清單。
#   bash scripts/run_judge.sh            # 評所有還沒通過的
#   bash scripts/run_judge.sh --list     # 只列清單
#   bash scripts/run_judge.sh --task task2 [--force]
source "$(dirname "$0")/lib.sh"
bench_activate
exec "$BENCH_VENV/bin/python" "$JUDGE_KIT/judge/run_judge.py" \
  --packets "$BENCH_ROOT/packets" --anon-root "$BENCH_ROOT/anon" \
  --cmd "${JUDGE_CMD:-}" --mode "${JUDGE_MODE:-packet}" --timeout "${JUDGE_TIMEOUT:-1800}" \
  --retries "${JUDGE_RETRIES:-1}" --label "${JUDGE_LABEL:-}" "$@"
