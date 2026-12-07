#!/usr/bin/env bash
# 把考題 repo 還原到 bench-base（以 SHA 為準），並確認完全乾淨。
source "$(dirname "$0")/lib.sh"
require_base_sha
cd "$EXAM_REPO"
git checkout -q --detach "$BASE_SHA" 2>/dev/null || git checkout -q -f --detach "$BASE_SHA"
git reset -q --hard "$BASE_SHA"
git clean -q -ffdx
# agent 若動了 tag 或分支，一併修回
[[ "$(git rev-parse -q --verify 'refs/tags/bench-base^{commit}' || true)" == "$BASE_SHA" ]] || git tag -f bench-base "$BASE_SHA" >/dev/null
git branch -f main "$BASE_SHA" >/dev/null 2>&1 || true
git checkout -q main
[[ "$(git rev-parse HEAD)" == "$BASE_SHA" ]] || die "HEAD 不是 BASE_SHA"
[[ -z "$(git status --porcelain --ignored)" ]] || die "還原後仍有殘留：$(git status --porcelain --ignored | head)"
log "workspace 已還原到 ${BASE_SHA:0:12}"
