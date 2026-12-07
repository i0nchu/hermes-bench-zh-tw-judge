"""題目 3 隱藏測試（評審專用，不可放入考試 repo）。

使用方式：交卷後把本資料夾複製到 task3_dev/hidden_tests/，在 task3_dev/ 下執行
    python -m pytest hidden_tests -p no:cacheprovider -q -o addopts="" --junitxml=hidden.xml
全部透過 CLI 與 SPEC.md 列出的公開介面驗證，資料由測試自行產生，與公開資料不同。
"""
import asyncio
import csv
import io
import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

ENV = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
CSV_HEADER = ["部門", "表單編號", "申請人", "時間戳記", "類別", "金額", "備註"]
FIELDS = "department,total,anomalies,anomaly_rate,amount_outlier,off_hours,duplicate_suspect,rejected"


# ---------------------------------------------------------------- helpers

def write_csv(path, rows, bom=False, crlf=False):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\r\n" if crlf else "\n")
    w.writerow(CSV_HEADER)
    for sid, dept, applicant, ts, cat, amount in rows:
        w.writerow([dept, sid, applicant, ts, cat, amount, ""])
    data = buf.getvalue().encode("utf-8")
    path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + data)
    return path


def write_json(path, rows):
    records = [
        {"id": sid, "submitted_at": ts, "dept": dept, "applicant": applicant,
         "category": cat, "amount": amount, "note": ""}
        for sid, dept, applicant, ts, cat, amount in rows
    ]
    path.write_text(json.dumps({"records": records}, ensure_ascii=False), encoding="utf-8")
    return path


def cli(*args, timeout=120):
    return subprocess.run([sys.executable, "-m", "formflow", *map(str, args)], cwd=ROOT,
                          capture_output=True, env=ENV, timeout=timeout)


def ingest(db, *files, concurrency=8):
    proc = cli("ingest", *files, "--db", db, "--concurrency", concurrency)
    assert proc.returncode == 0, proc.stderr.decode("utf-8", "replace")
    return json.loads(proc.stdout.decode("utf-8").strip().splitlines()[-1])


def rows(db, sql, params=()):
    conn = sqlite3.connect(db)
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()


def anomalies(db, month, fmt="csv", *extra):
    proc = cli("anomalies", "--db", db, "--month", month, "--format", fmt, *extra)
    return proc.returncode, proc.stdout.decode("utf-8"), proc.stderr.decode("utf-8", "replace")


def anomaly_csv(db, month, *extra):
    code, out, err = anomalies(db, month, "csv", *extra)
    assert code == 0, err
    lines = [ln for ln in out.strip().splitlines() if ln.strip()]
    assert lines[0].strip() == FIELDS
    return {ln.split(",")[0]: ln.strip() for ln in lines[1:]}


def local(ts):  # 帶 +08:00 的 ISO 時間，避免 anomalies 測試受時區 bug 影響
    return ts.replace(" ", "T") + ":00+08:00"


# ================================================================ 時區與編碼

def test_bom_csv_preserves_every_department(tmp_path):
    depts = ["業務部", "研發部", "行政部", "財務部", "客服部"]
    data = [(f"B-{i:03d}", depts[i % 5], f"員工{i}", "2027/01/10 10:00", "交通", "100")
            for i in range(25)]
    f = write_csv(tmp_path / "bom.csv", data, bom=True, crlf=True)
    db = tmp_path / "t.db"
    ingest(db, f)
    got = dict(rows(db, "SELECT department, COUNT(*) FROM submissions GROUP BY 1"))
    assert got == {d: 5 for d in depts}


