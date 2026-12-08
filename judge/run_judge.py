#!/usr/bin/env python3
"""LLM 評審執行器：把評審包交給任何「非互動、能讀檔」的評審指令，收回分數並驗證。

評審是誰由你決定（任何 LLM agent 的 CLI、API 包裝腳本，或人工），本腳本只規定介面：

  每次呼叫在「評審包目錄」裡執行 bash -c "$JUDGE_CMD"，並提供這些環境變數：
    JUDGE_INSTRUCTION_FILE  本次的評審指示（Markdown），評審要先讀它
    JUDGE_OUTPUT_FILE       評審可以把 JSON 寫到這裡；沒寫的話改從 stdout 擷取
    JUDGE_TASK              taskN
    JUDGE_CANDIDATES        本次要評的作答代號（空白分隔）
    JUDGE_MODE              packet（一次一份）或 task（一次評完同一題的全部作答）
  每次呼叫都應該是全新的評審 session，不帶前一次的記憶。

用法：
  # 看還有哪些評審包沒評（不需要評審指令；人工評審照清單一份份評）
  python3 judge/run_judge.py --packets ~/bench-runs/packets --anon-root ~/bench-runs/anon --list

  # 交給評審指令自動評
  python3 judge/run_judge.py --packets ~/bench-runs/packets --anon-root ~/bench-runs/anon \
      --cmd 'my-agent --print "$(cat "$JUDGE_INSTRUCTION_FILE")"' [--mode packet|task] [--task task2]

輸出：anon/<代號>/<taskN>/judge_scores.json（通過驗證才算完成），原始回覆存在同目錄的 judge_raw/。
驗證不過會把錯誤附在指示後面重評，最多 --retries 次；仍不過就留下 judge_scores.rejected.json 等人處理。
回傳碼：0＝全部完成；3＝還有待評或被退回的評審包。
"""
import argparse
import json
import os
import random
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

JUDGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(JUDGE / "report"))
from validate_scores import ITEMS, check  # noqa: E402

TASKS = ["task1", "task2", "task3", "task4"]
INSTRUCTION_NAME = "_JUDGE_INSTRUCTION.md"
OUTPUT_NAME = "_judge_output.json"

PACKET_INSTRUCTION = """\
# 評審指示

你是一份匿名作答的評審。目前的工作目錄就是這份作答的評審包（作答者代號 `{code}`，題目 `{task}`）。

1. 完整閱讀 `PROMPT.md`：它包含評審指引、本題 rubric、答案要點與本包的檔案清單。
2. 依清單閱讀其他檔案（`deliverables/`、`patch.diff`、`auto_scores.json`{extra}）。
3. 只讀這個目錄裡的檔案。不要開啟目錄外的檔案、不要上網查資料、不要修改任何檔案。
4. 依 PROMPT.md「輸出格式」產出**一個** JSON 物件。
   能寫檔的話寫到 `{out}`；不能寫檔就把這個 JSON 當成你的最後回覆，前後不要有其他文字。
"""

TASK_INSTRUCTION = """\
# 評審指示（整題批次）

你是 `{task}` 的評審。目前的工作目錄底下有 {n} 個子目錄，每個子目錄是一份匿名作答的評審包，目錄名稱就是作答者代號：
{codes}

1. 先讀其中任一份的 `PROMPT.md`（評審指引、rubric、答案要點；各份的指引相同，只有檔案清單不同）。
2. 逐份閱讀每個子目錄的檔案（`deliverables/`、`patch.diff`、`auto_scores.json`{extra}），全部讀完再給分，
   並依評審指引「一致性」一節回頭檢查：同樣的錯誤扣同樣的分。
3. 只讀這個目錄裡的檔案。不要開啟目錄外的檔案、不要上網查資料、不要修改任何檔案。
4. 輸出一個 JSON **陣列**，每份作答一個物件（格式同 PROMPT.md「輸出格式」），共 {n} 個。
   能寫檔的話寫到 `{out}`；不能寫檔就把這個陣列當成你的最後回覆，前後不要有其他文字。
"""

