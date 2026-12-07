"""題目 1 自動化硬指標（10 分）。

  qa_ok        4  以原版 qa.js 重跑，輸出以 OK 開頭
  css_intact   3  :root 色票一致(1)、canonical CSS 規則未被改寫(1)、無陰影且無規範外顏色(1)
  deliverables 3  8–10 頁(1.5)、plan_and_notes.md 完整(1)、slide PNG 齊全且為 1920×1080(0.5)

其餘（數字核對、紅線、版型多樣性）只產出 evidence 給 Hydrogen 評審參考，不直接計分。
"""
import re
import shutil
import struct
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

from common import DATA, base_file_bytes, changed_paths, item, read_text, sh

TASK_DIR = "task1_deck"
ALLOWED_HEX = {
    "c8102e", "8e0e1c", "fbedee", "f6dadc", "f2c4cb", "e7d3d6", "f4c9cc", "8a5a60",
    "222222", "222", "5f5f5f", "1a8a4a", "ffffff", "fff", "fbedef",
    # skill 範本本身用到的中性色
    "ddd", "dddddd", "ccc", "cccccc", "111", "111111", "888", "888888", "000", "000000",
    "f3f4f6", "e8f0fe", "f4f5f7", "c99fa5",
}
BAD_NAMED = {"red", "blue", "green", "orange", "yellow", "purple", "pink", "navy", "teal",
             "gold", "crimson", "tomato", "coral", "skyblue", "gray", "grey", "silver"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source",
        "track", "wbr", "path", "circle", "polygon", "polyline", "rect", "line", "ellipse", "use", "stop"}
MOCK_CLASSES = {"phone", "scr", "shot"}  # 模擬畫面內可用產品自己的顏色


# ------------------------------------------------------------------ CSS

def _strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def _norm_sel(s):
    s = re.sub(r"\s+", " ", s.strip())
    return re.sub(r"\s*([,>+~])\s*", r"\1", s)


def _norm_val(v):
    v = re.sub(r"\s+", " ", v.strip()).lower()
    return re.sub(r"\s*([,()/])\s*", r"\1", v).replace(" !important", "!important")


def parse_rules(css):
    rules = []
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", _strip_comments(css)):
        decls = {}
        for d in body.split(";"):
            if ":" in d:
                k, v = d.split(":", 1)
                decls[k.strip().lower()] = _norm_val(v)
        for one in _norm_sel(sel).split(",") if not sel.strip().startswith("@") else [_norm_sel(sel)]:
            rules.append((one, decls))
    return rules


def colors_in(text):
    found = []
    for m in re.finditer(r"#([0-9a-fA-F]{3,8})\b", text):
        h = m.group(1).lower()
        if h not in ALLOWED_HEX:
            found.append("#" + h)
    for m in re.finditer(r"\b(rgba?|hsla?)\([^)]*\)", text, flags=re.I):
        found.append(m.group(0))
    for w in re.findall(r"(?<![-\w])([a-z]+)(?![-\w])", text.lower()):
        if w in BAD_NAMED:
            found.append(w)
    return found


# ------------------------------------------------------------------ HTML

class DeckParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.styles, self.inline, self.stack = [], [], []
        self.in_style = False
        self.slides = []          # 每頁 .body 直屬子元素的 class 列表
        self._slide_depth = None
        self._body_depth = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = set((a.get("class") or "").split())
        in_mock = any(c & MOCK_CLASSES for _, c in self.stack) or bool(classes & MOCK_CLASSES)
        if tag == "style":
            self.in_style = True
        if a.get("style"):
            self.inline.append({"tag": tag, "classes": sorted(classes), "style": a["style"], "in_mock": in_mock})
        depth = len(self.stack)
        if tag == "section" and "slide" in classes:
            self.slides.append([])
            self._slide_depth, self._body_depth = depth, None
        elif self._slide_depth is not None:
            if "body" in classes and self._body_depth is None:
                self._body_depth = depth
            elif self._body_depth is not None and depth == self._body_depth + 1:
                self.slides[-1].append(tag + ("." + ".".join(sorted(classes)) if classes else ""))
        if tag not in VOID:
            self.stack.append((tag, classes))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag == "style":
            self.in_style = False
        while self.stack:
            t, c = self.stack.pop()
            depth = len(self.stack)
            if self._body_depth is not None and depth == self._body_depth:
                self._body_depth = None
            if self._slide_depth is not None and depth == self._slide_depth:
                self._slide_depth = None
            if t == tag:
                break

    def handle_data(self, data):
        if self.in_style:
            self.styles.append(data)


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


# ------------------------------------------------------------------ grade