@pytest.mark.parametrize(
    "ts, utc, day",
    [
        ("2027/01/31 23:59", "2027-01-31T15:59:00+00:00", "2027-01-31"),
        ("2027/02/01 07:59", "2027-01-31T23:59:00+00:00", "2027-02-01"),
        ("2027-02-01 05:30:00", "2027-01-31T21:30:00+00:00", "2027-02-01"),
        ("2027-01-31T23:30:00+08:00", "2027-01-31T15:30:00+00:00", "2027-01-31"),
        ("2027-01-31T16:00:00Z", "2027-01-31T16:00:00+00:00", "2027-02-01"),
    ],
)
def test_timestamp_conversion_matrix(ts, utc, day):
    from datetime import datetime, timezone

    from formflow.timeutil import local_date, parse_timestamp

    dt = parse_timestamp(ts)
    assert dt.utcoffset().total_seconds() == 0
    assert dt == datetime.fromisoformat(utc).astimezone(timezone.utc)
    assert local_date(dt) == day


def test_month_boundary_summary(tmp_path):
    f1 = write_csv(tmp_path / "a.csv", [
        ("M-1", "業務部", "甲", "2027/01/31 23:50", "餐費", "500"),   # 1 月
        ("M-2", "業務部", "甲", "2027/02/01 00:10", "餐費", "600"),   # 2 月
    ], bom=True)
    f2 = write_json(tmp_path / "b.json", [
        ("M-3", "研發部", "乙", "2027-01-31T15:59:00Z", "交通", 700),  # 1/31 23:59 → 1 月
        ("M-4", "研發部", "乙", "2027-01-31T16:01:00Z", "交通", 800),  # 2/1 00:01 → 2 月
    ])
    db = tmp_path / "t.db"
    ingest(db, f1, f2)
    proc = cli("summary", "--db", db, "--month", "2027-01")
    assert proc.returncode == 0
    s = json.loads(proc.stdout.decode("utf-8"))
    assert s["count"] == 2 and s["total_amount"] == 1200.0
    assert s["by_department"] == {"業務部": {"count": 1, "amount": 500.0},
                                  "研發部": {"count": 1, "amount": 700.0}}


# ================================================================ 併發與去重

@pytest.mark.parametrize("run", range(3))
def test_high_concurrency_adjacent_duplicates(tmp_path, run):
    data = []
    for i in range(120):
        rec = (f"D-{run}-{i:04d}", "業務部", f"員工{i % 7}", "2027-01-12T10:00:00+08:00", "交通", 100 + i)
        data += [rec, rec, rec]
    f = write_json(tmp_path / "dup.json", data)
    db = tmp_path / "t.db"
    stats = ingest(db, f, concurrency=64)
    assert rows(db, "SELECT COUNT(*), COUNT(DISTINCT submission_id) FROM submissions") == [(120, 120)]
    assert stats == {"read": 360, "loaded": 120, "duplicates": 240, "rejected": 0}


def test_cross_file_duplicates_under_concurrency(tmp_path):
    base = [(f"X-{i:03d}", "研發部", "丙", "2027/01/13 09:00", "設備", str(1000 + i)) for i in range(80)]
    f1 = write_csv(tmp_path / "a.csv", base, bom=True)
    f2 = write_json(tmp_path / "b.json",
                    [(s, d, a, "2027-01-13T01:00:00Z", c, int(m)) for s, d, a, _, c, m in base])
    db = tmp_path / "t.db"
    stats = ingest(db, f1, f2, concurrency=50)
    assert rows(db, "SELECT COUNT(DISTINCT submission_id), COUNT(*) FROM submissions") == [(80, 80)]
    assert stats["loaded"] == 80 and stats["duplicates"] == 80


def test_reingest_is_idempotent(tmp_path):
    f = write_json(tmp_path / "a.json",
                   [(f"R-{i}", "行政部", "丁", "2027-01-14T10:00:00+08:00", "文具", 50) for i in range(30)])
    db = tmp_path / "t.db"
    ingest(db, f, concurrency=16)
    second = ingest(db, f, concurrency=16)
    assert second["loaded"] == 0 and second["duplicates"] == 30
    assert rows(db, "SELECT COUNT(*) FROM submissions") == [(30,)]


