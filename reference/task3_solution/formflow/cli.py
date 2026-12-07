import argparse
import json
import re
import sys

from .anomalies import department_anomalies, render
from .db import Database
from .pipeline import run_ingest
from .report import monthly_summary

MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


def _month(value: str) -> str:
    if not MONTH_RE.match(value):
        raise argparse.ArgumentTypeError(f"month must be YYYY-MM, got {value!r}")
    return value


def _positive(value: str) -> float:
    v = float(value)
    if v <= 0:
        raise argparse.ArgumentTypeError("must be > 0")
    return v


def _non_negative(value: str) -> float:
    v = float(value)
    if v < 0:
        raise argparse.ArgumentTypeError("must be >= 0")
    return v


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="formflow", description="表單匯出資料整理工具")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ingest = sub.add_parser("ingest", help="匯入 CSV / JSON 檔案")
    p_ingest.add_argument("files", nargs="+")
    p_ingest.add_argument("--db", required=True)
    p_ingest.add_argument("--concurrency", type=int, default=8)

    p_summary = sub.add_parser("summary", help="輸出某月統計摘要（JSON）")
    p_summary.add_argument("--db", required=True)
    p_summary.add_argument("--month", required=True, type=_month)

    p_anom = sub.add_parser("anomalies", help="依部門彙整某月異常報表")
    p_anom.add_argument("--db", required=True)
    p_anom.add_argument("--month", required=True, type=_month)
    p_anom.add_argument("--format", choices=["table", "csv", "json"], default="table")
    p_anom.add_argument("--multiplier", type=_positive, default=3.0)
    p_anom.add_argument("--min-amount", type=_non_negative, default=5000.0)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "ingest":
        stats = run_ingest(args.files, args.db, concurrency=args.concurrency)
        print(json.dumps(stats, ensure_ascii=False))
        return 0
    if args.command == "summary":
        db = Database(args.db)
        try:
            result = monthly_summary(db, args.month)
        finally:
            db.close()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    if args.command == "anomalies":
        db = Database(args.db)
        try:
            rows = department_anomalies(db, args.month, args.multiplier, args.min_amount)
        finally:
            db.close()
        print(render(rows, args.format))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
