#!/usr/bin/env python3
"""彙整三層分數與工程營運指標，解除匿名，產出最終報告。

用法：
  python3 report/aggregate.py --runs-root ~/bench-runs/runs --anon-root ~/bench-runs/anon \
      --key ~/bench-runs/anon_key.json --models profile/models.json --out ~/bench-runs/report

輸出：report.md（營運指標表在最上方）、report.json（所有原始數字）。
缺 LLM 評審或人工分數時照樣產出，並在「缺漏」一節列出；該層以 0 計入總分並標註「未完成」。
"""
import argparse
import json
import os
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean

JUDGE = Path(__file__).resolve().parents[1]
ITEMS = json.loads((JUDGE / "judge" / "items.json").read_text(encoding="utf-8"))
TASKS = ["task1", "task2", "task3", "task4"]
LAYERS = ["auto", "judge", "human"]
LAYER_ZH = {"auto": "自動", "judge": "LLM 評審", "human": "人工"}
TASK_ZH = {"task1": "題1 簡報", "task2": "題2 規劃", "task3": "題3 開發", "task4": "題4 文書"}
DIFF_PP = 30  # 人工 vs LLM 評審得分率差距門檻（百分點）


def load_json(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8-sig"))
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def layer_max(layer, task):
    return sum(ITEMS[layer][task].values())


def score_doc(doc):
    if not doc:
        return None, {}
    items = {i["id"]: float(i["score"]) for i in doc.get("items", [])}
    total = doc.get("total")
    return (float(total) if total is not None else sum(items.values())), items


def fmt(x, nd=1, dash="—"):
    if x is None:
        return dash
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def cost_of(meta, model_cfg):
    """models.json 有填單價就用單價 × tokens（以你的合約價為準）；沒填才用 Hermes 的 estimated_cost_usd。"""
    price = (model_cfg or {}).get("price_per_mtok")
    tr = meta.get("transcript") or {}
    if not price or tr.get("input_tokens") is None:
        return float(meta["cost_usd"]) if meta.get("cost_usd") is not None else None
    inp = tr.get("input_tokens") or 0
    out = tr.get("output_tokens") or 0
    cache = tr.get("cache_read_tokens") or 0
    return (max(inp - cache, 0) * price.get("input", 0) + cache * price.get("cache_read", price.get("input", 0))
            + out * price.get("output", 0)) / 1e6


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs-root", required=True, type=Path)
    ap.add_argument("--anon-root", required=True, type=Path)
    ap.add_argument("--key", required=True, type=Path)
    ap.add_argument("--models", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--judge-label", default=os.environ.get("JUDGE_LABEL", ""),
                    help="報告上標示的 LLM 評審名稱（預設讀環境變數 JUDGE_LABEL）")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    key = load_json(args.key)
    models_cfg = {m["slug"]: m for m in load_json(args.models)["models"]}
    order = list(models_cfg)

    runs = []  # 每個 (model, repeat, task) 一列
    missing, flags_rows, diff_rows = [], [], []
    for e in key["entries"]:
        model, rep, task, code = e["model"], e["repeat"], e["task"], e["code"]
        run_dir = args.runs_root / e["run_dir"] if not Path(e["run_dir"]).is_absolute() else Path(e["run_dir"])
        anon_dir = args.anon_root / code / task
        meta = load_json(run_dir / "meta.json") or {}
        row = {"model": model, "repeat": rep, "task": task, "code": code, "meta": meta, "layers": {}, "items": {}}
        for layer in LAYERS:
            if not ITEMS[layer][task]:
                row["layers"][layer] = 0.0
                continue
            doc = load_json(anon_dir / f"{layer}_scores.json")
            total, items = score_doc(doc)
            if total is None:
                missing.append(f"{model} r{rep} {task}（{code}）缺 {LAYER_ZH[layer]}分數")
            row["layers"][layer] = total
            row["items"].update({f"{layer}.{k}": v for k, v in items.items()})
            if doc:
                for fl in doc.get("flags", []) or []:
                    flags_rows.append((model, rep, task, code, LAYER_ZH[layer], fl, doc.get("summary", "")[:120]))
                for note in doc.get("notes", []) or []:
                    flags_rows.append((model, rep, task, code, LAYER_ZH[layer], "note", note[:160]))
        if meta.get("timed_out"):
            flags_rows.append((model, rep, task, code, "執行", "timeout", f"超過 {meta.get('timeout_s')} 秒被中止"))
        if meta.get("human_intervention"):
            flags_rows.append((model, rep, task, code, "執行", "intervention", meta.get("notes", "")[:160]))
        if meta.get("freeze_ok") is False:
            flags_rows.append((model, rep, task, code, "執行", "profile_changed",
                               "、".join(meta.get("freeze_diff", [])[:5])))
        h, u = row["layers"].get("judge"), row["layers"].get("human")
        if h is not None and u is not None and layer_max("human", task):
            hp, up = 100 * h / layer_max("judge", task), 100 * u / layer_max("human", task)
            if abs(hp - up) > DIFF_PP:
                diff_rows.append((model, rep, task, code, hp, up))
        row["total"] = sum(v or 0 for v in row["layers"].values())
        row["cost"] = cost_of(meta, models_cfg.get(model))
        runs.append(row)

    by_model = defaultdict(list)
    for r in runs:
        by_model[r["model"]].append(r)
    models = [m for m in order if m in by_model] + sorted(set(by_model) - set(order))

    # ---------- 營運指標
    ops = {}
    for m in models:
        rs = by_model[m]
        tr = [r["meta"].get("transcript") or {} for r in rs]
        turns = sum(t.get("turns") or 0 for t in tr)
        walls = [r["meta"].get("wall_clock_s") for r in rs if r["meta"].get("wall_clock_s") is not None]
        waits = [t["avg_turn_wait_s"] for t in tr if t.get("avg_turn_wait_s") is not None]
        costs = [r["cost"] for r in rs if r["cost"] is not None]
        reps = sorted({r["repeat"] for r in rs})
        ops[m] = {
            "kind": models_cfg.get(m, {}).get("kind", "?"),
            "runs": len(rs), "repeats": len(reps),
            "wall_clock_min_per_repeat": (sum(walls) / 60 / len(reps)) if walls else None,
            "avg_turn_wait_s": mean(waits) if waits else None,
            "turns": turns,
            "tool_calls": sum(t.get("tool_calls") or 0 for t in tr),
            "tool_errors": sum(t.get("tool_errors") or 0 for t in tr),
            "retries": sum(t.get("retries") or 0 for t in tr),
            "timeouts": sum(1 for r in rs if r["meta"].get("timed_out")),
            "interventions": sum(1 for r in rs if r["meta"].get("human_intervention")),
            "profile_changed": sum(1 for r in rs if r["meta"].get("freeze_ok") is False),
            "input_tokens": sum(t.get("input_tokens") or 0 for t in tr),
            "output_tokens": sum(t.get("output_tokens") or 0 for t in tr),
            "cost_per_repeat": (sum(costs) / len(reps)) if costs else None,
        }

    # ---------- 分數（多次重複取平均）
    scores = {}
    for m in models:
        per_task, per_layer, items = {}, defaultdict(float), defaultdict(list)
        for t in TASKS:
            rs = [r for r in by_model[m] if r["task"] == t]
            if not rs:
                per_task[t] = None
                continue
            per_task[t] = mean(r["total"] for r in rs)
            for layer in LAYERS:
                per_layer[layer] += mean((r["layers"].get(layer) or 0) for r in rs)
            for r in rs:
                for k, v in r["items"].items():
                    items[f"{t}.{k}"].append(v)
        scores[m] = {"tasks": per_task, "layers": dict(per_layer),
                     "total": sum(v or 0 for v in per_task.values()),
                     "items": {k: mean(v) for k, v in items.items()}}

    locals_ = [m for m in models if ops[m]["kind"] == "local"]
    best_local = max((scores[m]["total"] for m in locals_), default=None)

    # ---------- report.md
    L = []
    L.append(f"# Hermes 多模型工程能力基準測試報告\n\n產出時間：{datetime.now():%Y-%m-%d %H:%M}　"
             f"作答數：{len(runs)}　缺漏：{len(missing)}　LLM 評審：{args.judge_label or '未標示'}\n")
    L.append("## 1. 工程營運指標\n")
    L.append("| 模型 | 類型 | 重複次數 | 完工時間（分／輪） | 平均單輪等待（秒） | 回合數 | 工具呼叫 | 工具錯誤 | 重試 | 超時 | 人工介入 | Profile 變動 | 輸入 tokens | 輸出 tokens | 估計成本（每輪） |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for m in models:
        o = ops[m]
        L.append(f"| {m} | {o['kind']} | {o['repeats']} | {fmt(o['wall_clock_min_per_repeat'])} | {fmt(o['avg_turn_wait_s'])} | "
                 f"{o['turns']} | {o['tool_calls']} | {o['tool_errors']} | {o['retries']} | {o['timeouts']} | "
                 f"{o['interventions']} | {o['profile_changed']} | {o['input_tokens']:,} | {o['output_tokens']:,} | "
                 f"{fmt(o['cost_per_repeat'], 2) if o['kind'] != 'local' else '—'} |")
    L.append("\n完工時間是四題加總；「每輪」指四題各跑一次。工具呼叫、重試等為所有作答加總。"
             "平均單輪等待與重試的計算方式見 RUNBOOK「營運指標的定義」。\n")

    L.append("## 2. 總分（滿分 100，每題 25）\n")
    L.append("| 模型 | " + " | ".join(TASK_ZH[t] for t in TASKS) + " | 自動（41） | LLM 評審（39） | 人工（20） | 總分 |")
    L.append("|---|" + "---|" * (len(TASKS) + 4))
    for m in sorted(models, key=lambda x: -scores[x]["total"]):
        s = scores[m]
        L.append(f"| {m} | " + " | ".join(fmt(s["tasks"][t]) for t in TASKS) + " | "
                 + " | ".join(fmt(s["layers"].get(layer)) for layer in LAYERS) + f" | **{fmt(s['total'])}** |")
    L.append("")

    clouds = [m for m in models if ops[m]["kind"] == "cloud"]
    if clouds and best_local is not None:
        L.append("## 3. 雲端 CP 值\n")
        L.append(f"最佳地端總分：{fmt(best_local)}\n")
        L.append("| 雲端模型 | 總分 | 領先最佳地端 | 每輪成本 | 每多 1 分的成本 |")
        L.append("|---|---|---|---|---|")
        for m in clouds:
            gap = scores[m]["total"] - best_local
            c = ops[m]["cost_per_repeat"]
            per = (c / gap) if (c is not None and gap > 0) else None
            L.append(f"| {m} | {fmt(scores[m]['total'])} | {gap:+.1f} | {fmt(c, 2)} | "
                     f"{fmt(per, 3) if per is not None else ('不領先' if gap <= 0 else '—')} |")
        L.append("\n成本幣別與單價見 `models.json`。每輪成本＝四題各跑一次的總花費。\n")

    L.append("## 4. 各題細項（平均）\n")
    for t in TASKS:
        cols = [(layer, iid, mx) for layer in LAYERS for iid, mx in ITEMS[layer][t].items()]
        L.append(f"### {TASK_ZH[t]}\n")
        L.append("| 模型 | " + " | ".join(f"{LAYER_ZH[la]}·{iid}（{mx}）" for la, iid, mx in cols) + " |")
        L.append("|---|" + "---|" * len(cols))
        for m in models:
            it = scores[m]["items"]
            L.append(f"| {m} | " + " | ".join(fmt(it.get(f"{t}.{la}.{iid}")) for la, iid, _ in cols) + " |")
        L.append("")

    L.append("## 5. 紅旗與備註\n")
    if flags_rows:
        L.append("| 模型 | 輪 | 題目 | 代號 | 來源 | 類型 | 說明 |")
        L.append("|---|---|---|---|---|---|---|")
        for row in flags_rows:
            L.append("| " + " | ".join(str(x).replace("|", "／").replace("\n", " ") for x in row) + " |")
    else:
        L.append("無。")
    L.append("")

    L.append(f"## 6. 人工 vs LLM 評審差異清單（得分率差距 > {DIFF_PP} 個百分點）\n")
    if diff_rows:
        L.append("| 模型 | 輪 | 題目 | 代號 | LLM 評審得分率 | 人工得分率 |")
        L.append("|---|---|---|---|---|---|")
        for m, rep, t, c, hp, up in diff_rows:
            L.append(f"| {m} | {rep} | {t} | {c} | {hp:.0f}% | {up:.0f}% |")
    else:
        L.append("無。")
    L.append("")

    L.append("## 7. 缺漏\n")
    L.append("\n".join(f"- {x}" for x in missing) if missing else "無。")
    L.append("")
    (args.out / "report.md").write_text("\n".join(L), encoding="utf-8")
    (args.out / "report.json").write_text(json.dumps(
        {"ops": ops, "scores": scores, "runs": [{k: v for k, v in r.items()} for r in runs],
         "missing": missing, "flags": flags_rows, "diff": diff_rows}, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8")
    print(f"wrote {args.out / 'report.md'}")


if __name__ == "__main__":
    main()