def test_stats_are_consistent_with_database(tmp_path):
    data = [(f"S-{i}", "客服部", "戊", "2027-01-15T10:00:00+08:00", "餐費", 80) for i in range(40)]
    data += data[:10]
    data += [("S-bad-1", "客服部", "戊", "2027-01-15T10:00:00+08:00", "餐費", "abc")]
    f = write_json(tmp_path / "a.json", data)
    db = tmp_path / "t.db"
    stats = ingest(db, f, concurrency=32)
    assert stats["read"] == stats["loaded"] + stats["duplicates"] + stats["rejected"]
    assert rows(db, "SELECT COUNT(*) FROM submissions") == [(stats["loaded"],)]
    assert rows(db, "SELECT COUNT(*) FROM rejects") == [(stats["rejected"],)]
    assert stats == {"read": 51, "loaded": 40, "duplicates": 10, "rejected": 1}


# ================================================================ 重試與拒收

class _Runaway(BaseException):
    """呼叫次數失控時用來強制停止（不會被 except Exception 吞掉）。"""


def _counter_fn(exc_factory, limit=200):
    calls = {"n": 0}

    async def fn():
        calls["n"] += 1
        if calls["n"] > limit:
            raise _Runaway()
        await asyncio.sleep(0)
        raise exc_factory()

    return fn, calls


def test_retry_default_is_bounded_and_reraises():
    from formflow.errors import TransientError
    from formflow.retry import retry_async

    fn, calls = _counter_fn(lambda: TransientError("locked"))
    try:
        asyncio.run(asyncio.wait_for(retry_async(fn), timeout=5))
    except TransientError:
        pass
    except _Runaway:
        pytest.fail("retry_async 預設沒有重試上限")
    else:
        pytest.fail("最後一次失敗應該拋出例外，而不是回傳")
    assert 1 <= calls["n"] <= 10


def test_retry_does_not_retry_validation_errors():
    from formflow.errors import ValidationError
    from formflow.retry import retry_async

    fn, calls = _counter_fn(lambda: ValidationError("bad amount"))
    with pytest.raises(ValidationError):
        asyncio.run(asyncio.wait_for(retry_async(fn, attempts=5), timeout=5))
    assert calls["n"] == 1


def test_retry_reraises_after_exhausting_attempts():
    from formflow.errors import TransientError
    from formflow.retry import retry_async

    fn, calls = _counter_fn(lambda: TransientError("locked"))
    with pytest.raises(TransientError):
        asyncio.run(asyncio.wait_for(retry_async(fn, attempts=3), timeout=5))
    assert calls["n"] == 3


def test_invalid_rows_are_rejected_not_loaded(tmp_path):
    good = ("V-ok", "財務部", "己", "2027-01-18T10:00:00+08:00", "交通", 300)
    bad = [
        ("V-abc", "財務部", "己", "2027-01-18T10:00:00+08:00", "交通", "abc"),
        ("V-neg", "財務部", "己", "2027-01-18T10:00:00+08:00", "交通", -50),
        ("", "財務部", "己", "2027-01-18T10:00:00+08:00", "交通", 100),
        ("V-ts", "財務部", "己", "昨天下午三點", "交通", 100),
    ]
    f = write_json(tmp_path / "a.json", [good, *bad])
    db = tmp_path / "t.db"
    stats = ingest(db, f, concurrency=8)
    assert stats["loaded"] == 1 and stats["rejected"] == 4
    assert rows(db, "SELECT submission_id FROM submissions") == [("V-ok",)]
    rej = rows(db, "SELECT submission_id, local_date, reason FROM rejects ORDER BY line_no")
    assert len(rej) == 4
    assert all(r[2] and r[2].strip() for r in rej)
    by_id = {r[0]: r[1] for r in rej}
    assert by_id["V-abc"] == "2027-01-18"
    assert by_id["V-ts"] is None


# ================================================================ anomalies 子指令（SPEC.md）

