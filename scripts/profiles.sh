#!/usr/bin/env bash
# 列出 profile/models.json 裡的受測 profile，或印出某個 profile 的目錄。
#   bash scripts/profiles.sh              # 每行一個 profile 名稱
#   bash scripts/profiles.sh path <name>  # 該 profile 的目錄（依 bench.env 的 hermes_profile_dir）
source "$(dirname "$0")/lib.sh"
if [[ "${1:-}" == "path" ]]; then
  profile_dir "${2:?用法：$0 path <profile>}"
else
  [[ -f "$JUDGE_KIT/profile/models.json" ]] || die "缺 profile/models.json（cp profile/models.example.json profile/models.json）"
  python3 -c 'import json,sys; [print(m["profile"]) for m in json.load(open(sys.argv[1],encoding="utf-8"))["models"]]' \
    "$JUDGE_KIT/profile/models.json" | tr -d '\r'
fi