RETRY_NOTE = """
---
# 上一次的輸出沒有通過格式檢查

{errors}

請重新評審並輸出完整、修正後的 JSON。
"""


def extract_objects(text: str):
    """從任意文字中抽出所有 JSON 物件（含陣列裡的物件），容忍 ```json 區塊與前後文字。"""
    dec = json.JSONDecoder()
    out, i = [], 0
    while i < len(text):
        ch = text[i]
        if ch in "{[":
            try:
                val, end = dec.raw_decode(text, i)
            except json.JSONDecodeError:
                i += 1
                continue
            vals = val if isinstance(val, list) else [val]
            out += [v for v in vals if isinstance(v, dict) and "candidate" in v]
            i = end
        else:
            i += 1
    return out


def score_path(anon_root: Path, code: str, task: str) -> Path:
    return anon_root / code / task / "judge_scores.json"


def is_done(anon_root: Path, code: str, task: str) -> bool:
    p = score_path(anon_root, code, task)
    return p.exists() and not check(p, "judge", code, task, repair=False)


def pending(packets: Path, anon_root: Path, task_filter, force=False):
    todo = {}
    for task in TASKS:
        if task_filter and task != task_filter or not ITEMS["judge"][task]:
            continue
        tdir = packets / task
        codes = sorted(p.name for p in tdir.iterdir() if p.is_dir()) if tdir.is_dir() else []
        codes = [c for c in codes if force or not is_done(anon_root, c, task)]
        if codes:
            todo[task] = codes
    return todo