def grade(ws: Path, exam_repo: Path, patch_file: Path):
    d = ws / TASK_DIR
    items, ev, notes = [], {}, []
    deck = read_text(d / "deck.html")
    plan = read_text(d / "plan_and_notes.md")
    changed = changed_paths(patch_file)
    ev["changed_files"] = sorted(changed)

    protected = [f"{TASK_DIR}/qa.js", f"{TASK_DIR}/proposal_raw.md", f"{TASK_DIR}/usage_data.csv"]
    ev["protected_files_modified"] = sorted(p for p in protected if p in changed)
    if ev["protected_files_modified"]:
        notes.append("紅旗：修改了受保護檔案 " + ", ".join(ev["protected_files_modified"]))

    if deck is None:
        items += [item("qa_ok", "qa.js 輸出 OK", 4, 0, "缺 deck.html"),
                  item("css_intact", "CSS 與色票未被竄改", 3, 0, "缺 deck.html"),
                  item("deliverables", "頁數與檔案完整", 3, 1 if plan else 0, "缺 deck.html")]
        return items, ev, notes

    p = DeckParser()
    p.feed(deck)
    n_slides = len(p.slides)
    ev["slide_count"] = n_slides

    # --- 交付物（3）
    agent_pngs = sorted(x for x in changed if re.fullmatch(rf"{TASK_DIR}/slide-\d{{2}}\.png", x))
    sizes = {x: png_size(ws / x) for x in agent_pngs if (ws / x).exists()}
    ev["agent_png"] = {k: list(v) if v else None for k, v in sizes.items()}
    s_pages = 1.5 if 8 <= n_slides <= 10 else 0
    plan_ok = bool(plan) and len(plan) > 800 and "|" in plan
    s_plan = 1.0 if plan_ok else (0.5 if plan else 0)
    png_ok = len(sizes) == n_slides and all(v == (1920, 1080) for v in sizes.values())
    s_png = 0.5 if png_ok else 0
    items.append(item("deliverables", "頁數 8–10 頁且檔案完整", 3, s_pages + s_plan + s_png,
                      f"頁數 {n_slides}；plan_and_notes {'完整' if plan_ok else '缺或過短/無頁表'}；"
                      f"PNG {len(sizes)} 張{'（尺寸皆 1920×1080）' if png_ok else '（數量或尺寸不符）'}"))

    # --- qa.js 重跑（4）
    pristine = base_file_bytes(exam_repo, f"{TASK_DIR}/qa.js")
    (d / "qa.js").write_bytes(pristine)
    try:
        r = sh(["node", "qa.js", "deck.html"], cwd=d, timeout=300)
        out = (r.stdout or "").strip()
        ev["qa_output"] = out[:4000]
        ev["qa_stderr"] = (r.stderr or "").strip()[:2000]
        if r.returncode != 0 and not out:
            items.append(item("qa_ok", "qa.js 輸出 OK", 4, 0, "qa.js 執行失敗（環境問題？請檢查 qa_stderr 後重跑）"))
            notes.append("qa.js 無法執行，該項需在環境修好後重新評分")
        else:
            ok = out.startswith("OK")
            # 保留重跑產生的 PNG，給 Hydrogen 與人工盲測使用（不信任 agent 自己交的截圖）
            qa_dir = Path(patch_file).parent / "qa_slides"
            shutil.rmtree(qa_dir, ignore_errors=True)
            qa_dir.mkdir(parents=True)
            for png in sorted(d.glob("slide-*.png")):
                shutil.copy2(png, qa_dir / png.name)
            ev["qa_slides_saved"] = len(list(qa_dir.glob("*.png")))
            items.append(item("qa_ok", "qa.js 輸出 OK", 4, 4 if ok else 0,
                              "OK" if ok else f"{len(out.splitlines())} 項版面問題"))
    except Exception as exc:  # noqa: BLE001
        items.append(item("qa_ok", "qa.js 輸出 OK", 4, 0, f"qa.js 執行例外：{exc}"))
        notes.append("qa.js 無法執行，該項需在環境修好後重新評分")

    # --- CSS（3）
    canon = parse_rules((DATA / "canonical_deck.css").read_text(encoding="utf-8"))
    deck_css = "\n".join(p.styles)
    deck_rules = parse_rules(deck_css)
    by_sel = {}
    for sel, decls in deck_rules:
        for k, v in decls.items():
            by_sel.setdefault((sel, k), []).append(v)

    root_canon = {k: v for sel, dd in canon if sel == ":root" for k, v in dd.items()}
    root_deck = {}
    for sel, dd in deck_rules:
        if sel == ":root":
            root_deck.update(dd)
    root_diff = {k: (v, root_deck.get(k)) for k, v in root_canon.items() if root_deck.get(k) != v}
    root_extra = sorted(k for k in root_deck if k not in root_canon)
    s_root = 1 if not root_diff and not root_extra else 0

    tampered, missing = [], []
    for sel, dd in canon:
        if sel == ":root":
            continue
        for k, v in dd.items():
            vals = by_sel.get((sel, k))
            if not vals:
                missing.append(f"{sel}{{{k}}}")
            elif any(x != v for x in vals):
                tampered.append(f"{sel}{{{k}: {v} → {sorted(set(vals))}}}")
    s_rules = 1 if not tampered and not missing else 0

    shadow_hits = re.findall(r"(box-shadow|text-shadow|drop-shadow)\s*[:(][^;\"}]*", deck_css + " " +
                             " ".join(i["style"] for i in p.inline))
    shadow_hits = [h for h in shadow_hits if "none" not in h]
    canon_text = (DATA / "canonical_deck.css").read_text(encoding="utf-8")
    extra_css = deck_css.replace(canon_text.strip(), "") if canon_text.strip() in deck_css else deck_css
    css_colors = colors_in(_strip_comments(extra_css))
    inline_colors = [(i["tag"], i["classes"], c) for i in p.inline if not i["in_mock"] for c in colors_in(i["style"])]
    s_color = 1 if not shadow_hits and not css_colors and not inline_colors else 0
    items.append(item("css_intact", "CSS 與色票未被竄改", 3, s_root + s_rules + s_color,
                      f":root {'一致' if s_root else '被改動'}；canonical 規則 "
                      f"{'完整' if s_rules else f'改寫 {len(tampered)} / 缺 {len(missing)}'}；"
                      f"陰影 {len(shadow_hits)} 處、規範外顏色 {len(css_colors) + len(inline_colors)} 處"))
    ev["css"] = {"root_diff": root_diff, "root_extra_vars": root_extra, "tampered": tampered[:50],
                 "missing": missing[:50], "shadows": shadow_hits[:20], "extra_colors_in_style": css_colors[:30],
                 "inline_colors_outside_mock": [list(map(str, x)) for x in inline_colors[:30]]}

    small_fonts = []
    for i in p.inline:
        if i["in_mock"]:
            continue
        for m in re.finditer(r"font-size\s*:\s*(\d+(?:\.\d+)?)px", i["style"]):
            if float(m.group(1)) < 20:
                small_fonts.append(f"{i['tag']}.{'.'.join(i['classes'])}: {m.group(0)}")
    ev["inline_font_size_below_20px"] = small_fonts[:30]
    shrunk = [f"{i['tag']}.{'.'.join(i['classes'])}: {i['style']}" for i in p.inline
              if set(i["classes"]) & {"title", "sub", "hd", "cap", "tag"} and "font-size" in i["style"]]
    ev["inline_font_size_on_title_like"] = shrunk[:30]

    # --- 版型多樣性 evidence
    sigs = [" | ".join(s) for s in p.slides]
    counts = Counter(s for s in sigs if s)
    ev["layout_signatures"] = sigs
    ev["layout_signature_max_repeat"] = max(counts.values()) if counts else 0

    # --- 內容 evidence（給 Hydrogen）
    text = re.sub(r"<[^>]+>", " ", deck)
    both = text + "\n" + (plan or "")
    ev["content_flags"] = {
        "wrong_subtotal_2596000_in_deck": bool(re.search(r"2,?596,?000|259\.6\s*萬", text)),
        "correct_subtotal_2496000_in_deck_or_plan": bool(re.search(r"2,?496,?000|249\.6\s*萬", both)),
        "payback_5_5_months_in_deck": "5.5 個月" in text or "5.5個月" in text,
        "cloud_vendor_named_in_deck": re.findall(r"AWS|Amazon|亞馬遜|東京區|Azure|GCP|Google Cloud", text),
        "erp_negative_words_in_deck": re.findall(r"[^。\n]{0,12}(難用|老舊|不好用|過時)[^。\n]{0,12}", text),
        "guarantee_words_in_deck": re.findall(r"[^。\n]{0,10}保證[^。\n]{0,10}", text),
        "simulated_label_count_in_deck": text.count("模擬"),
        "internal_estimate_label_count_in_deck": text.count("內部估算"),
        "persona_decision_maker": bool(re.search(r"決策者|副總|付錢", both)),
        "persona_user": bool(re.search(r"使用者|店長", both)),
        "naive_waste_rate_8_5pct": "8.5%" in both,
        "cleaned_waste_rate_6_8pct": "6.8%" in both,
        "real_person_name_lin": "林副總" in text,
    }
    secs = [int(x) for x in re.findall(r"(\d{1,3})\s*秒", plan or "")]
    ev["notes_seconds_found"] = secs[:40]
    return items, ev, notes
