from dataclasses import dataclass
from datetime import datetime

from .timeutil import local_date


@dataclass(frozen=True)
class Record:
    submission_id: str
    submitted_at: datetime  # timezone-aware，UTC
    department: str
    applicant: str
    category: str
    amount: float
    note: str = ""
    source: str = ""

    @property
    def local_date(self) -> str:
        return local_date(self.submitted_at)


@dataclass
class RawRow:
    """loader 讀出、尚未驗證的一列資料；data 的 key 已換成內部欄位名稱。"""

    source: str
    line_no: int
    data: dict
