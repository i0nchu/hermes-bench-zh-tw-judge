import asyncio
import logging
import sqlite3

from .errors import TransientError

log = logging.getLogger(__name__)

DEFAULT_ATTEMPTS = 3
TRANSIENT_ERRORS = (TransientError, sqlite3.OperationalError, TimeoutError)


async def retry_async(fn, *, attempts=DEFAULT_ATTEMPTS, base_delay=0.0, retry_on=TRANSIENT_ERRORS):
    """執行 `await fn()`，遇到暫時性錯誤時重試。

    attempts:   最多嘗試次數（含第一次），必須 >= 1。
    base_delay: 第 n 次失敗後等待 base_delay * n 秒再重試。
    retry_on:   只有這些例外會重試；其他例外（例如 ValidationError）立即往外拋。
    最後一次仍失敗時，原例外會被重新拋出，不會回傳 None。
    """
    if attempts is None or attempts < 1:
        raise ValueError("attempts must be a positive integer")
    for n in range(1, attempts + 1):
        try:
            return await fn()
        except retry_on as exc:
            if n == attempts:
                raise
            log.warning("attempt %d/%d failed, retrying: %r", n, attempts, exc)
            if base_delay:
                await asyncio.sleep(base_delay * n)
    raise AssertionError("unreachable")
