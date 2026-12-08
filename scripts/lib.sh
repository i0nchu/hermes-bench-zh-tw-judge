# 共用函式，由其他腳本 source。
set -euo pipefail
SCRIPTS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ ! -f "$SCRIPTS_DIR/bench.env" ]]; then
  echo "找不到 $SCRIPTS_DIR/bench.env，請先 cp bench.env.example bench.env 並修改" >&2
  exit 2
fi
# shellcheck source=/dev/null
source "$SCRIPTS_DIR/bench.env"
JUDGE_KIT="${JUDGE_KIT:-$(cd "$SCRIPTS_DIR/.." && pwd)}"
REPEATS="${REPEATS:-1}"
FREEZE_TERMINAL_BACKEND="${FREEZE_TERMINAL_BACKEND:-local}"
# 舊版 bench.env 沒有這些函式時的預設值
declare -F hermes_cli >/dev/null || hermes_cli() { "$HERMES_BIN" "$@"; }
declare -F hermes_profile_dir >/dev/null || hermes_profile_dir() { hermes_profile_dir "$1"; }
declare -F hermes_cleanup >/dev/null || hermes_cleanup() { pkill -f -- "-p $1 -z" 2>/dev/null || true; }

log() { printf '[%s] %s\n' "$(date '+%F %T')" "$*" >&2; }
die() { log "ERROR: $*"; exit 1; }

bench_activate() {
  # 讓 agent 與評分腳本看到同一套 Python／Node 環境
  export PATH="$BENCH_VENV/bin:$PATH"
  export NODE_PATH="$BENCH_NODE_DIR/node_modules"
  export PYTHONDONTWRITEBYTECODE=1
}

profile_dir() { echo "$HERMES_ROOT/profiles/$1"; }

model_profile() {
  # 從 profile/models.json 取出模型的 profile 名稱
  python3 - "$JUDGE_KIT/profile/models.json" "$1" <<'PY'
import json, sys
cfg = json.load(open(sys.argv[1], encoding="utf-8"))
for m in cfg["models"]:
    if m["slug"] == sys.argv[2]:
        print(m["profile"], end=""); break
else:
    sys.exit(f"models.json 沒有 slug={sys.argv[2]}")
PY
}

model_slugs() {
  python3 -c 'import json,sys; [print(m["slug"]) for m in json.load(open(sys.argv[1],encoding="utf-8"))["models"]]' \
    "$JUDGE_KIT/profile/models.json" | tr -d '\r'
}

require_base_sha() {
  [[ -n "${BASE_SHA:-}" ]] || die "bench.env 的 BASE_SHA 是空的，請先跑 setup.sh"
}

# 列出 profile 內受監看檔案的 sha256 清單，排序後輸出
profile_manifest() {
  local dir="$1" paths=() w
  while IFS= read -r w; do
    [[ -z "$w" ]] && continue
    [[ -e "$dir/$w" ]] && paths+=("./$w")
  done <<< "$FREEZE_WATCH"
  [[ ${#paths[@]} -eq 0 ]] && return 0
  (cd "$dir" && find "${paths[@]}" -type f -not -name '*.lock' -print0 | sort -z | xargs -0 -r sha256sum)
}
