#!/usr/bin/env python3
"""顯示基準測試目前進行到哪一步、下一步該執行什麼。只讀不寫。

通常透過 `bash scripts/status.sh` 執行（會從 bench.env 帶入路徑）。加 --json 輸出機器可讀格式。
每一步的狀態：done（完成）、todo（可以直接做）、gate（需要人提供資訊或判斷，agent 應停下來詢問）、blocked（前一步未完成）。
"""
import argparse
import json
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "report"))
from validate_scores import ITEMS, check  # noqa: E402

TASKS = ["task1", "task2", "task3", "task4"]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench-root", required=True, type=Path)
    ap.add_argument("--exam-repo", required=True, type=Path)
    ap.add_argument("--base-sha", default="")
    ap.add_argument("--venv", required=True, type=Path)
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--judge-cmd", default="")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    B = args.bench_root
    steps = []

    def add(sid, title, state, detail, cmd="", doc=""):
        steps.append({"id": sid, "title": title, "state": state, "detail": detail, "command": cmd, "doc": doc})

    # 1. 環境
    venv_py = args.venv / "bin" / "python"
    ok_env = bool(args.base_sha) and venv_py.exists() and (args.exam_repo / ".git").exists()
    add("setup", "安裝相依套件並自我檢查", "done" if ok_env else "todo",
        f"BASE_SHA={'已設定' if args.base_sha else '未設定'}，venv={'有' if venv_py.exists() else '無'}，"
        f"考題 repo={'有' if (args.exam_repo / '.git').exists() else '找不到 ' + str(args.exam_repo)}",
        "bash scripts/setup.sh", "RUNBOOK.md §1")

    # 2. 模型清單
    models_json = KIT / "profile" / "models.json"
    models = []
    if models_json.exists():
        try:
            models = json.loads(models_json.read_text(encoding="utf-8"))["models"]
        except (json.JSONDecodeError, KeyError) as exc:
            add("models", "填寫受測模型清單", "gate", f"models.json 格式錯誤：{exc}", "", "RUNBOOK.md §2")
    if not models_json.exists():
        add("models", "填寫受測模型清單", "gate",
            "需要人提供：受測模型、各自的 Hermes profile 名稱、雲端單價",
            "cp profile/models.example.json profile/models.json", "RUNBOOK.md §2")
    elif models:
        add("models", "填寫受測模型清單", "done", "、".join(m["slug"] for m in models), "", "RUNBOOK.md §2")

    # 3. 凍結 profile
    frozen = {m["slug"]: (B / "frozen" / f"{m['profile']}.tar.gz").exists() for m in models}
    missing = [s for s, ok in frozen.items() if not ok]
    if not models:
        add("freeze", "建立並凍結 Hermes profile", "blocked", "先完成模型清單", "", "profile/PROFILE.md")
    else:
        add("freeze", "建立並凍結 Hermes profile", "done" if not missing else "gate",
            "全部已凍結" if not missing else
            f"未凍結：{'、'.join(missing)}。建立 profile 需要模型端點與金鑰，由人提供",
            "" if not missing else "照 profile/PROFILE.md §3 做完後：bash scripts/freeze_snapshot.sh <profile>…",
            "profile/PROFILE.md")

    # 4. 執行
    total = len(models) * len(TASKS) * args.repeats
    metas = [B / "runs" / m["slug"] / f"r{r}" / t / "meta.json"
             for m in models for r in range(1, args.repeats + 1) for t in TASKS]
    done_runs = sum(p.exists() for p in metas)
    timeouts = 0
    for p in metas:
        if p.exists():
            try:
                timeouts += bool(json.loads(p.read_text(encoding="utf-8")).get("timed_out"))
            except json.JSONDecodeError:
                pass
    prev_ok = models and not missing
    add("run", f"執行矩陣（{len(models)} 模型 × 4 題 × {args.repeats} 輪）",
        "blocked" if not prev_ok else ("done" if total and done_runs == total else "todo"),
        f"{done_runs}/{total} 完成，超時 {timeouts}", f"bash scripts/run_matrix.sh {args.repeats}", "RUNBOOK.md §4")

    # 5. 匿名化＋自動評分＋評審包
    anon = B / "anon"
    key = B / "anon_key.json"
    n_key = len(json.loads(key.read_text(encoding="utf-8"))["entries"]) if key.exists() else 0
    autos = list(anon.glob("*/task*/auto_scores.json")) if anon.is_dir() else []
    packets = list((B / "packets").glob("task*/*/PROMPT.md"))
    runs_ok = total and done_runs == total
    stale = key.exists() and n_key != done_runs
    st = "blocked" if not runs_ok else ("done" if n_key and len(autos) == n_key and len(packets) == n_key and not stale
                                        else "todo")
    add("pipeline", "匿名化、自動評分、產生評審包", st,
        f"作答 {n_key}，自動評分 {len(autos)}，評審包 {len(packets)}"
        + ("（執行結果比匿名化時多，需加 FORCE=1 重做，已收的評分會作廢）" if stale else ""),
        "bash scripts/judge_pipeline.sh", "RUNBOOK.md §5")

    # 6. LLM 評審、7. 人工評分
    def layer_count(layer):
        need = ok = 0
        for p in (anon.glob("*/task*") if anon.is_dir() else []):
            if not p.is_dir() or not ITEMS[layer][p.name]:
                continue
            need += 1
            f = p / f"{layer}_scores.json"
            ok += f.exists() and not check(f, layer, p.parent.name, p.name, repair=False)
        return ok, need

    pipe_ok = st == "done"
    j_ok, j_need = layer_count("judge")
    if not pipe_ok:
        add("judge", "LLM 評審", "blocked", "先完成評審包", "", "RUNBOOK.md §6")
    elif j_ok == j_need:
        add("judge", "LLM 評審", "done", f"{j_ok}/{j_need} 通過驗證", "", "RUNBOOK.md §6")
    elif args.judge_cmd:
        add("judge", "LLM 評審", "todo", f"{j_ok}/{j_need} 通過驗證；已設定 JUDGE_CMD", "bash scripts/run_judge.sh",
            "RUNBOOK.md §6")
    else:
        add("judge", "LLM 評審", "gate", f"{j_ok}/{j_need} 通過驗證；沒有設定 JUDGE_CMD，"
            "需要人決定評審是誰（設定 JUDGE_CMD，或照清單人工送評）", "bash scripts/run_judge.sh --list", "RUNBOOK.md §6")

    h_ok, h_need = layer_count("human")
    if not pipe_ok:
        add("human", "人工盲測", "blocked", "先完成評審包", "", "human/HUMAN_REVIEW.md")
    else:
        add("human", "人工盲測", "done" if h_ok == h_need else "gate",
            f"{h_ok}/{h_need} 份有人工分數" + ("" if h_ok == h_need else "；這一層必須由人評，agent 不可代填"),
            "" if h_ok == h_need else
            f"填好 {B / 'human' / 'human_scores.csv'} 後：bash scripts/import_human.sh", "human/HUMAN_REVIEW.md")

    # 8. 報告
    report = B / "report" / "report.md"
    score_files = list(anon.glob("*/task*/*_scores.json")) if anon.is_dir() else []
    newest = max((p.stat().st_mtime for p in score_files), default=0)
    fresh = report.exists() and report.stat().st_mtime >= newest
    all_scores = pipe_ok and j_ok == j_need and h_ok == h_need
    add("report", "彙整報告", "done" if fresh and all_scores else ("todo" if pipe_ok else "blocked"),
        ("已是最新" if fresh else "尚未產出或已過期") + ("" if all_scores else "；分數未齊時也能產出暫時版，缺的會列在「缺漏」"),
        "bash scripts/make_report.sh", "RUNBOOK.md §8")

    nxt = next((s for s in steps if s["state"] in ("todo", "gate")), None)
    if args.json:
        print(json.dumps({"steps": steps, "next": nxt}, ensure_ascii=False, indent=2))
        return
    mark = {"done": "✔", "todo": "→", "gate": "✋", "blocked": "·"}
    for i, s in enumerate(steps, 1):
        print(f"{mark[s['state']]} {i}. {s['title']}［{s['state']}］ {s['detail']}")
    print()
    if not nxt:
        print(f"全部完成。報告：{report}")
    else:
        who = "需要人介入" if nxt["state"] == "gate" else "可以直接執行"
        print(f"下一步（{who}）：{nxt['title']}")
        if nxt["command"]:
            print(f"  指令：{nxt['command']}")
        print(f"  說明：{nxt['doc']}")


if __name__ == "__main__":
    main()
