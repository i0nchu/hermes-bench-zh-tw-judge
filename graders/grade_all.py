"""自動化硬指標評分入口。

用法：
  # 評一個 run 的一題（run 目錄內需有 patch.diff）
  python graders/grade_all.py --exam-repo /srv/hermes-bench --run-dir results/anon/R-7Q2K/task3

  # 評整個匿名結果目錄（results/anon/<RUN-ID>/<taskN>/）
  python graders/grade_all.py --exam-repo /srv/hermes-bench --anon-root results/anon

輸出：每個 run 目錄下的 auto_scores.json。
"""
import argparse
import json
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import restored_workspace, write_result  # noqa: E402
import grade_task1  # noqa: E402
import grade_task2  # noqa: E402
import grade_task3  # noqa: E402
import grade_task4  # noqa: E402

GRADERS = {"task1": grade_task1, "task2": grade_task2, "task3": grade_task3, "task4": grade_task4}


def grade_run(exam_repo: Path, run_dir: Path, task: str, keep=False):
    patch = run_dir / "patch.diff"
    mod = GRADERS[task]
    try:
        with restored_workspace(exam_repo, patch, keep=keep) as ws:
            items, ev, notes = mod.grade(ws, exam_repo, patch)
    except Exception as exc:  # noqa: BLE001
        items, ev, notes = [], {"error": traceback.format_exc()}, [f"評分失敗：{exc}（需人工處理）"]
    res = write_result(run_dir, task, items, ev, notes)
    print(f"{run_dir}: {res['total']}/{res['max']}" + (f"  notes={notes}" if notes else ""))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exam-repo", required=True, type=Path)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--run-dir", type=Path)
    g.add_argument("--anon-root", type=Path)
    ap.add_argument("--task", choices=sorted(GRADERS), help="預設由目錄名稱判斷（task1..task4）")
    ap.add_argument("--keep", action="store_true", help="保留還原後的暫存工作區以便除錯")
    ap.add_argument("--force", action="store_true", help="已有 auto_scores.json 也重評")
    args = ap.parse_args()

    if args.run_dir:
        task = args.task or args.run_dir.name
        grade_run(args.exam_repo, args.run_dir, task, args.keep)
        return
    for run_dir in sorted(p for p in args.anon_root.glob("*/task*") if p.is_dir()):
        if (run_dir / "auto_scores.json").exists() and not args.force:
            continue
        if args.task and run_dir.name != args.task:
            continue
        grade_run(args.exam_repo, run_dir, run_dir.name, args.keep)


if __name__ == "__main__":
    main()
