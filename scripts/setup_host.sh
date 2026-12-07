#!/usr/bin/env bash
# 一次性主機準備（Debian／Ubuntu）。需要 sudo 安裝系統套件與 Chromium 相依函式庫。
#   bash scripts/setup_host.sh
# 做的事：檢查 git／python3／node 版本 → 安裝字型 → 建 repo 外的 venv（pytest）與 Playwright
#         → 填 BASE_SHA → 用考題本身做環境自我檢查。
source "$(dirname "$0")/lib.sh"

need() { command -v "$1" >/dev/null || die "缺少 $1：$2"; }
need git "sudo apt-get install -y git"
need python3 "sudo apt-get install -y python3 python3-venv"
need node "請安裝 Node.js 18 以上（NodeSource 或 nvm），Ubuntu 內建的 nodejs 版本太舊"
need npm "隨 Node.js 安裝"
NODE_MAJOR="$(node -p 'process.versions.node.split(".")[0]')"
(( NODE_MAJOR >= 18 )) || die "Node.js 版本 $(node -v) 太舊，需要 18 以上"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || die "Python 需要 3.10 以上"

log "安裝字型（Noto Sans CJK TC、Arimo）"
if command -v apt-get >/dev/null; then
  sudo apt-get update -qq
  sudo apt-get install -y -qq fonts-noto-cjk fonts-croscore python3-venv >/dev/null
  fc-cache -f >/dev/null || true
else
  log "非 apt 系統：請自行安裝 Noto Sans CJK TC 與 Arimo（或 Liberation Sans）字型"
fi

log "建立 venv：$BENCH_VENV"
python3 -m venv "$BENCH_VENV"
"$BENCH_VENV/bin/pip" install -q --upgrade pip
"$BENCH_VENV/bin/pip" install -q "pytest>=7,<9"

log "安裝 Playwright 1.49.1 到 $BENCH_NODE_DIR"
mkdir -p "$BENCH_NODE_DIR"
(cd "$BENCH_NODE_DIR" && { [[ -f package.json ]] || npm init -y >/dev/null; } && npm install -s playwright@1.49.1)
(cd "$BENCH_NODE_DIR" && sudo -E env "PATH=$PATH" npx -y playwright install-deps chromium && npx -y playwright install chromium)

log "記錄 bench-base SHA"
git -C "$EXAM_REPO" rev-parse -q --verify "refs/tags/bench-base^{commit}" >/dev/null || die "$EXAM_REPO 沒有 bench-base 標籤"
SHA="$(git -C "$EXAM_REPO" rev-parse 'bench-base^{commit}')"
if grep -q '^BASE_SHA=""' "$SCRIPTS_DIR/bench.env"; then
  sed -i "s/^BASE_SHA=\"\"/BASE_SHA=\"$SHA\"/" "$SCRIPTS_DIR/bench.env"
  BASE_SHA="$SHA"
elif [[ "$BASE_SHA" != "$SHA" ]]; then
  die "bench.env 的 BASE_SHA=$BASE_SHA 與 bench-base=$SHA 不同，請確認考題沒有被改過"
fi
git -C "$EXAM_REPO" config core.autocrlf false
mkdir -p "$BENCH_ROOT"/{runs,frozen,anon,packets,human,report}

log "環境自我檢查"
bash "$SCRIPTS_DIR/check_env.sh"
log "完成。BASE_SHA=$BASE_SHA"
