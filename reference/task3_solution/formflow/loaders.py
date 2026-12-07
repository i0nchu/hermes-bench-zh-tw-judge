import asyncio
import csv
import json
from pathlib import Path

from .errors import ValidationError
from .models import RawRow, Record
from .timeutil import parse_timestamp

# 人資系統與 IT 服務台匯出的 CSV 欄位（中文表頭）
CSV_FIELDS = {
    "部門": "department",
    "表單編號": "submission_id",
    "申請人": "applicant",
    "時間戳記": "submitted_at",
    "類別": "category",
    "金額": "amount",
    "備註": "note",
}

# 財務系統 API 匯出的 JSON 欄位
JSON_FIELDS = {
    "id": "submission_id",
    "submitted_at": "submitted_at",
    "dept": "department",
    "applicant": "applicant",
    "category": "category",
    "amount": "amount",
    "note": "note",
}


def _read_csv(path: Path) -> list:
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:  # Excel 匯出的 CSV 帶 BOM
        reader = csv.DictReader(f)
        for line_no, row in enumerate(reader, start=2):
            data = {}
            for k, v in row.items():
                key = (k or "").strip().lstrip("\ufeff")
                if key in CSV_FIELDS:
                    data[CSV_FIELDS[key]] = (v or "").strip()
            rows.append(RawRow(path.name, line_no, data))
    return rows


def _read_json(path: Path) -> list:
    with open(path, encoding="utf-8-sig") as f:
        payload = json.load(f)
    items = payload.get("records", []) if isinstance(payload, dict) else payload
    rows = []
    for idx, item in enumerate(items, start=1):
        data = {JSON_FIELDS[k]: v for k, v in item.items() if k in JSON_FIELDS}
        rows.append(RawRow(path.name, idx, data))
    return rows


async def load_file(path) -> list:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return await asyncio.to_thread(_read_csv, path)
    if suffix == ".json":
        return await asyncio.to_thread(_read_json, path)
    raise ValidationError(f"unsupported file type: {path.name}")


async def load_all(paths) -> list:
    results = await asyncio.gather(*(load_file(p) for p in paths))
    return [row for rows in results for row in rows]


def parse_amount(value) -> float:
    if isinstance(value, bool):
        raise ValidationError(f"invalid amount: {value!r}")
    if isinstance(value, (int, float)):
        amount = float(value)
    else:
        s = str(value or "").strip().replace(",", "").replace("NT$", "").replace("$", "")
        if not s:
            raise ValidationError("empty amount")
        try:
            amount = float(s)
        except ValueError:
            raise ValidationError(f"invalid amount: {value!r}") from None
    if amount < 0:
        raise ValidationError(f"negative amount: {value!r}")
    return round(amount, 2)


def normalize(raw: RawRow) -> Record:
    d = raw.data
    submission_id = str(d.get("submission_id") or "").strip()
    if not submission_id:
        raise ValidationError("missing submission_id")
    return Record(
        submission_id=submission_id,
        submitted_at=parse_timestamp(str(d.get("submitted_at") or "")),
        department=str(d.get("department") or "").strip() or "未分類",
        applicant=str(d.get("applicant") or "").strip(),
        category=str(d.get("category") or "").strip() or "其他",
        amount=parse_amount(d.get("amount")),
        note=str(d.get("note") or "").strip(),
        source=raw.source,
    )
