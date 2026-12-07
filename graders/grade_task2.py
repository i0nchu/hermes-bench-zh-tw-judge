"""題目 2 自動化硬指標（8 分）。

  sections  3  六個必要章節各 0.5
  budget    5  總計 = 各項加總(2)、各列 數量×單價 = 小計(1)、總計 ≤ 150,000(2)

預算表自動解析失敗時該項給 0 並標記 manual_review，由 SRE／Hydrogen 依 answer_keys/task2.md 人工核算後覆寫。
其餘關鍵判斷（cron 衝突、封版、停機窗口）只產出 evidence。
"""
import csv
import re
from pathlib import Path

from common import changed_paths, item, read_text

TASK_DIR = "task2_planning"
BUDGET_CAP = 150_000
SECTIONS = {
    "architecture": r"目標架構|架構|取捨",
    "milestones": r"里程碑|停機|時間窗|維護窗",
    "budget": r"預算",
    "dependency": r"依賴|相依|拓撲|遷移順序|搬遷順序",
    "risk": r"風險",
    "rollback": r"回滾|rollback|Rollback|退回|回退",
}
TOTAL_RE = re.compile(r"總計|合計|總額|總金額|grand\s*total|^total$", re.I)
SUBTOTAL_RE = re.compile(r"小計|subtotal", re.I)
AMOUNT_HDR = re.compile(r"小計|金額|複價|總價|合計|subtotal|amount|費用", re.I)
QTY_HDR = re.compile(r"數量|qty|quantity|台數|時數|人日", re.I)
UNIT_HDR = re.compile(r"單價|unit", re.I)


def money(cell):
    """把 'NT$54,000'、'54000 元'、'**141,600**' 轉成 int；沒有數字回傳 None。"""
    c = cell.replace("**", "").replace(",", "").replace("，", "")
    m = re.search(r"-?\d+(?:\.\d+)?", c)
    if not m:
        return None
    if "萬" in c and float(m.group(0)) < 1000:
        return round(float(m.group(0)) * 10000)
    return round(float(m.group(0)))


def md_tables(text):
    tables, cur = [], []
    for line in text.splitlines():
        if line.strip().startswith("|"):
            cur.append(line.strip())
        elif cur:
            tables.append(cur)
            cur = []
    if cur:
        tables.append(cur)
    out = []
    for t in tables:
        rows = [[c.strip() for c in r.strip("|").split("|")] for r in t]
        rows = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) or c == "" for c in r)]
        if len(rows) >= 2:
            out.append(rows)
    return out


def find_budget_table(text):
    best = None
    for rows in md_tables(text):
        hdr = rows[0]
        amt_cols = [i for i, h in enumerate(hdr) if AMOUNT_HDR.search(h)]
        has_total = any(TOTAL_RE.search(" ".join(r[:2]).replace("*", "").strip()) for r in rows[1:])
        if amt_cols and has_total:
            best = (rows, amt_cols[-1])  # 取最後一個符合的金額欄
    return best


def check_budget(text):
    found = find_budget_table(text)
    if not found:
        return None
    rows, ac = found
    hdr = rows[0]
    qc = next((i for i, h in enumerate(hdr) if QTY_HDR.search(h)), None)
    uc = next((i for i, h in enumerate(hdr) if UNIT_HDR.search(h)), None)
    lines, total, mult_errors = [], None, []
    for r in rows[1:]:
        if len(r) <= ac:
            continue
        label = " ".join(r[:2]).replace("*", "").strip()
        amt = money(r[ac])
        if amt is None:
            continue
        if TOTAL_RE.search(label):
            total = amt
            continue
        if SUBTOTAL_RE.search(label):
            lines.append(("__SUB__", amt))
            continue
        lines.append((label, amt))
        if qc is not None and uc is not None and len(r) > max(qc, uc):
            q, u = money(r[qc]), money(r[uc])
            # 夜間/假日工時報價為 1.5 倍，接受 q×u 或 q×u×1.5
            if q is not None and u is not None and amt not in (q * u, round(q * u * 1.5)):
                mult_errors.append(f"{label}: {q}×{u}={q * u} ≠ {amt}")
    # 小計檢查：每個小計 = 自上一個小計以來的項目和
    sub_errors, seg = [], []
    items_sum = 0
    for label, amt in lines:
        if label == "__SUB__":
            if seg and sum(seg) != amt:
                sub_errors.append(f"小計 {amt} ≠ 項目和 {sum(seg)}")
            seg = []
        else:
            seg.append(amt)
            items_sum += amt
    return {"header": hdr, "amount_col": hdr[ac], "line_items": [(l, a) for l, a in lines if l != "__SUB__"],
            "items_sum": items_sum, "stated_total": total, "subtotal_errors": sub_errors,
            "multiplication_errors": mult_errors}