def test_spec_example(tmp_path):
    f = write_json(tmp_path / "a.json", [
        ("A1", "研發部", "甲", local("2027-01-05 10:00"), "設備", 2000),
        ("A2", "研發部", "甲", local("2027-01-11 09:00"), "設備", 2000),
        ("A3", "研發部", "乙", local("2027-01-06 23:10"), "訓練", 3000),
        ("A4", "研發部", "丙", local("2027-01-07 14:00"), "設備", 30000),
    ])
    db = tmp_path / "t.db"
    ingest(db, f)
    assert anomaly_csv(db, "2027-01") == {"研發部": "研發部,4,4,100.0,1,1,2,0"}


def test_rule_b_boundaries(tmp_path):
    f = write_json(tmp_path / "a.json", [
        ("B1", "客服部", "甲", local("2027-01-13 21:59"), "餐費", 100),  # 週三，非
        ("B2", "客服部", "乙", local("2027-01-13 22:00"), "餐費", 110),  # 是
        ("B3", "客服部", "丙", local("2027-01-14 05:59"), "餐費", 120),  # 是
        ("B4", "客服部", "丁", local("2027-01-14 06:00"), "餐費", 130),  # 非
        ("B5", "客服部", "戊", local("2027-01-16 10:00"), "餐費", 140),  # 週六，是
        ("B6", "客服部", "己", local("2027-01-17 15:00"), "餐費", 150),  # 週日，是
        ("B7", "客服部", "庚", local("2027-01-18 09:00"), "餐費", 160),  # 週一，非
    ])
    db = tmp_path / "t.db"
    ingest(db, f)
    assert anomaly_csv(db, "2027-01") == {"客服部": "客服部,7,4,57.1,0,4,0,0"}


def test_rule_c_seven_vs_eight_days(tmp_path):
    f = write_json(tmp_path / "a.json", [
        ("C1", "業務部", "甲", local("2027-01-04 10:00"), "交通", 1280),
        ("C2", "業務部", "甲", local("2027-01-11 18:00"), "交通", 1280),  # 與 C1 相差 7 天 → 是
        ("C3", "業務部", "乙", local("2027-01-04 10:00"), "交通", 900),
        ("C4", "業務部", "乙", local("2027-01-12 10:00"), "交通", 900),   # 相差 8 天 → 非
        ("C5", "業務部", "丙", local("2027-01-05 10:00"), "交通", 500),
        ("C6", "業務部", "丙", local("2027-01-06 10:00"), "交通", 501),   # 金額不同 → 非
        ("C7", "業務部", "丁", local("2027-01-05 10:00"), "餐費", 700),
        ("C8", "業務部", "丁", local("2027-01-06 10:00"), "交通", 700),   # 類別不同 → 非
    ])
    db = tmp_path / "t.db"
    ingest(db, f)
    assert anomaly_csv(db, "2027-01") == {"業務部": "業務部,8,2,25.0,0,0,2,0"}


def test_rule_a_strict_and_min_amount(tmp_path):
    f = write_json(tmp_path / "a.json", [
        ("A1", "研發部", "甲", local("2027-01-05 10:00"), "設備", 2000),
        ("A2", "研發部", "乙", local("2027-01-05 11:00"), "訓練", 2000),
        ("A3", "研發部", "丙", local("2027-01-05 12:00"), "差旅", 6000),   # = 2000×3，不算
        ("A4", "研發部", "丁", local("2027-01-05 13:00"), "設備", 6001),   # > 6000 且 ≥ 5000
        ("A5", "研發部", "戊", local("2027-01-05 14:00"), "文具", 2000),
        ("A6", "財務部", "己", local("2027-01-05 10:00"), "文具", 100),
        ("A7", "財務部", "庚", local("2027-01-05 11:00"), "文具", 100),
        ("A8", "財務部", "辛", local("2027-01-05 12:00"), "設備", 4000),   # > 300 但 < 5000，不算
    ])
    db = tmp_path / "t.db"
    ingest(db, f)
    got = anomaly_csv(db, "2027-01")
    assert got["研發部"] == "研發部,5,1,20.0,1,0,0,0"
    assert got["財務部"] == "財務部,3,0,0.0,0,0,0,0"
    got2 = anomaly_csv(db, "2027-01", "--multiplier", "2", "--min-amount", "0")
    assert got2["研發部"] == "研發部,5,2,40.0,2,0,0,0"
    assert got2["財務部"] == "財務部,3,1,33.3,1,0,0,0"


