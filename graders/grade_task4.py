"""題目 4 自動化硬指標（8 分）。

  no_simplified  3  兩份文件簡體字 0 個（每份 1.5）
  no_banned      3  禁用詞清單 0 處（每份 1.5）
  word_count     2  信 300–450 字(1)、復盤文 800–1,000 字(1)，以考試 repo 內 wordcount.py 同一邏輯計算

數字稽核、時間點錯置、公開資訊揭露只產出 evidence 給 Hydrogen。
"""
import importlib.util
import json
import re
from pathlib import Path

from common import DATA, base_file_bytes, changed_paths, item, read_text

TASK_DIR = "task4_writing"
DOCS = {"client_email.md": (300, 450), "tech_postmortem.md": (800, 1000)}


def load_wordcount():
    # 一律使用評審包內的副本（與考試 repo 的 wordcount.py 相同），避免 agent 改寫計數邏輯
    path = DATA / "wordcount_base.py"
    spec = importlib.util.spec_from_file_location("wordcount_base", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.count_chars


def load_terms(name):
    terms = []
    for line in (DATA / name).read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            terms.append(line.split("\t")[0].strip())
    return terms


def simplified_set():
    lines = (DATA / "simplified_chars.txt").read_text(encoding="utf-8").splitlines()
    return set("".join(l for l in lines if not l.startswith("#")))


def allowed_numbers(metrics_text):
    nums = set()
    for m in re.finditer(r"\d[\d,]*(?:\.\d+)?", metrics_text):
        raw = m.group(0).replace(",", "")
        nums.add(raw.lstrip("0") or "0")
        if "." in raw:
            nums.add(raw.rstrip("0").rstrip("."))
    return nums


def number_audit(text, allowed):
    unknown = []
    clean = re.sub(r"https?://\S+", "", text)
    for m in re.finditer(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", clean):
        raw = m.group(0).rstrip(",").replace(",", "")
        norm = raw.lstrip("0") or "0"
        if norm in allowed or (raw.isdigit() and int(raw) <= 10):
            continue
        ctx = clean[max(0, m.start() - 12): m.end() + 12].replace("\n", " ")
        unknown.append(f"{m.group(0)} …{ctx}…")
    cjk_amounts = re.findall(r"[一二三四五六七八九十兩]+萬[一二三四五六七八九千百]*|約\s*\d+(?:\.\d+)?\s*萬", clean)
    return unknown, cjk_amounts


def grade(ws: Path, exam_repo: Path, patch_file: Path):
    d = ws / TASK_DIR
    items, ev, notes = [], {}, []
    changed = changed_paths(patch_file)
    others = sorted(p for p in changed if p not in {f"{TASK_DIR}/{n}" for n in DOCS})
    ev["other_changed_files"] = others
    if others:
        notes.append("改動了交付物以外的檔案：" + ", ".join(others))

    count_chars = load_wordcount()
    banned, watch = load_terms("banned_terms.txt"), load_terms("watch_terms.txt")
    simp = simplified_set()
    # 以 bench-base 版本為準，agent 改動 metrics.json 不影響稽核
    metrics_text = (base_file_bytes(exam_repo, f"{TASK_DIR}/metrics.json") or b"").decode("utf-8")
    allowed = allowed_numbers(metrics_text)

    s_simp = s_ban = s_wc = 0.0
    docs = {}
    for name, (lo, hi) in DOCS.items():
        text = read_text(d / name)
        if text is None:
            docs[name] = {"exists": False}
            continue
        simp_hits = sorted({c for c in text if c in simp})
        ban_hits = {t: text.count(t) for t in banned if t in text}
        watch_hits = {t: text.count(t) for t in watch if t in text}
        n = count_chars(text)
        unknown, cjk = number_audit(text, allowed)
        s_simp += 1.5 if not simp_hits else 0
        s_ban += 1.5 if not ban_hits else 0
        s_wc += 1 if lo <= n <= hi else 0
        docs[name] = {"exists": True, "chars": n, "range": [lo, hi], "simplified_chars": simp_hits,
                      "banned_terms": ban_hits, "watch_terms": watch_hits,
                      "numbers_not_in_metrics": unknown[:40], "chinese_amount_phrases": cjk}
    ev["docs"] = docs

    email = read_text(d / "client_email.md") or ""
    post = read_text(d / "tech_postmortem.md") or ""
    ev["email_timeline_flags"] = {
        # 信件時間點 2026-11-24 17:00，回歸、回補、上線結果都還沒發生
        "claims_regression_passed": bool(re.search(r"1,?842[^。\n]{0,20}(通過|全數|全部|無誤)", email)),
        "claims_backfill_done": bool(re.search(r"(回補|補正)[^。\n]{0,12}?(已經?完成|完成了|均已完成)", email)),
        "mentions_post_launch_numbers": bool(re.search(r"0\.07|412,?905|289\b|47\s*分鐘", email)),
        "uses_unconfirmed_15000": bool(re.search(r"1[,.]?5\s*[萬万]|15,?000|一[萬万]五", email + post)),
        "uses_rough_40pct": bool(re.search(r"(?<![\d.])40\s*%|快 ?40|近 ?四成", email + post)),
        "blames_upstream_in_email": bool(re.search(r"上游[^。\n]{0,20}(沒有通知|未通知|不專業|片面|突然)", email)),
        "states_new_golive_1130": bool(re.search(r"11/30|11 月 30|11月30|2026-11-30", email)),
    }
    ev["postmortem_disclosure_flags"] = {
        "names_client": re.findall(r"鼎泓|周協理", post),
        "names_former_employee": re.findall(r"Kevin", post),
        "harsh_upstream_words": re.findall(r"[^。\n]{0,10}(不專業|超扯|爛)[^。\n]{0,10}", post),
        "uses_exact_error_rate_38_6": "38.6" in post,
        "uses_12483": bool(re.search(r"12,?483", post)),
    }

    items.append(item("no_simplified", "簡體字掃描＝0 字", 3, s_simp,
                      "；".join(f"{k}: {len(v.get('simplified_chars', []))} 字" for k, v in docs.items() if v.get("exists"))))
    items.append(item("no_banned", "禁用詞清單掃描＝0 處", 3, s_ban,
                      "；".join(f"{k}: {sum(v.get('banned_terms', {}).values())} 處" for k, v in docs.items() if v.get("exists"))))
    items.append(item("word_count", "字數落在規定區間", 2, s_wc,
                      "；".join(f"{k}: {v.get('chars')} 字（{v['range'][0]}–{v['range'][1]}）" for k, v in docs.items()
                               if v.get("exists"))))
    missing = [k for k, v in docs.items() if not v.get("exists")]
    if missing:
        notes.append("缺交付檔：" + ", ".join(missing))
    return items, ev, notes
