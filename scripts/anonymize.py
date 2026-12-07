#!/usr/bin/env python3
"""把 runs/ 的產出匿名化成 anon/，並產生解碼表。

用法：python3 scripts/anonymize.py --runs-root ~/bench-runs/runs --out ~/bench-runs/anon \
          --key ~/bench-runs/anon_key.json --models profile/models.json

- 每個 (模型, 重複, 題目) 給一個獨立的 6 碼隨機代號，同一模型在不同題目的代號不同，評審無法跨題比對。
- 只複製 patch.diff；meta.json、transcript、hermes.stdout 都不給評審。
- patch 中新增的內容（"+" 開頭的行）若出現 models.json 的 redact 字詞（模型名、廠商、profile 名），替換成 [REDACTED]。
  只改內容不改行數，patch 仍可套用。二進位區塊不處理。
- 解碼表（--key）由 SRE 保管，不要放進 anon/、packets/ 或交給評審。
"""
import argparse
import json
import re
import secrets
import shutil
import string
from pathlib import Path

ALPHABET = string.ascii_uppercase + string.digits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs-root", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--key", required=True, type=Path)
    ap.add_argument("--models", required=True, type=Path)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if args.key.resolve().is_relative_to(args.out.resolve()):
        raise SystemExit("--key 不可以放在 --out 底下")
    if args.out.exists() and any(args.out.iterdir()):
        if not args.force:
            raise SystemExit(f"{args.out} 不是空的；重新匿名化請加 --force（會清空並產生新代號）")
        shutil.rmtree(args.out)
    args.out.mkdir(parents=True, exist_ok=True)

    cfg = json.loads(args.models.read_text(encoding="utf-8"))
    words = set()
    for m in cfg["models"]:
        words.update([m["slug"], m["profile"], *m.get("redact", [])])
    words = sorted((w for w in words if w and len(w) >= 2), key=len, reverse=True)
    pat = re.compile("|".join(re.escape(w) for w in words), re.I) if words else None

    entries, used = [], set()
    for patch in sorted(args.runs_root.glob("*/r*/task*/patch.diff")):
        task_dir = patch.parent
        rep_dir, model_dir = task_dir.parent, task_dir.parent.parent
        code = ""
        while not code or code in used:
            code = "".join(secrets.choice(ALPHABET) for _ in range(6))
        used.add(code)
        dst = args.out / code / task_dir.name
        dst.mkdir(parents=True)
        redacted = 0
        lines = patch.read_bytes().decode("utf-8", errors="surrogateescape").split("\n")
        in_binary = False
        for i, line in enumerate(lines):
            if line.startswith("diff --git "):
                in_binary = False
            elif line.startswith("GIT binary patch"):
                in_binary = True
            if pat and not in_binary and line.startswith("+") and not line.startswith("+++"):
                new, n = pat.subn("[REDACTED]", line)
                if n:
                    lines[i], redacted = new, redacted + n
        (dst / "patch.diff").write_bytes("\n".join(lines).encode("utf-8", errors="surrogateescape"))
        entries.append({"code": code, "model": model_dir.name, "repeat": int(rep_dir.name[1:]),
                        "task": task_dir.name, "run_dir": task_dir.relative_to(args.runs_root).as_posix(),
                        "redactions": redacted})
        print(f"{model_dir.name}/{rep_dir.name}/{task_dir.name} -> {code}" + (f"（遮蔽 {redacted} 處）" if redacted else ""))

    args.key.parent.mkdir(parents=True, exist_ok=True)
    args.key.write_text(json.dumps({"entries": entries}, ensure_ascii=False, indent=2), encoding="utf-8")
    args.key.chmod(0o600)
    print(f"{len(entries)} 份作答；解碼表：{args.key}")


if __name__ == "__main__":
    main()
