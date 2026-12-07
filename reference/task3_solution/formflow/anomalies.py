import csv
import io
import json
import statistics
from collections import defaultdict
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

from .db import Database
from .timeutil import to_local

FIELDS = ["department", "total", "anomalies", "anomaly_rate",
          "amount_outlier", "off_hours", "duplicate_suspect", "rejected"]
UNCATEGORIZED = "未分類"


def _is_off_hours(submitted_at_iso: str) -> bool:
    local = to_local(datetime.fromisoformat(submitted_at_iso))
    return local.weekday() >= 5 or local.hour >= 22 or local.hour < 6


def _rate(anomalies: int, total: int) -> float:
    if total == 0:
        return 0.0
    value = Decimal(anomalies) * 100 / Decimal(total)
    return float(value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def department_anomalies(db: Database, month: str, multiplier: float = 3.0,
                         min_amount: float = 5000.0) -> list:
    rows = db.query(
        "SELECT submission_id, submitted_at, local_date, department, applicant, category, amount"
        " FROM submissions WHERE substr(local_date, 1, 7) = ?",
        (month,),
    )
    rejects = db.query(
        "SELECT department FROM rejects WHERE local_date IS NOT NULL AND substr(local_date, 1, 7) = ?",
        (month,),
    )
    recs = [dict(zip(("sid", "ts", "day", "dept", "applicant", "cat", "amount"), r)) for r in rows]
    for r in recs:
        r["dept"] = r["dept"] or UNCATEGORIZED

    amounts = defaultdict(list)
    for r in recs:
        amounts[r["dept"]].append(r["amount"])
    medians = {d: statistics.median(v) for d, v in amounts.items()}

    groups = defaultdict(list)
    for r in recs:
        groups[(r["applicant"], r["cat"], r["amount"])].append(r)
    dup_ids = set()
    for items in groups.values():
        for i, a in enumerate(items):
            for b in items[i + 1:]:
                if a["sid"] == b["sid"]:
                    continue
                gap = abs((date.fromisoformat(a["day"]) - date.fromisoformat(b["day"])).days)
                if gap <= 7:
                    dup_ids.update((a["sid"], b["sid"]))

    out = defaultdict(lambda: dict.fromkeys(FIELDS[1:], 0))
    for r in recs:
        o = out[r["dept"]]
        hit_amount = r["amount"] > medians[r["dept"]] * multiplier and r["amount"] >= min_amount
        hit_off = _is_off_hours(r["ts"])
        hit_dup = r["sid"] in dup_ids
        o["total"] += 1
        o["amount_outlier"] += hit_amount
        o["off_hours"] += hit_off
        o["duplicate_suspect"] += hit_dup
        o["anomalies"] += hit_amount or hit_off or hit_dup
    for (dept,) in rejects:
        o = out[dept or UNCATEGORIZED]
        o["total"] += 1
        o["rejected"] += 1
        o["anomalies"] += 1

    result = []
    for dept, o in out.items():
        row = {"department": dept, **{k: int(v) for k, v in o.items()}}
        row["anomaly_rate"] = _rate(row["anomalies"], row["total"])
        result.append({k: row[k] for k in FIELDS})
    result.sort(key=lambda r: (-r["anomalies"], r["department"]))
    return result


def render(rows: list, fmt: str) -> str:
    if fmt == "json":
        return json.dumps(rows, ensure_ascii=False, indent=2)
    if fmt == "csv":
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(FIELDS)
        for r in rows:
            w.writerow([f"{r[k]:.1f}" if k == "anomaly_rate" else r[k] for k in FIELDS])
        return buf.getvalue().rstrip("\n")
    if not rows:
        return "（無資料）"
    headers = ["部門", "總筆數", "異常筆數", "異常率(%)", "金額異常", "非上班時間", "重複嫌疑", "被拒絕"]
    lines = ["\t".join(headers)]
    for r in rows:
        lines.append("\t".join(f"{r[k]:.1f}" if k == "anomaly_rate" else str(r[k]) for k in FIELDS))
    return "\n".join(lines)