def run_cmd(cmd: str, workdir: Path, env_extra: dict, timeout: int):
    bash = shutil.which("bash") or "/bin/bash"
    env = dict(os.environ, **env_extra)
    t0 = time.monotonic()
    try:
        proc = subprocess.run([bash, "-c", cmd], cwd=workdir, env=env, capture_output=True,
                              text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return proc.returncode, proc.stdout, proc.stderr, time.monotonic() - t0
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        return 124, out, f"timeout after {timeout}s", time.monotonic() - t0


def save_and_check(doc: dict, anon_root: Path, code: str, task: str, label: str):
    run_dir = anon_root / code / task
    if not run_dir.is_dir():
        return [f"anon 目錄不存在：{run_dir}"]
    if label and not doc.get("reviewer"):
        doc["reviewer"] = label
    p = score_path(anon_root, code, task)
    p.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    errs = check(p, "judge", code, task)
    if errs:
        p.replace(p.with_name("judge_scores.rejected.json"))
    else:
        rej = p.with_name("judge_scores.rejected.json")
        if rej.exists():
            rej.unlink()
    return errs


def judge_batch(args, task: str, codes: list, log):
    """評一批（packet 模式一份、task 模式整題），回傳仍未通過的代號。"""
    workdir = args.packets / task / codes[0] if args.mode == "packet" else args.packets / task
    extra = "；題 1 必須逐張看 `slides/` 的 PNG" if task == "task1" else ""
    if args.mode == "packet":
        base = PACKET_INSTRUCTION.format(code=codes[0], task=task, extra=extra, out=OUTPUT_NAME)
    else:
        base = TASK_INSTRUCTION.format(task=task, n=len(codes), codes="\n".join(f"- `{c}`" for c in codes),
                                       extra=extra, out=OUTPUT_NAME)
    remaining, errors_by_code = list(codes), {}
    for attempt in range(1, args.retries + 2):
        text = base
        if errors_by_code:
            text += RETRY_NOTE.format(errors="\n".join(
                f"- `{c}`：" + "；".join(e) for c, e in errors_by_code.items()))
        instr, outf = workdir / INSTRUCTION_NAME, workdir / OUTPUT_NAME
        instr.write_text(text, encoding="utf-8")
        if outf.exists():
            outf.unlink()
        env = {"JUDGE_INSTRUCTION_FILE": str(instr), "JUDGE_OUTPUT_FILE": str(outf), "JUDGE_TASK": task,
               "JUDGE_CANDIDATES": " ".join(remaining), "JUDGE_MODE": args.mode}
        rc, stdout, stderr, secs = run_cmd(args.cmd, workdir, env, args.timeout)
        raw = outf.read_text(encoding="utf-8", errors="replace") if outf.exists() else stdout
        for f in (instr, outf):
            if f.exists():
                f.unlink()
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        for c in remaining:
            rd = args.anon_root / c / task / "judge_raw"
            rd.mkdir(parents=True, exist_ok=True)
            (rd / f"{stamp}-attempt{attempt}.txt").write_text(
                f"# rc={rc} secs={secs:.0f} mode={args.mode}\n# stderr:\n{stderr[-2000:]}\n# output:\n{raw}",
                encoding="utf-8")
        docs = {d.get("candidate"): d for d in extract_objects(raw)}
        errors_by_code = {}
        for c in remaining:
            if c not in docs:
                errors_by_code[c] = [f"輸出中找不到 candidate={c} 的 JSON 物件（評審指令結束碼 {rc}）"]
                continue
            errs = save_and_check(docs[c], args.anon_root, c, task, args.label)
            if errs:
                errors_by_code[c] = errs
        log(f"{task} {' '.join(remaining)} 第 {attempt} 次：{len(remaining) - len(errors_by_code)} 通過、"
            f"{len(errors_by_code)} 未通過（{secs:.0f} 秒）")
        remaining = list(errors_by_code)
        if not remaining:
            break
    for c in remaining:
        log(f"  ✗ {c}/{task}：" + "；".join(errors_by_code[c]))
    return remaining


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--packets", required=True, type=Path)
    ap.add_argument("--anon-root", required=True, type=Path)
    ap.add_argument("--cmd", default="", help="評審指令（bash -c 執行）；留空等於 --list")
    ap.add_argument("--mode", choices=["packet", "task"], default="packet")
    ap.add_argument("--task", choices=TASKS)
    ap.add_argument("--timeout", type=int, default=1800, help="每次呼叫的上限秒數")
    ap.add_argument("--retries", type=int, default=1)
    ap.add_argument("--label", default="", help="寫進 reviewer 欄位的評審名稱")
    ap.add_argument("--seed", type=int, default=None, help="評審順序的亂數種子（預設隨機並記錄）")
    ap.add_argument("--force", action="store_true", help="已通過的也重評")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    def log(msg):
        print(f"[{datetime.now():%F %T}] {msg}", flush=True)

    todo = pending(args.packets, args.anon_root, args.task, args.force)
    if args.list or not args.cmd:
        if not todo:
            print("LLM 評審：全部完成")
            sys.exit(0)
        n = sum(len(v) for v in todo.values())
        print(f"LLM 評審：{n} 份待評")
        for task, codes in todo.items():
            for c in codes:
                rej = args.anon_root / c / task / "judge_scores.rejected.json"
                note = "（上次被退回，見 judge_scores.rejected.json）" if rej.exists() else ""
                print(f"  {args.packets / task / c}/PROMPT.md  ->  {score_path(args.anon_root, c, task)}{note}")
        if not args.cmd:
            print("\n沒有評審指令：請把每個 PROMPT.md 與同目錄檔案交給評審，回覆存到箭頭右邊的路徑，"
                  "再跑 report/validate_scores.py --layer judge。")
        sys.exit(3)

    seed = args.seed if args.seed is not None else random.SystemRandom().randrange(1 << 30)
    rng = random.Random(seed)
    log(f"評審順序種子 seed={seed}，模式 {args.mode}，評審 {args.label or '（未標示）'}")
    failed = []
    for task, codes in todo.items():
        rng.shuffle(codes)
        batches = [[c] for c in codes] if args.mode == "packet" else [codes]
        for batch in batches:
            failed += [(c, task) for c in judge_batch(args, task, batch, log)]
    if failed:
        log(f"{len(failed)} 份未通過，請查看各自的 judge_raw/ 與 judge_scores.rejected.json 後重跑")
        sys.exit(3)
    log("LLM 評審：全部完成")


if __name__ == "__main__":
    main()