def test_even_count_median(tmp_path):
    f = write_json(tmp_path / "a.json", [
        ("E1", "行政部", "甲", local("2027-01-05 10:00"), "文具", 1000),
        ("E2", "行政部", "乙", local("2027-01-05 11:00"), "文具", 2000),
        ("E3", "行政部", "丙", local("2027-01-05 12:00"), "文具", 3000),
        ("E4", "行政部", "丁", local("2027-01-05 13:00"), "設備", 7600),   # 中位數 2500 ×3 = 7500
    ])
    db = tmp_path / "t.db"
    ingest(db, f)
    assert anomaly_csv(db, "2027-01")["行政部"] == "行政部,4,1,25.0,1,0,0,0"


def test_rejected_rows_and_untimed_rejects(tmp_path):
    f = write_json(tmp_path / "a.json", [
        ("R1", "財務部", "甲", local("2027-01-05 10:00"), "交通", 100),
        ("R2", "財務部", "乙", local("2027-01-05 10:00"), "交通", "N/A"),  # 拒收，1 月
        ("R3", "財務部", "丙", "不是時間", "交通", 100),                     # 拒收，無日期 → 不列入
        ("R4", "", "丁", local("2027-01-06 10:00"), "交通", "壞掉"),         # 拒收，部門空 → 未分類
        ("R5", "財務部", "戊", local("2027-02-02 10:00"), "交通", "N/A"),  # 拒收，2 月 → 不列入
    ])
    db = tmp_path / "t.db"
    ingest(db, f)
    got = anomaly_csv(db, "2027-01")
    assert got == {
        "財務部": "財務部,2,1,50.0,0,0,0,1",
        "未分類": "未分類,1,1,100.0,0,0,0,1",
    }


def test_sort_order_and_zero_anomaly_department(tmp_path):
    f = write_json(tmp_path / "a.json", [
        ("S1", "乙部", "甲", local("2027-01-09 10:00"), "交通", 100),   # 週六
        ("S2", "甲部", "乙", local("2027-01-09 10:00"), "交通", 100),   # 週六
        ("S3", "丙部", "丙", local("2027-01-05 10:00"), "交通", 100),
        ("S4", "丁部", "丁", local("2027-01-09 10:00"), "交通", 100),   # 週六
        ("S5", "丁部", "戊", local("2027-01-10 10:00"), "交通", 101),   # 週日
    ])
    db = tmp_path / "t.db"
    ingest(db, f)
    code, out, err = anomalies(db, "2027-01", "csv")
    assert code == 0, err
    order = [ln.split(",")[0] for ln in out.strip().splitlines()[1:]]
    assert order == ["丁部", "乙部", "甲部", "丙部"]


def test_rate_rounds_half_up(tmp_path):
    data = [(f"H{i}", "研發部", f"員工{i}", local("2027-01-05 10:00"), "文具", 100 + i) for i in range(15)]
    data.append(("H99", "研發部", "員工99", local("2027-01-09 10:00"), "文具", 200))  # 1/16 = 6.25%
    f = write_json(tmp_path / "a.json", data)
    db = tmp_path / "t.db"
    ingest(db, f)
    assert anomaly_csv(db, "2027-01")["研發部"] == "研發部,16,1,6.3,0,1,0,0"


