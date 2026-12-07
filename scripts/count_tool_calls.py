#!/usr/bin/env python3
"""從一次執行留下的 Hermes 紀錄估算回合數、工具呼叫、錯誤與重試。

用法：python3 scripts/count_tool_calls.py <run_dir>/session.jsonl（或 profile_changes/ 目錄）→ 輸出 JSON
Hermes 各版本的 session 格式不同，這裡用通用規則走訪所有 .json／.jsonl 與 SQLite（.db）：
- 訊息：含 "role" 的物件。assistant 訊息數＝回合數。
- 工具呼叫：OpenAI 格式 message.tool_calls[*]，或 Anthropic 格式 content[*].type == "tool_use"。
- 工具錯誤：role == "tool"（或 tool_result）且 is_error 為真、或內容以 Error／Traceback 開頭、或含 "success": false／非 0 exit code。
- 重試：同一工具以完全相同的參數在最近 3 次呼叫內再次出現。
- 等待時間：訊息帶時間戳時，取每個 assistant 訊息與前一則訊息的時間差平均；沒有時間戳則留空，由 run_task.sh 以 wall-clock／回合數估算。
- tokens：加總所有 "usage" 物件（prompt/input、completion/output、cached/cache_read）。
同一則訊息出現在多個檔案時只算一次。結果是估計值，報告中請以相同方法比較各模型。
"""
import hashlib
import json
import re
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ERR_RE = re.compile(r'^\s*(error|traceback|exception)|"success"\s*:\s*false|exit[_ ]code["\']?\s*[:=]\s*[1-9]', re.I)


def iter_docs(root: Path):
    for p in ([root] if root.is_file() else sorted(root.rglob("*"))):
        if not p.is_file():
            continue
        suf = p.suffix.lower()
        try:
            if suf == ".json":
                yield json.loads(p.read_text(encoding="utf-8", errors="replace"))
            elif suf == ".jsonl":
                for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
                    line = line.strip()
                    if line:
                        try:
                            yield json.loads(line)
                        except json.JSONDecodeError:
                            pass
            elif suf in (".db", ".sqlite", ".sqlite3"):
                yield from iter_sqlite(p)
        except (json.JSONDecodeError, OSError, sqlite3.Error):
            continue


def iter_sqlite(p: Path):
    con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        for (t,) in con.execute("select name from sqlite_master where type='table'"):
            cols = [r[1] for r in con.execute(f'pragma table_info("{t}")')]
            if "role" not in cols and "tool_calls" not in cols:
                continue
            for row in con.execute(f'select * from "{t}"'):
                d = dict(row)
                for k, v in list(d.items()):
                    if isinstance(v, str) and v[:1] in "[{":
                        try:
                            d[k] = json.loads(v)
                        except json.JSONDecodeError:
                            pass
                yield d
    finally:
        con.close()


def walk(obj, msgs, usages):
    if isinstance(obj, dict):
        if "role" in obj and isinstance(obj.get("role"), str):
            msgs.append(obj)
        u = obj.get("usage")
        if isinstance(u, dict):
            usages.append(u)
        for k, v in obj.items():
            if k != "usage":
                walk(v, msgs, usages)
    elif isinstance(obj, list):
        for v in obj:
            walk(v, msgs, usages)


def ts_of(m):
    for k in ("timestamp", "created_at", "time", "ts"):
        v = m.get(k)
        if isinstance(v, (int, float)):
            return float(v) / (1000 if v > 1e12 else 1)
        if isinstance(v, str):
            try:
                return datetime.fromisoformat(v.replace("Z", "+00:00")).timestamp()
            except ValueError:
                pass
    return None


def text_of(c):
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return " ".join(text_of(x.get("text") or x.get("content") or "") if isinstance(x, dict) else str(x) for x in c)
    if isinstance(c, dict):
        return json.dumps(c, ensure_ascii=False)
    return ""


def main():
    root = Path(sys.argv[1])
    msgs, usages = [], []
    if root.exists():
        for doc in iter_docs(root):
            walk(doc, msgs, usages)
    seen, uniq = set(), []
    for m in msgs:
        h = hashlib.sha1(json.dumps(m, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()
        if h not in seen:
            seen.add(h)
            uniq.append(m)

    turns = tool_calls = tool_errors = retries = 0
    recent, waits, prev_ts = [], [], None
    for m in uniq:
        role = m.get("role")
        ts = ts_of(m)
        calls = []
        if role == "assistant":
            turns += 1
            if ts is not None and prev_ts is not None and ts >= prev_ts:
                waits.append(ts - prev_ts)
            tc = m.get("tool_calls")
            if isinstance(tc, list):
                for c in tc:
                    f = c.get("function", c) if isinstance(c, dict) else {}
                    calls.append((f.get("name"), json.dumps(f.get("arguments"), sort_keys=True, default=str)))
            if isinstance(m.get("content"), list):
                for b in m["content"]:
                    if isinstance(b, dict) and b.get("type") == "tool_use":
                        calls.append((b.get("name"), json.dumps(b.get("input"), sort_keys=True, default=str)))
        if role in ("tool", "tool_result"):
            results = [m]
        elif isinstance(m.get("content"), list):
            results = [b for b in m["content"] if isinstance(b, dict) and b.get("type") == "tool_result"]
        else:
            results = []
        for b in results:
            if b.get("is_error") or ERR_RE.search(text_of(b.get("content"))[:400]):
                tool_errors += 1
        for sig in calls:
            tool_calls += 1
            if sig in recent[-3:]:
                retries += 1
            recent.append(sig)
        if ts is not None:
            prev_ts = ts

    def usum(*keys):
        tot, found = 0, False
        for u in usages:
            for k in keys:
                v = u.get(k)
                if isinstance(v, (int, float)):
                    tot += v
                    found = True
                    break
        return int(tot) if found else None

    cached = usum("cache_read_input_tokens", "cached_tokens", "cache_read_tokens")
    if cached is None:
        cached = sum(int((u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0) for u in usages) or None
    print(json.dumps({
        "source": str(root), "messages": len(uniq), "turns": turns, "tool_calls": tool_calls,
        "tool_errors": tool_errors, "retries": retries,
        "avg_turn_wait_s": round(sum(waits) / len(waits), 2) if waits else None,
        "input_tokens": usum("input_tokens", "prompt_tokens"),
        "output_tokens": usum("output_tokens", "completion_tokens"),
        "cache_read_tokens": cached,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
