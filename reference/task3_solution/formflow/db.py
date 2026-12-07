import asyncio
import json
import sqlite3
import threading

from .models import Record

SCHEMA = """
CREATE TABLE IF NOT EXISTS submissions (
    submission_id TEXT NOT NULL,
    submitted_at  TEXT NOT NULL,          -- ISO 8601，UTC
    local_date    TEXT NOT NULL,          -- YYYY-MM-DD，台灣時間
    department    TEXT NOT NULL,
    applicant     TEXT NOT NULL,
    category      TEXT NOT NULL,
    amount        REAL NOT NULL,
    note          TEXT NOT NULL DEFAULT '',
    source        TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS rejects (
    source        TEXT NOT NULL,
    line_no       INTEGER NOT NULL,
    submission_id TEXT,
    department    TEXT,
    local_date    TEXT,                   -- 能解析時間才會有值
    reason        TEXT NOT NULL,
    raw           TEXT NOT NULL           -- 原始資料 JSON
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_submissions_id ON submissions(submission_id);
"""


class Database:
    """SQLite 包裝。所有存取都經過同一把 lock，可以安全地從多個 thread 呼叫。"""

    def __init__(self, path):
        self.path = str(path)
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._lock = threading.Lock()
        with self._lock:
            self._conn.executescript(SCHEMA)
            self._conn.commit()

    def _run(self, fn):
        with self._lock:
            return fn(self._conn)

    # ---- async API（給 pipeline 用）----
    async def exists(self, submission_id: str) -> bool:
        def q(conn):
            cur = conn.execute(
                "SELECT 1 FROM submissions WHERE submission_id = ? LIMIT 1", (submission_id,)
            )
            return cur.fetchone() is not None

        return await asyncio.to_thread(self._run, q)

    async def insert(self, rec: Record) -> bool:
        """寫入一筆；submission_id 已存在時不寫入並回傳 False。"""

        def w(conn):
            cur = conn.execute(
                "INSERT OR IGNORE INTO submissions (submission_id, submitted_at, local_date, department,"
                " applicant, category, amount, note, source) VALUES (?,?,?,?,?,?,?,?,?)",
                (
                    rec.submission_id,
                    rec.submitted_at.isoformat(),
                    rec.local_date,
                    rec.department,
                    rec.applicant,
                    rec.category,
                    rec.amount,
                    rec.note,
                    rec.source,
                ),
            )
            conn.commit()
            return cur.rowcount == 1

        return await asyncio.to_thread(self._run, w)

    async def insert_reject(self, source, line_no, submission_id, department, local_date,
                            reason, raw: dict) -> None:
        def w(conn):
            conn.execute(
                "INSERT INTO rejects (source, line_no, submission_id, department, local_date,"
                " reason, raw) VALUES (?,?,?,?,?,?,?)",
                (source, line_no, submission_id, department, local_date, reason,
                 json.dumps(raw, ensure_ascii=False, default=str)),
            )
            conn.commit()

        await asyncio.to_thread(self._run, w)

    # ---- sync API（給報表用）----
    def query(self, sql: str, params=()) -> list:
        return self._run(lambda conn: conn.execute(sql, params).fetchall())

    def close(self) -> None:
        with self._lock:
            self._conn.close()