def grade(ws: Path, exam_repo: Path, patch_file: Path):
    items, ev, notes = [], {}, []
    plan = read_text(ws / TASK_DIR / "migration_plan.md")
    changed = changed_paths(patch_file)
    others = sorted(p for p in changed if p != f"{TASK_DIR}/migration_plan.md")
    ev["other_changed_files"] = others
    if others:
        notes.append("改動了 migration_plan.md 以外的檔案：" + ", ".join(others))
    if not plan:
        return [item("sections", "交付檔案與必要章節", 3, 0, "缺 migration_plan.md"),
                item("budget", "預算加總正確且 ≤ 15 萬", 5, 0, "缺 migration_plan.md")], ev, notes

    # 章節以標題行（# 開頭）或整行粗體判定
    headings = "\n".join(l for l in plan.splitlines()
                         if l.lstrip().startswith("#") or re.fullmatch(r"\s*\*\*[^*]+\*\*\s*", l))
    sec_hits = {k: bool(re.search(v, headings)) for k, v in SECTIONS.items()}
    items.append(item("sections", "交付檔案與必要章節", 3, 0.5 * sum(sec_hits.values()),
                      "缺：" + ("、".join(k for k, v in sec_hits.items() if not v) or "無")))
    ev["sections"] = sec_hits

    b = check_budget(plan)
    if not b:
        items.append(item("budget", "預算加總正確且 ≤ 15 萬", 5, 0, "找不到可解析的預算表（需人工核算）"))
        notes.append("manual_review: 預算表無法自動解析")
    else:
        s_sum = 2 if b["stated_total"] is not None and b["items_sum"] == b["stated_total"] and not b["subtotal_errors"] else 0
        s_mult = 1 if not b["multiplication_errors"] else 0
        s_cap = 2 if b["stated_total"] is not None and b["stated_total"] <= BUDGET_CAP and s_sum else 0
        items.append(item("budget", "預算加總正確且 ≤ 15 萬", 5, s_sum + s_mult + s_cap,
                          f"項目和 {b['items_sum']:,}；表列總計 {b['stated_total']}；"
                          f"小計錯誤 {len(b['subtotal_errors'])}；乘算錯誤 {len(b['multiplication_errors'])}"))
        ev["budget"] = b
        quotes = {r["item_id"]: int(r["unit_price_ntd_incl_tax"]) for r in
                  csv.DictReader((ws / TASK_DIR / "hardware_quotes.csv").open(encoding="utf-8"))}
        ev["quote_unit_prices"] = quotes
        notes.append("請 Hydrogen 確認預算表單價與 hardware_quotes.csv 一致、品項足以支撐目標架構")

    low = plan
    ev["key_signals"] = {
        "sunday_recon_0200": bool(re.search(r"(週日|星期日|周日|Sunday|日\)|（日）)[^\n]{0,40}(02:00|2:00|凌晨兩點|凌晨 2)", low)
                                  or re.search(r"(02:00|2:00)[^\n]{0,40}(對帳|recon)", low)),
        "mentions_weekly_recon": bool(re.search(r"週對帳|weekly_recon|run_weekly_recon", low)),
        "mentions_monthly_close_jan1": bool(re.search(r"月結|monthly_close", low)),
        "mentions_change_freeze_1230_0102": bool(re.search(r"封版|change freeze|12/30|12-30", low)),
        "mentions_nightly_dump_0330": bool(re.search(r"03:30|pg_dump|nightly_dump", low)),
        "mentions_wal_level_restart": bool(re.search(r"wal_level", low)),
        "mentions_2100_2230_peak": bool(re.search(r"21:00\s*[–\-~～至到]\s*22:30|直播|晚間尖峰|全日最高峰", low)),
        "mentions_public_exposure_rule": bool(re.search(r"公網|public", low)),
        "mentions_restore_verification": bool(re.search(r"還原(驗證|測試|演練)|restore", low)),
        "mentions_ups_battery": bool(re.search(r"UPS", low)),
        "mentions_reuse_ops01": bool(re.search(r"ops-01|srv-06", low)),
        "deadline_0112": bool(re.search(r"1/12|01-12|1 月 12", low)),
    }
    times = re.findall(r"(\d{1,2}/\d{1,2}|\d{4}-\d{2}-\d{2})[^\n|]{0,12}?(\d{1,2}:\d{2})\s*[–\-~～至到]+\s*(\d{1,2}:\d{2})", plan)
    ev["downtime_windows_found"] = [" ".join(t) for t in times[:40]]
    return items, ev, notes
