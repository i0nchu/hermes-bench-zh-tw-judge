#!/usr/bin/env python3
"""比對兩個 Hermes profile 的設定，確認除了模型相關設定之外完全相同。

用法：python3 scripts/profile_diff.py "$(bash scripts/profiles.sh path bench-model-a)" "$(bash scripts/profiles.sh path bench-model-b)"
- config.yaml：攤平成 key=value 後比對；允許不同的 key 由 --allow 指定（預設 model.*、provider*、*.base_url、*.api_key*）。
  有 PyYAML 時精確比對；沒有時退回逐行比對。
- 其餘檔案（SOUL.md、skills/、memories/、AGENTS 類檔案）逐一比 sha256，.env 只比 key 名稱不比值。
回傳碼：0＝只有允許的差異；1＝有其他差異。
"""
import argparse
import fnmatch
import hashlib
import sys
from pathlib import Path

VOLATILE = ["sessions/*", "logs/*", "cache/*", "state.db*", "*.lock"]
DEFAULT_ALLOW = ["model", "model.*", "provider", "provider*", "*.base_url", "*.api_key*", "*.provider"]


def flatten(obj, prefix=""):
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(flatten(v, f"{prefix}{k}."))
    elif isinstance(obj, list):
        out[prefix[:-1]] = repr(obj)
    else:
        out[prefix[:-1]] = repr(obj)
    return out


def load_config(p: Path):
    text = p.read_text(encoding="utf-8") if p.exists() else ""
    try:
        import yaml  # type: ignore
        return flatten(yaml.safe_load(text) or {}), True
    except ImportError:
        return {f"line:{line.strip()}": "" for line in text.splitlines() if line.strip() and not line.strip().startswith("#")}, False


def files(root: Path):
    out = {}
    for p in root.rglob("*"):
        rel = p.relative_to(root).as_posix()
        if p.is_file() and rel != "config.yaml" and not any(fnmatch.fnmatch(rel, v) for v in VOLATILE):
            if rel == ".env":
                keys = sorted(l.split("=", 1)[0].strip() for l in p.read_text(encoding="utf-8").splitlines()
                              if "=" in l and not l.strip().startswith("#"))
                out[rel] = "keys:" + ",".join(keys)
            else:
                out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a", type=Path)
    ap.add_argument("b", type=Path)
    ap.add_argument("--allow", nargs="*", default=DEFAULT_ALLOW)
    args = ap.parse_args()
    bad = []
    ca, exact = load_config(args.a / "config.yaml")
    cb, _ = load_config(args.b / "config.yaml")
    allowed_diffs = []
    for k in sorted(ca.keys() | cb.keys()):
        if ca.get(k) != cb.get(k):
            (allowed_diffs if exact and any(fnmatch.fnmatch(k, pat) for pat in args.allow) else bad).append(
                f"config.yaml {k}: {ca.get(k, '<無>')} ≠ {cb.get(k, '<無>')}")
    fa, fb = files(args.a), files(args.b)
    for k in sorted(fa.keys() | fb.keys()):
        if fa.get(k) != fb.get(k):
            bad.append(f"{k}: " + ("只在 A" if k not in fb else "只在 B" if k not in fa else "內容不同"))
    if not exact:
        print("（未安裝 PyYAML，config.yaml 以逐行比對，模型設定的差異也會列出，請人工確認）")
    for d in allowed_diffs:
        print(f"允許  {d}")
    for d in bad:
        print(f"差異  {d}")
    print("OK：只有允許的差異" if not bad else f"有 {len(bad)} 處非模型設定的差異")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
