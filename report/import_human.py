#!/usr/bin/env python3
"""把人工填好的 human_scores.csv 拆成 anon/<代號>/<taskN>/human_scores.json。

用法：python3 report/import_human.py --csv ~/bench-runs/human/human_scores.csv --anon-root ~/bench-runs/anon
"""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True, type=Path)
    ap.add_argument("--anon-root", required=True, type=Path)
    ap.add_argument("--reviewer", default="human")
    args = ap.parse_args()
    groups, errors = defaultdict(list), []
    with open(args.csv, encoding="utf-8-sig", newline="") as f:
        for n, row in enumerate(csv.DictReader(f), start=2):
            raw = (row.get("score") or "").strip()
            if raw == "":
                errors.append(f"第 {n} 列 {row['candidate']}/{row['task']}/{row['item']} 未填分數")
                continue
            score, mx = float(raw), float(row["max"])
            if not 0 <= score <= mx or (score * 2) % 1:
                errors.append(f"第 {n} 列分數 {raw} 不在 0–{row['max']} 或不是 0.5 的倍數")
                continue
            groups[(row["candidate"], row["task"])].append(
                {"id": row["item"], "score": score, "max": mx, "rationale": row.get("comment", "")})
    if errors:
        raise SystemExit("CSV 有問題，未寫入任何檔案：\n" + "\n".join(errors))
    for (cand, task), items in groups.items():
        d = args.anon_root / cand / task
        if not d.is_dir():
            raise SystemExit(f"找不到 {d}")
        doc = {"candidate": cand, "task": task, "reviewer": args.reviewer, "items": items, "flags": [], "summary": ""}
        (d / "human_scores.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"wrote {d / 'human_scores.json'}")


if __name__ == "__main__":
    main()
