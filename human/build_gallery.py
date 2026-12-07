#!/usr/bin/env python3
"""產出人工盲測用的 gallery HTML 與評分表 CSV。

用法：python3 human/build_gallery.py --packets ~/bench-runs/packets --out ~/bench-runs/human [--seed 7]
- 讀 packets/<taskN>/<代號>/deliverables、slides；不讀 auto_scores.json 與 Hydrogen 分數。
- 圖片以相對路徑引用 packets 內的 PNG，gallery 與 packets 不要分開搬。
"""
import argparse
import csv
import html
import json
import os
import random
from pathlib import Path

JUDGE = Path(__file__).resolve().parents[1]
ITEMS = json.loads((JUDGE / "hydrogen" / "items.json").read_text(encoding="utf-8"))["human"]
SHOW = {"task1": ["plan_and_notes.md"], "task2": ["migration_plan.md"],
        "task4": ["client_email.md", "tech_postmortem.md"]}
CSS = """body{font-family:"Noto Sans TC","Noto Sans CJK TC","PingFang TC","Microsoft JhengHei",sans-serif;margin:0;background:#f4f4f4;color:#222}
header{position:sticky;top:0;background:#222;color:#fff;padding:10px 20px;z-index:2}header a{color:#fff;margin-right:14px}
section{background:#fff;margin:20px;padding:20px;border-radius:8px}h2{margin-top:0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(480px,1fr));gap:12px}
.grid img{width:100%;border:1px solid #ccc;cursor:zoom-in}.grid figure{margin:0}.grid figcaption{font-size:13px;color:#666}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:16px}
pre{white-space:pre-wrap;word-break:break-word;font-family:inherit;font-size:16px;line-height:1.75;background:#fafafa;padding:16px;border:1px solid #e5e5e5;max-height:80vh;overflow:auto}
details pre{max-height:none}.miss{color:#c00}"""


def text_block(path: Path, title: str, collapsed=False):
    if not path.is_file():
        return f'<p class="miss">缺 {html.escape(title)}</p>'
    body = f"<pre>{html.escape(path.read_text(encoding='utf-8', errors='replace'))}</pre>"
    if collapsed:
        return f"<details><summary>{html.escape(title)}</summary>{body}</details>"
    return f"<h3>{html.escape(title)}</h3>{body}"


def build_task(task, packets: Path, out: Path, rng):
    tdir = packets / task
    if not tdir.is_dir():
        return []
    codes = sorted(p.name for p in tdir.iterdir() if p.is_dir())
    rng.shuffle(codes)
    nav = " ".join(f'<a href="#{c}">{c}</a>' for c in codes)
    secs = []
    for c in codes:
        pk = tdir / c
        parts = [f'<section id="{c}"><h2>作答 {c}</h2>']
        if task == "task1":
            pngs = sorted((pk / "slides").glob("*.png")) if (pk / "slides").is_dir() else []
            if not pngs:
                parts.append('<p class="miss">沒有 PNG</p>')
            parts.append('<div class="grid">')
            for png in pngs:
                rel = os.path.relpath(png, out).replace("\\", "/")
                parts.append(f'<figure><a href="{rel}" target="_blank"><img loading="lazy" src="{rel}"></a>'
                             f"<figcaption>{png.name}</figcaption></figure>")
            parts.append("</div>")
            parts.append(text_block(pk / "deliverables" / "plan_and_notes.md", "plan_and_notes.md（講稿，選看）", True))
        elif task == "task4":
            parts.append('<div class="cols">')
            for name in SHOW[task]:
                parts.append(f"<div>{text_block(pk / 'deliverables' / name, name)}</div>")
            parts.append("</div>")
        else:
            for name in SHOW[task]:
                parts.append(text_block(pk / "deliverables" / name, name))
        parts.append("</section>")
        secs.append("".join(parts))
    page = (f'<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><title>{task} 人工盲測</title>'
            f"<style>{CSS}</style></head><body><header><b>{task}</b>　{nav}</header>{''.join(secs)}</body></html>")
    (out / f"gallery_{task}.html").write_text(page, encoding="utf-8")
    return codes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--packets", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)
    rows = []
    for task, items in ITEMS.items():
        if not items:
            continue
        codes = build_task(task, args.packets, args.out, rng)
        for c in codes:
            for iid, mx in items.items():
                rows.append({"candidate": c, "task": task, "item": iid, "max": mx, "score": "", "comment": ""})
    csv_path = args.out / "human_scores.csv"
    if csv_path.exists():
        print(f"{csv_path} 已存在，不覆寫（避免蓋掉已填的分數）；新表寫到 human_scores.new.csv")
        csv_path = args.out / "human_scores.new.csv"
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["candidate", "task", "item", "max", "score", "comment"])
        w.writeheader()
        w.writerows(rows)
    print(f"gallery: {sorted(p.name for p in args.out.glob('gallery_*.html'))}\nscores: {csv_path}（{len(rows)} 列）")


if __name__ == "__main__":
    main()
