#!/usr/bin/env bash
# 環境自我檢查：用考題本身確認 agent 會用到的工具都能動。每次正式跑之前建議跑一次。
source "$(dirname "$0")/lib.sh"
require_base_sha
bench_activate
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
git clone -q "$EXAM_REPO" "$TMP/ws" && git -C "$TMP/ws" checkout -q "$BASE_SHA"
fail=0

# 1. 題 3：原始程式有 bug，基準測試應該是 16 項中 6 項失敗
out="$(cd "$TMP/ws/task3_dev" && python3 -m pytest tests/test_baseline.py -q -p no:cacheprovider 2>&1 | tail -1 || true)"
if [[ "$out" == *"6 failed, 10 passed"* ]]; then log "OK  pytest：$out（預期 6 failed）"; else log "NG  pytest：$out（預期 6 failed, 10 passed）"; fail=1; fi

# 2. 題 1：最小簡報跑 qa.js 應輸出 OK 並產生 PNG
mkdir -p "$TMP/qa" && cp "$TMP/ws/task1_deck/qa.js" "$TMP/qa/"
cat > "$TMP/qa/deck.html" <<'HTML'
<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}.slide{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:"Noto Sans CJK TC",sans-serif}
.title{position:absolute;left:65px;top:80px;font-size:52px;line-height:85px;font-weight:700;white-space:nowrap}</style></head>
<body><section class="slide"><div class="title">環境檢查：繁體中文字型</div></section></body></html>
HTML
qa_out="$(cd "$TMP/qa" && timeout 180 node qa.js deck.html 2>&1 || true)"
if [[ "$qa_out" == OK* && -f "$TMP/qa/slide-01.png" ]]; then log "OK  qa.js：$qa_out"; else log "NG  qa.js：$qa_out"; fail=1; fi

# 3. 字型
if fc-list :lang=zh-tw family | grep -qi "Noto Sans CJK TC\|Noto Sans TC"; then log "OK  字型：Noto Sans CJK TC"; else log "NG  找不到 Noto Sans CJK TC"; fail=1; fi

# 4. 網路（簡報用的 Google Fonts 與 Font Awesome）
for u in https://fonts.googleapis.com/css2?family=Noto+Sans+TC https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css; do
  if curl -fsS -o /dev/null --max-time 15 "$u"; then log "OK  網路：$u"; else log "WARN 連不到 $u（簡報字型與圖示會退回本機字型）"; fi
done

# 5. Hermes
if v="$(hermes_cli --version 2>/dev/null | head -1)" && [[ -n "$v" ]]; then log "OK  Hermes：$v"; else log "NG  hermes_cli --version 失敗（檢查 bench.env 第 3 節）"; fail=1; fi

exit $fail
