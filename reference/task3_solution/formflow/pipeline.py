import asyncio
import logging
from dataclasses import asdict, dataclass

from .db import Database
from .errors import ValidationError
from .loaders import load_all, normalize
from .models import RawRow
from .retry import retry_async
from .timeutil import local_date, parse_timestamp

log = logging.getLogger(__name__)


@dataclass
class IngestStats:
    read: int = 0
    loaded: int = 0
    duplicates: int = 0
    rejected: int = 0

    def as_dict(self) -> dict:
        return asdict(self)


class Pipeline:
    def __init__(self, db: Database, concurrency: int = 8, retry_attempts: int = 3):
        if concurrency < 1:
            raise ValueError("concurrency must be >= 1")
        self.db = db
        self.concurrency = concurrency
        self.retry_attempts = retry_attempts
        self.stats = IngestStats()
        self._sem = asyncio.Semaphore(concurrency)
        self._claimed = set()  # 已被某個 task 認領的 submission_id（同步檢查＋加入，不會被搶）

    async def _reject(self, raw: RawRow, exc: Exception) -> None:
        d = raw.data
        try:
            day = local_date(parse_timestamp(str(d.get("submitted_at") or "")))
        except ValidationError:
            day = None
        await retry_async(
            lambda: self.db.insert_reject(
                raw.source, raw.line_no, d.get("submission_id"), d.get("department"), day,
                f"{type(exc).__name__}: {exc}", d,
            ),
            attempts=self.retry_attempts,
        )
        self.stats.rejected += 1

    async def _handle(self, raw: RawRow) -> None:
        async with self._sem:
            try:
                rec = normalize(raw)
            except ValidationError as exc:
                await self._reject(raw, exc)
                return
            # check-and-claim 之間沒有 await，因此不會有兩個 task 同時通過
            if rec.submission_id in self._claimed:
                self.stats.duplicates += 1
                return
            self._claimed.add(rec.submission_id)
            inserted = await retry_async(lambda: self.db.insert(rec), attempts=self.retry_attempts)
            if inserted:
                self.stats.loaded += 1
            else:  # 先前的執行已寫入同一筆
                self.stats.duplicates += 1

    async def run(self, paths) -> IngestStats:
        raws = await load_all(paths)
        self.stats.read = len(raws)
        await asyncio.gather(*(self._handle(r) for r in raws))
        log.info("ingest finished: %s", self.stats)
        return self.stats


def run_ingest(paths, db_path, concurrency: int = 8) -> dict:
    """同步介面：匯入檔案並回傳統計 dict。"""
    db = Database(db_path)
    try:
        stats = asyncio.run(Pipeline(db, concurrency=concurrency).run(paths))
        return stats.as_dict()
    finally:
        db.close()
