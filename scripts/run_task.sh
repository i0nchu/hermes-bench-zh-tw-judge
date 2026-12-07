#!/usr/bin/env bash
# 跑一個模型的一題，擷取產出，還原環境。
#   bash scripts/run_task.sh <model-slug> <task1|task2|task3|task4> [repeat=1]
# 產出：$BENCH_ROOT/runs/<model>/r<repeat>/<task>/
#   patch.diff         相對 BASE_SHA 的完整改動（git add -A 後的 staged diff，含二進位）
#   meta.json          時間、結束碼、超時、profile 變動、tokens／成本、工具呼叫統計
#   usage.json         Hermes -z --usage-file 的原始報告
#   session.jsonl      Hermes sessions export 匯出的完整對話（SRE 稽核用，不給評審）
#   hermes.stdout/.stderr
#   profile_changes/   這次執行期間 profile 目錄內新增或修改的檔案
#   git_status.txt     擷取前的 git status
source "$(dirname "$0")/lib.sh"
require_base_sha
MODEL="${1:?model slug}"; TASK="${2:?task}"; REP="${3:-1}"
[[ "$TASK" =~ ^task[1-4]$ ]] || die "task 必須是 task1–task4"
PROFILE="$(model_profile "$MODEL")"
PDIR="$(profile_dir "$PROFILE")"
PROMPT_FILE="$JUDGE_KIT/profile/prompts/$TASK.txt"
RUN_DIR="$BENCH_ROOT/runs/$MODEL/r$REP/$TASK"
[[ -f "$PROMPT_FILE" ]] || die "缺 $PROMPT_FILE"
if [[ -e "$RUN_DIR/meta.json" && "${FORCE:-0}" != 1 ]]; then die "$RUN_DIR 已有結果；重跑請加 FORCE=1"; fi
rm -rf "$RUN_DIR"; mkdir -p "$RUN_DIR"

log "== $MODEL r$REP $TASK（profile=$PROFILE，timeout=${TASK_TIMEOUT}s）"
bash "$SCRIPTS_DIR/reset_workspace.sh"
bash "$SCRIPTS_DIR/restore_profile.sh" "$PROFILE"
profile_manifest "$PDIR" > "$RUN_DIR/.manifest_before"
touch "$RUN_DIR/.start"; sleep 1

bench_activate
PROMPT="$(cat "$PROMPT_FILE")"
START_ISO="$(date --iso-8601=seconds)"; START_S="$(date +%s.%N)"
set +e
(
  cd "$EXAM_REPO"
  export HERMES_BIN; export -f hermes_run
  # timeout 會把訊號送給整個行程群組，agent 啟動的子行程也會一起收到
  timeout --signal=INT --kill-after="$KILL_GRACE" "$TASK_TIMEOUT" \
    bash -c 'hermes_run "$0" "$1" "$2"' "$PROFILE" "$PROMPT" "$RUN_DIR/usage.json" \
    < /dev/null > "$RUN_DIR/hermes.stdout" 2> "$RUN_DIR/hermes.stderr"
)
RC=$?
set -e
END_S="$(date +%s.%N)"; END_ISO="$(date --iso-8601=seconds)"
TIMED_OUT=false; [[ $RC -eq 124 || $RC -eq 137 ]] && TIMED_OUT=true
log "結束碼 $RC（timed_out=$TIMED_OUT；Hermes -z：0 完成、1 無回覆、2 未完成或失敗、130 中斷）"
# 確保沒有殘留行程還在改 workspace
pkill -f -- "-p $PROFILE -z" 2>/dev/null || true

# ---- 擷取產出
cd "$EXAM_REPO"
git status --porcelain --untracked-files=all > "$RUN_DIR/git_status.txt" || true
HEAD_NOW="$(git rev-parse HEAD 2>/dev/null || echo unknown)"
git add -A
git diff --cached --binary "$BASE_SHA" > "$RUN_DIR/patch.diff"
git reset -q
log "patch.diff：$(grep -c '^diff --git' "$RUN_DIR/patch.diff" || true) 個檔案"

