#!/usr/bin/env bash
# 凍結 profile：把目前的 profile 目錄打包成基準快照。之後每次執行前都會從快照還原。
#   bash scripts/freeze_snapshot.sh <profile 名稱> [...]
# 在 PROFILE.md 的檢查清單全部完成、並用 profile_diff.py 確認各模型 profile 只差模型設定之後才執行。
source "$(dirname "$0")/lib.sh"
[[ $# -ge 1 ]] || die "用法：$0 <profile> [...]"
mkdir -p "$BENCH_ROOT/frozen"
for p in "$@"; do
  dir="$(profile_dir "$p")"
  [[ -d "$dir" ]] || die "找不到 profile 目錄 $dir"
  out="$BENCH_ROOT/frozen/$p.tar.gz"
  [[ -f "$out" && "${FORCE:-0}" != 1 ]] && die "$out 已存在；確定要重新凍結請加 FORCE=1（之前的結果就不再可比）"
  tar -C "$dir" -czf "$out" .
  profile_manifest "$dir" > "$BENCH_ROOT/frozen/$p.manifest"
  sha256sum "$out" | tee "$BENCH_ROOT/frozen/$p.tar.gz.sha256"
  log "已凍結 $p（$(wc -l < "$BENCH_ROOT/frozen/$p.manifest") 個受監控檔案）"
done
