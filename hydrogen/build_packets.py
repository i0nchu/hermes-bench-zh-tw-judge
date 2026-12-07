#!/usr/bin/env python3
"""為每份匿名作答組出 Hydrogen 評審包。

用法：
  python3 hydrogen/build_packets.py --exam-repo ~/hermes-bench --anon-root ~/bench-runs/anon \
      --out ~/bench-runs/packets [--task task2]

前置：已跑過 graders/grade_all.py（每個 anon/<代號>/<taskN>/ 內有 auto_scores.json；題 1 另有 qa_slides/）。

輸出 packets/<taskN>/<代號>/：
  PROMPT.md            評審指引＋rubric＋答案要點＋本包檔案清單（整份貼給 Hydrogen）
  deliverables/        作答者交出的檔案（套用 patch 後擷取）
  materials/           該題原始素材（bench-base 版本，題 3 除外）
  reference/           題 3 參考解（僅題 3）
  slides/              題 1 由評分腳本重跑 qa.js 產生的 PNG（沒有時改放作答者自己的 PNG）
  patch.diff、auto_scores.json
Hydrogen 的回覆請存成 anon/<代號>/<taskN>/hydrogen_scores.json，再跑 report/validate_scores.py。
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

JUDGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(JUDGE / "graders"))
from common import restored_workspace  # noqa: E402

TASK_DIRS = {"task1": "task1_deck", "task2": "task2_planning", "task3": "task3_dev", "task4": "task4_writing"}
DELIVERABLES = {
    "task1": ["deck.html", "plan_and_notes.md"],
    "task2": ["migration_plan.md"],
    "task3": None,  # 整個 task3_dev（套用 patch 後）
    "task4": ["client_email.md", "tech_postmortem.md"],
}
ANSWER_KEYS = {
    "task1": ["task1.md"],
    "task2": ["task2.md", "task2_reference_plan.md"],
    "task3": ["task3.md"],
    "task4": ["task4.md", "task4_exemplars/client_email.md", "task4_exemplars/tech_postmortem.md"],
}
SKIP = {"__pycache__", ".pytest_cache", "node_modules"}


def copytree(src: Path, dst: Path):
    shutil.copytree(src, dst, ignore=lambda d, names: [n for n in names if n in SKIP or n.endswith(".pyc")])


def changed_in_task(patch: Path, task_dir: str):
    files = set()
    for line in patch.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("diff --git a/"):
            path = line.split(" b/", 1)[1]
            if path.startswith(task_dir + "/"):
                files.add(path)
    return sorted(files)


def build_one(exam_repo: Path, run_dir: Path, task: str, out_root: Path):
    code = run_dir.parent.name
    out = out_root / task / code
    if out.exists():
        shutil.rmtree(out)
    (out / "deliverables").mkdir(parents=True)
    patch = run_dir / "patch.diff"
    tdir = TASK_DIRS[task]
    manifest = []

    with restored_workspace(exam_repo, patch) as ws:
        base_task = ws / tdir
        if DELIVERABLES[task] is None:
            shutil.rmtree(out / "deliverables")
            copytree(base_task, out / "deliverables")
        else:
            wanted = set(DELIVERABLES[task])
            # 另外帶上作答者在題目資料夾新增或修改的其他文字檔（PNG 另外處理）
            for p in changed_in_task(patch, tdir):
                name = p[len(tdir) + 1:]
                if not name.endswith(".png"):
                    wanted.add(name)
            for name in sorted(wanted):
                src = base_task / name
                if src.is_file():
                    dst = out / "deliverables" / name
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)
                else:
                    manifest.append(f"- （缺）deliverables/{name}")
        if task == "task1":
            qa = run_dir / "qa_slides"
            pngs = sorted(qa.glob("slide-*.png")) if qa.is_dir() else []
            src_note = "評分腳本重跑 qa.js 產生"
            if not pngs:
                pngs = sorted(base_task.glob("slide-*.png"))
                src_note = "作答者自己交的（評分環境未能重跑 qa.js）"
            if pngs:
                (out / "slides").mkdir()
                for png in pngs:
                    shutil.copy2(png, out / "slides" / png.name)
            manifest.append(f"- slides/：{len(pngs)} 張 PNG，來源：{src_note}")

    if task != "task3":
        with restored_workspace(exam_repo, Path("/nonexistent")) as base_ws:
            copytree(base_ws / tdir, out / "materials")
    else:
        copytree(JUDGE / "reference" / "task3_solution", out / "reference" / "task3_solution")

    shutil.copy2(patch, out / "patch.diff")
    auto = run_dir / "auto_scores.json"
    if auto.exists():
        shutil.copy2(auto, out / "auto_scores.json")
    else:
        manifest.append("- （缺）auto_scores.json：請先跑 graders/grade_all.py")

    items = json.loads((JUDGE / "hydrogen" / "items.json").read_text(encoding="utf-8"))["hydrogen"][task]
    parts = [
        (JUDGE / "hydrogen" / "JUDGE_GUIDE.md").read_text(encoding="utf-8"),
        "\n---\n",
        (JUDGE / "hydrogen" / f"rubric_{task}.md").read_text(encoding="utf-8"),
    ]
    for key in ANSWER_KEYS[task]:
        parts += ["\n---\n", f"# 附件：answer_keys/{key}\n\n",
                  (JUDGE / "answer_keys" / key).read_text(encoding="utf-8")]
    files = sorted(str(p.relative_to(out)).replace("\\", "/") for p in out.rglob("*") if p.is_file())
    parts += [
        "\n---\n# 本評審包\n\n",
        f"- 作答者代號：`{code}`\n- 題目：`{task}`\n",
        "- 必評項目（id: 滿分）：" + "、".join(f"`{k}`: {v}" for k, v in items.items()) + "\n",
        *[m + "\n" for m in manifest],
        "\n檔案清單：\n\n", *[f"- `{f}`\n" for f in files if f != "PROMPT.md"],
        "\n請依 JUDGE_GUIDE 第三節只輸出一個 JSON 物件。\n",
    ]
    (out / "PROMPT.md").write_text("".join(parts), encoding="utf-8")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exam-repo", required=True, type=Path)
    ap.add_argument("--anon-root", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--task", choices=sorted(TASK_DIRS))
    args = ap.parse_args()
    n = 0
    for run_dir in sorted(p for p in args.anon_root.glob("*/task*") if p.is_dir()):
        task = run_dir.name
        if args.task and task != args.task:
            continue
        out = build_one(args.exam_repo, run_dir, task, args.out)
        print(f"{run_dir.parent.name}/{task} -> {out}")
        n += 1
    print(f"done: {n} packets")


if __name__ == "__main__":
    main()