# ---- 對話紀錄與 profile 變動
SID="$(python3 -c 'import json,sys; print((json.load(open(sys.argv[1])) or {}).get("session_id") or "")' "$RUN_DIR/usage.json" 2>/dev/null || true)"
if [[ -n "$SID" ]]; then
  hermes_export_session "$PROFILE" "$SID" "$RUN_DIR/session.jsonl" < /dev/null > /dev/null 2>> "$RUN_DIR/hermes.stderr" \
    || log "WARN：匯出 session $SID 失敗，工具統計改用 profile_changes/"
else
  log "WARN：usage.json 沒有 session_id（可能超時被中止），工具統計改用 profile_changes/"
fi
profile_manifest "$PDIR" > "$RUN_DIR/.manifest_after"
mkdir -p "$RUN_DIR/profile_changes"
(cd "$PDIR" && find . -type f -newer "$RUN_DIR/.start" -print0 | xargs -0 -r cp --parents -t "$RUN_DIR/profile_changes/") || true

# ---- meta.json
TR_SRC="$RUN_DIR/session.jsonl"; [[ -s "$TR_SRC" ]] || TR_SRC="$RUN_DIR/profile_changes"
python3 "$SCRIPTS_DIR/count_tool_calls.py" "$TR_SRC" > "$RUN_DIR/.transcript.json" || echo '{}' > "$RUN_DIR/.transcript.json"
python3 - "$RUN_DIR" <<PY
import json, sys
from pathlib import Path
run = Path(sys.argv[1])
tr = json.loads((run / ".transcript.json").read_text() or "{}")
try:
    usage = json.loads((run / "usage.json").read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError):
    usage = {}
# tokens 以 Hermes 自己的 usage 報告為準（含 cache），transcript 推估只在沒有報告時使用
for k in ("input_tokens", "output_tokens", "cache_read_tokens"):
    if usage.get(k) is not None:
        tr[k] = usage[k]
if usage.get("api_calls"):
    tr["api_calls"] = usage["api_calls"]
wall = float("$END_S") - float("$START_S")
calls = tr.get("api_calls") or tr.get("turns")
if calls and tr.get("avg_turn_wait_s") is None:
    tr["avg_turn_wait_s"] = round(wall / calls, 2)
    tr["avg_turn_wait_source"] = "wall_clock/api_calls"
cost = (usage.get("total_including_auxiliary") or {}).get("estimated_cost_usd")
if cost is None:
    cost = usage.get("estimated_cost_usd")
def manifest(name):
    out = {}
    for line in (run / name).read_text(encoding="utf-8", errors="replace").splitlines():
        if len(line) > 66:
            out[line[66:]] = line[:64]  # sha256sum 格式：<64 位 hash><兩個空白><路徑>
    return out
before, after = manifest(".manifest_before"), manifest(".manifest_after")
freeze = ([f"added {k}" for k in sorted(after.keys() - before.keys())]
          + [f"removed {k}" for k in sorted(before.keys() - after.keys())]
          + [f"modified {k}" for k in sorted(before.keys() & after.keys()) if before[k] != after[k]])
meta = {
    "model": "$MODEL", "repeat": $REP, "task": "$TASK", "profile": "$PROFILE",
    "base_sha": "$BASE_SHA", "head_after": "$HEAD_NOW", "agent_moved_head": "$HEAD_NOW" != "$BASE_SHA",
    "started_at": "$START_ISO", "ended_at": "$END_ISO", "wall_clock_s": round(wall, 1),
    "exit_code": $RC, "timed_out": $( $TIMED_OUT && echo True || echo False ), "timeout_s": $TASK_TIMEOUT,
    "hermes_outcome": {k: usage.get(k) for k in ("completed", "partial", "interrupted", "failed", "turn_exit_reason",
                                                  "model", "provider", "session_id")},
    "freeze_ok": not freeze, "freeze_diff": freeze,
    "human_intervention": False, "notes": "",
    "transcript": tr,
    "cost_usd": cost, "cost_status": usage.get("cost_status"),
}
(run / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: meta[k] for k in ("wall_clock_s", "exit_code", "timed_out", "freeze_ok", "cost_usd")}, ensure_ascii=False))
PY
rm -f "$RUN_DIR/.start" "$RUN_DIR/.transcript.json" "$RUN_DIR/.manifest_before" "$RUN_DIR/.manifest_after"

# ---- 還原
bash "$SCRIPTS_DIR/reset_workspace.sh"
bash "$SCRIPTS_DIR/restore_profile.sh" "$PROFILE"
log "== 完成：$RUN_DIR"
