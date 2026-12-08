#!/usr/bin/env bash
# 把「凍結」設定寫進 profile：關掉所有會在執行中改寫自己的機制，並統一執行參數。
#   bash scripts/apply_freeze_config.sh <profile>
# 對 bench-base 跑一次即可；各模型 profile 由 bench-base clone 而來，會繼承這些設定。
# 設定鍵以 Hermes Agent v0.23.6 的 cli-config.yaml.example 為準；升級 Hermes 後請重新核對（PROFILE.md 第 2 節）。
source "$(dirname "$0")/lib.sh"
P="${1:?用法：$0 <profile>}"
H() { hermes_cli -p "$P" "$@"; }
EXPECT=()
set_kv() { log "config set $1 = $2"; H config set "$1" "$2" >/dev/null; EXPECT+=("$1=$2"); }

# 1. 記憶：不讀也不寫 MEMORY.md／USER.md，不提醒存記憶
set_kv memory.memory_enabled false
set_kv memory.user_profile_enabled false
set_kv memory.nudge_interval 0
# 2. 技能：不提醒建立新技能；關掉回合結束後自動寫技能／記憶的背景回顧
set_kv skills.creation_nudge_interval 0
set_kv auxiliary.background_review.enabled false
# 3. 執行環境：terminal backend 由 bench.env 指定（所有模型相同），從目前目錄（考題 repo 根目錄）開始
set_kv terminal.backend "$FREEZE_TERMINAL_BACKEND"
set_kv terminal.cwd .
# 4. 執行上限：統一的工具迭代上限；28 分鐘時給 agent 一次收尾提示（硬超時 30 分鐘由 run_task.sh 控制）
set_kv agent.max_turns 500
set_kv agent.run_budget_seconds $(( TASK_TIMEOUT - 120 ))
# 5. 不在測試期間檢查更新、不送遙測
set_kv updates.check false
set_kv telemetry.shared_metrics.enabled false

# 6. 背景技能維護（curator）暫停；兩個題目用 skill 上鎖，agent 不能改
H curator pause || log "WARN：curator pause 失敗，請手動確認 \`hermes -p $P curator status\`"
for s in pitch-deck-craft deck-visual-system; do
  H curator lock "$s" || log "WARN：無法鎖定 skill $s（是否已安裝？\`hermes -p $P skills list\`）"
done
# 7. 逐項讀回核對（config get 回傳解析後的值）
bad=0
for kv in "${EXPECT[@]}"; do
  k="${kv%%=*}"; v="${kv#*=}"
  got="$( { H config get "$k" 2>/dev/null || true; } | tail -1 | tr -d '[:space:]"' | tr 'A-Z' 'a-z')"
  if [[ "$got" == "$(echo "$v" | tr 'A-Z' 'a-z')" ]]; then log "OK  $k = $got"; else log "NG  $k = '$got'（預期 $v）"; bad=1; fi
done
(( bad == 0 )) || die "有設定沒有生效，請檢查 Hermes 版本與設定鍵名稱"
log "完成。請用 \`hermes -p $P config show\`（或直接看 config.yaml）核對，並記錄 \`hermes --version\`。"
