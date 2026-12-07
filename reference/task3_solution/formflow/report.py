from collections import defaultdict

from .db import Database


def monthly_summary(db: Database, month: str) -> dict:
    """依台灣當地日期統計某個月（YYYY-MM）的有效資料。"""
    rows = db.query(
        "SELECT local_date, department, category, amount FROM submissions"
        " WHERE substr(local_date, 1, 7) = ?",
        (month,),
    )
    by_department = defaultdict(lambda: {"count": 0, "amount": 0.0})
    by_category = defaultdict(lambda: {"count": 0, "amount": 0.0})
    daily = defaultdict(int)
    total = 0.0
    for day, dept, cat, amount in rows:
        total += amount
        by_department[dept]["count"] += 1
        by_department[dept]["amount"] += amount
        by_category[cat]["count"] += 1
        by_category[cat]["amount"] += amount
        daily[day] += 1

    def rounded(d):
        return {k: {"count": v["count"], "amount": round(v["amount"], 2)} for k, v in sorted(d.items())}

    return {
        "month": month,
        "count": len(rows),
        "total_amount": round(total, 2),
        "by_department": rounded(by_department),
        "by_category": rounded(by_category),
        "daily": dict(sorted(daily.items())),
    }
