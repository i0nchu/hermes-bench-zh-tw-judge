#!/usr/bin/env bash
# 從凍結快照還原 profile（清掉上一輪留下的 sessions、memories、skills 變動）。
#   bash scripts/restore_profile.sh <profile>
source "$(dirname "$0")/lib.sh"
p="${1:?用法：$0 <profile>}"
tgz="$BENCH_ROOT/frozen/$p.tar.gz"
[[ -f "$tgz" ]] || die "沒有 $tgz，請先 freeze_snapshot.sh $p"
sha256sum -c --quiet "$tgz.sha256" || die "$tgz 與凍結時的 sha256 不符"
dir="$(profile_dir "$p")"
rm -rf "$dir"; mkdir -p "$dir"
tar -C "$dir" -xzf "$tgz"
diff -q <(profile_manifest "$dir") "$BENCH_ROOT/frozen/$p.manifest" >/dev/null || die "還原後 manifest 與凍結時不同"
