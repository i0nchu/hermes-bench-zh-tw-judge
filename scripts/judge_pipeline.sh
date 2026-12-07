#!/usr/bin/env bash
# 全部執行完之後：匿名化 → 自動評分 → 組 Hydrogen 評審包 → 組人工盲測 gallery。
#   bash scripts/judge_pipeline.sh
# 之後的步驟（Hydrogen 評審、人工評分、彙整）見 RUNBOOK.md 第 6–8 節。
source "$(dirname "$0")/lib.sh"
bench_activate
PY="$BENCH_VENV/bin/python"
B="$BENCH_ROOT"
[[ -d "$B/anon" && -n "$(ls -A "$B/anon" 2>/dev/null)" && "${FORCE:-0}" != 1 ]] && \
  die "$B/anon 已有內容。重新匿名化會產生新代號、作廢已收到的評分；確定要重來請加 FORCE=1"
ANON_FORCE=(); [[ "${FORCE:-0}" == 1 ]] && ANON_FORCE=(--force)
"$PY" "$SCRIPTS_DIR/anonymize.py" --runs-root "$B/runs" --out "$B/anon" --key "$B/anon_key.json" \
  --models "$JUDGE_KIT/profile/models.json" "${ANON_FORCE[@]}"
"$PY" "$JUDGE_KIT/graders/grade_all.py" --exam-repo "$EXAM_REPO" --anon-root "$B/anon" --force
"$PY" "$JUDGE_KIT/hydrogen/build_packets.py" --exam-repo "$EXAM_REPO" --anon-root "$B/anon" --out "$B/packets"
"$PY" "$JUDGE_KIT/human/build_gallery.py" --packets "$B/packets" --out "$B/human"
log "完成。Hydrogen 評審包：$B/packets；人工盲測：$B/human；解碼表（SRE 保管）：$B/anon_key.json"
