from datetime import datetime, timedelta, timezone

from .errors import ValidationError

# 台灣沒有日光節約時間，固定 UTC+8
TAIPEI = timezone(timedelta(hours=8), "Asia/Taipei")

_FORMATS = (
    "%Y/%m/%d %H:%M:%S",
    "%Y/%m/%d %H:%M",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
)


def parse_timestamp(value: str) -> datetime:
    """把各系統匯出的時間字串轉成 timezone-aware 的 UTC datetime。"""
    s = (value or "").strip()
    if not s:
        raise ValidationError("empty timestamp")
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        dt = None
        for fmt in _FORMATS:
            try:
                dt = datetime.strptime(s, fmt)
                break
            except ValueError:
                continue
        if dt is None:
            raise ValidationError(f"unrecognized timestamp: {value!r}") from None
    if dt.tzinfo is None:
        # 表單系統匯出的無時區時間一律是台灣當地時間
        dt = dt.replace(tzinfo=TAIPEI)
    return dt.astimezone(timezone.utc)


def to_local(dt: datetime) -> datetime:
    return dt.astimezone(TAIPEI)


def local_date(dt: datetime) -> str:
    """回傳台灣當地日期 YYYY-MM-DD。"""
    return to_local(dt).date().isoformat()
