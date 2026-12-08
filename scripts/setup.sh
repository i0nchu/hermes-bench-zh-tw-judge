#!/usr/bin/env bash
# 一次性準備：檢查系統需求 → 在使用者目錄建 venv（pytest）與 Playwright → 填 BASE_SHA → 用考題做環境自我檢查。
#   bash scripts/setup.sh                    # 不需要 root；缺系統套件時只列出來
#   bash scripts/setup.sh --system-deps      # 另外用 sudo apt-get 安裝字型與 Chromium 相依函式庫（Debian／Ubuntu）
# 已經裝過的東西會跳過，可以重複執行。
source "$(dirname "$0")/lib.sh"
SYSTEM_DEPS=0
[[ "${1:-}" == "--system-deps" ]] && SYSTEM_DEPS=1

missing=()
need() { command -v "$1" >/dev/null || missing+=("$1（$2）"); }
need git "版本控制"
need python3 "3.10 以上，含 venv 模組"
need node "Node.js 18 以上"
need npm "隨 Node.js 安裝"
need curl "環境檢查用"
need timeout "GNU coreutils"
need fc-list "fontconfig，用來檢查字型"
if ((${#missing[@]})); then
  printf '缺少：\n'; printf '  - %s\n' "${missing[@]}"
  die "請先安裝上列工具（Debian／Ubuntu 可參考：sudo apt-get install -y git python3 python3-venv curl fontconfig；Node.js 用 NodeSource 或 nvm）"
fi
NODE_MAJOR="$(node -p 'process.versions.node.split(".")[0]')"
(( NODE_MAJOR >= 18 )) || die "Node.js 版本 $(node -v) 太舊，需要 18 以上"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || die "Python 需要 3.10 以上"

if (( SYSTEM_DEPS )); then
  command -v apt-get >/dev/null || die "--system-deps 只支援 apt 系統；其他發行版請自行安裝 Noto Sans CJK TC、Arimo 字型與 Chromium 相依函式庫"
  log "安裝字型（Noto Sans CJK TC、Arimo）"
  sudo apt-get update -qq
  sudo apt-get install -y -qq fonts-noto-cjk fonts-croscore python3-venv >/dev/null
  fc-cache -f >/dev/null || true
fi
if ! fc-list :lang=zh-tw family | grep -qi "Noto Sans CJK TC\|Noto Sans TC"; then
  log "WARN：找不到 Noto Sans CJK TC 字型。題 1 簡報會用到；請安裝（Debian／Ubuntu：fonts-noto-cjk）或改用 --system-deps"
fi

if [[ -x "$BENCH_VENV/bin/python" ]]; then
  log "venv 已存在：$BENCH_VENV"
else
  log "建立 venv：$BENCH_VENV"
  python3 -m venv "$BENCH_VENV" || die "建立 venv 失敗（Debian／Ubuntu 需要 python3-venv 套件）"
fi
"$BENCH_VENV/bin/pip" install -q --upgrade pip
"$BENCH_VENV/bin/pip" install -q "pytest>=7,<9"

log "安裝 Playwright 1.49.1 到 $BENCH_NODE_DIR"
mkdir -p "$BENCH_NODE_DIR"
(cd "$BENCH_NODE_DIR" && { [[ -f package.json ]] || npm init -y >/dev/null; } && npm install -s playwright@1.49.1)
(cd "$BENCH_NODE_DIR" && npx -y playwright install chromium)
if (( SYSTEM_DEPS )); then
  (cd "$BENCH_NODE_DIR" && sudo -E env "PATH=$PATH" npx -y playwright install-deps chromium)
fi

log "記錄 bench-base SHA"
[[ -d "$EXAM_REPO/.git" ]] || die "找不到考題 repo：$EXAM_REPO（請 git clone 後修改 bench.env 的 EXAM_REPO）"
git -C "$EXAM_REPO" rev-parse -q --verify "refs/tags/bench-base^{commit}" >/dev/null \
  || die "$EXAM_REPO 沒有 bench-base 標籤（git -C $EXAM_REPO fetch --tags）"
SHA="$(git -C "$EXAM_REPO" rev-parse 'bench-base^{commit}')"
if [[ -z "${BASE_SHA:-}" ]]; then
  sed -i "s/^BASE_SHA=\"\"/BASE_SHA=\"$SHA\"/" "$SCRIPTS_DIR/bench.env"
  grep -q "^BASE_SHA=\"$SHA\"" "$SCRIPTS_DIR/bench.env" || die "無法寫入 BASE_SHA，請手動在 bench.env 設定 BASE_SHA=\"$SHA\""
  BASE_SHA="$SHA"
elif [[ "$BASE_SHA" != "$SHA" ]]; then
  die "bench.env 的 BASE_SHA=$BASE_SHA 與 bench-base=$SHA 不同，請確認考題沒有被改過"
fi
git -C "$EXAM_REPO" config core.autocrlf false
mkdir -p "$BENCH_ROOT"/{runs,frozen,anon,packets,human,report}
chmod 700 "$BENCH_ROOT"

log "環境自我檢查"
if ! bash "$SCRIPTS_DIR/check_env.sh"; then
  log "自我檢查有 NG 項目。Chromium 缺系統函式庫時，可用 --system-deps，或執行：sudo npx playwright install-deps chromium（在 $BENCH_NODE_DIR）"
  exit 1
fi
log "完成。BASE_SHA=$BASE_SHA。下一步：bash scripts/status.sh"
