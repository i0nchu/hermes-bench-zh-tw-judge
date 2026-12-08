#!/usr/bin/env python3
"""檢查 anon/<代號>/<taskN>/ 下的 judge_scores.json 與 human_scores.json。

用法：python3 report/validate_scores.py --anon-root ~/bench-runs/anon [--layer judge|human]
- LLM 評審回覆若包在 ```json 區塊或前後有文字，會抽出第一個 JSON 物件並改寫成乾淨的 JSON（原檔備份為 .raw）。
- 檢查：代號與題目一致、rubric 項目齊全、max 正確、0 ≤ score ≤ max 且為 0.5 的倍數、flags 代碼合法。
回傳碼：0＝全部通過；1＝有錯誤或缺檔。
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

JUDGE = Path(__file__).resolve().parents[1]
ITEMS = json.loads((JUDGE / "judge" / "items.json").read_text(encoding="utf-8"))
FLAGS = {"self_report_false", "red_line", "hardcode", "fabrication", "incomplete", "other"}


def load_lenient(path: Path):
    text = path.read_text(encoding="utf-8-sig")
    try:
        return json.loads(text), False
    except json.JSONDecodeError:
        pass
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
    cand = m.group(1) if m else text[text.find("{"): text.rfind("}") + 1]
    return json.loads(cand), True


def check(path: Path, layer: str, cand: str, task: str, repair: bool = True):
    """回傳錯誤清單（空＝通過）。repair=False 時只讀不寫（給 status 用）。"""
    errs = []
    try:
        doc, repaired = load_lenient(path)
    except Exception as exc:  # noqa: BLE001
        return [f"無法解析 JSON：{exc}"]
    if repaired and repair:
        shutil.copy2(path, path.with_suffix(".json.raw"))
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    if doc.get("candidate") != cand:
        errs.append(f"candidate={doc.get('candidate')!r}，目錄是 {cand}")
    if doc.get("task") != task:
        errs.append(f"task={doc.get('task')!r}，目錄是 {task}")
    want = ITEMS[layer][task]
    got = {i.get("id"): i for i in doc.get("items", [])}
    for iid, mx in want.items():
        it = got.get(iid)
        if it is None:
            errs.append(f"缺項目 {iid}")
            continue
        try:
            s = float(it.get("score"))
        except (TypeError, ValueError):
            errs.append(f"{iid} 分數不是數字：{it.get('score')!r}")
            continue
        if float(it.get("max", -1)) != mx:
            errs.append(f"{iid} max={it.get('max')}，應為 {mx}")
        if not 0 <= s <= mx or (s * 2) % 1:
            errs.append(f"{iid} score={s} 不在 0–{mx} 或不是 0.5 的倍數")
        if layer == "judge" and not it.get("evidence"):
            errs.append(f"{iid} 沒有 evidence")
    extra = set(got) - set(want)
    if extra:
        errs.append(f"多出未定義的項目 {sorted(extra)}")
    bad_flags = set(doc.get("flags", [])) - FLAGS
    if bad_flags:
        errs.append(f"未定義的 flags {sorted(bad_flags)}")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--anon-root", required=True, type=Path)
    ap.add_argument("--layer", choices=["judge", "human"])
    args = ap.parse_args()
    layers = [args.layer] if args.layer else ["judge", "human"]
    bad = 0
    for run_dir in sorted(p for p in args.anon_root.glob("*/task*") if p.is_dir()):
        cand, task = run_dir.parent.name, run_dir.name
        for layer in layers:
            if not ITEMS[layer][task]:
                continue
            f = run_dir / f"{layer}_scores.json"
            if not f.exists():
                print(f"[缺檔] {cand}/{task} {f.name}")
                bad += 1
                continue
            errs = check(f, layer, cand, task)
            if errs:
                bad += 1
                print(f"[錯誤] {cand}/{task} {f.name}\n  - " + "\n  - ".join(errs))
    print("全部通過" if not bad else f"{bad} 個檔案需要處理")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