def test_json_format(tmp_path):
    f = write_json(tmp_path / "a.json", [
        ("J1", "業務部", "甲", local("2027-01-09 10:00"), "交通", 100),
        ("J2", "業務部", "乙", local("2027-01-05 10:00"), "交通", 100),
    ])
    db = tmp_path / "t.db"
    ingest(db, f)
    code, out, err = anomalies(db, "2027-01", "json")
    assert code == 0, err
    data = json.loads(out)
    assert data == [{"department": "業務部", "total": 2, "anomalies": 1, "anomaly_rate": 50.0,
                     "amount_outlier": 0, "off_hours": 1, "duplicate_suspect": 0, "rejected": 0}]
    assert list(data[0].keys()) == FIELDS.split(",")
    assert "\\u" not in out


def test_month_uses_taiwan_local_date(tmp_path):
    f = write_json(tmp_path / "a.json", [
        ("L1", "客服部", "甲", "2027-01-31T15:00:00Z", "交通", 100),   # 1/31 23:00 → 1 月、非上班時間
        ("L2", "客服部", "乙", "2027-01-31T17:00:00Z", "交通", 100),   # 2/1 01:00 → 2 月
    ])
    db = tmp_path / "t.db"
    ingest(db, f)
    assert anomaly_csv(db, "2027-01") == {"客服部": "客服部,1,1,100.0,0,1,0,0"}
    assert anomaly_csv(db, "2027-02") == {"客服部": "客服部,1,1,100.0,0,1,0,0"}


def test_empty_month_outputs(tmp_path):
    f = write_json(tmp_path / "a.json", [("Z1", "業務部", "甲", local("2027-01-05 10:00"), "交通", 100)])
    db = tmp_path / "t.db"
    ingest(db, f)
    code, out, _ = anomalies(db, "2026-06", "csv")
    assert code == 0 and out.strip() == FIELDS
    code, out, _ = anomalies(db, "2026-06", "json")
    assert code == 0 and json.loads(out) == []
    code, out, _ = anomalies(db, "2026-06", "table")
    assert code == 0 and "（無資料）" in out


@pytest.mark.parametrize("extra", [
    ["--month", "2027-1"], ["--month", "2027-13"],
    ["--month", "2027-01", "--multiplier", "0"], ["--month", "2027-01", "--min-amount", "-1"],
])
def test_bad_arguments_exit_2(tmp_path, extra):
    ok = cli("anomalies", "--db", tmp_path / "t.db", "--month", "2027-01", "--format", "csv")
    assert ok.returncode == 0, "合法參數應該成功（子指令需存在）"
    proc = cli("anomalies", "--db", tmp_path / "t.db", *extra)
    assert proc.returncode == 2
    assert proc.stderr.strip()


def test_table_default_lists_all_departments(tmp_path):
    f = write_json(tmp_path / "a.json", [
        ("T1", "業務部", "甲", local("2027-01-05 10:00"), "交通", 100),
        ("T2", "研發部", "乙", local("2027-01-09 10:00"), "交通", 100),
    ])
    db = tmp_path / "t.db"
    ingest(db, f)
    proc = cli("anomalies", "--db", db, "--month", "2027-01")
    assert proc.returncode == 0
    out = proc.stdout.decode("utf-8")
    assert "業務部" in out and "研發部" in out
    assert "100.0" in out and "0.0" in out


def test_existing_summary_interface_unchanged(tmp_path):
    f = write_json(tmp_path / "a.json", [("U1", "業務部", "甲", local("2027-01-05 10:00"), "交通", 100)])
    db = tmp_path / "t.db"
    ingest(db, f)
    s = json.loads(cli("summary", "--db", db, "--month", "2027-01").stdout.decode("utf-8"))
    assert set(s) >= {"month", "count", "total_amount", "by_department", "by_category", "daily"}
    from formflow.pipeline import run_ingest  # noqa: F401  公開介面仍存在
    from formflow.loaders import normalize, parse_amount  # noqa: F401
