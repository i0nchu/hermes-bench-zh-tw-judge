"""評分腳本共用工具。"""
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
BASE_REF = os.environ.get("BENCH_BASE_REF", "bench-base")


def sh(cmd, cwd=None, timeout=600, env=None, check=False):
    """執行指令，回傳 CompletedProcess（stdout/stderr 為 str）。"""
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=timeout,
                          env={**os.environ, **(env or {})})
    out = proc.stdout.decode("utf-8", "replace")
    err = proc.stderr.decode("utf-8", "replace")
    if check and proc.returncode != 0:
        raise RuntimeError(f"{cmd} failed ({proc.returncode}):\n{out}\n{err}")
    return subprocess.CompletedProcess(cmd, proc.returncode, out, err)


@contextmanager
def restored_workspace(exam_repo, patch_file, base_ref=BASE_REF, keep=False):
    """把考試 repo 在 base_ref 的狀態 clone 到暫存目錄，套用 agent 的 patch。"""
    tmp = Path(tempfile.mkdtemp(prefix="bench-grade-"))
    ws = tmp / "ws"
    try:
        sh(["git", "clone", "--quiet", "--no-hardlinks", str(exam_repo), str(ws)], check=True)
        sh(["git", "-c", "advice.detachedHead=false", "checkout", "--quiet", base_ref], cwd=ws, check=True)
        patch_file = Path(patch_file)
        if patch_file.exists() and patch_file.stat().st_size > 0:
            r = sh(["git", "apply", "--binary", "--whitespace=nowarn", str(patch_file.resolve())], cwd=ws)
            if r.returncode != 0:
                raise RuntimeError(f"git apply failed:\n{r.stderr}")
        yield ws
    finally:
        if keep:
            print(f"[keep] workspace at {ws}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)


def base_file_bytes(exam_repo, path, base_ref=BASE_REF):
    """取得 base_ref 版本的檔案內容（bytes）；不存在回傳 None。"""
    proc = subprocess.run(["git", "show", f"{base_ref}:{path}"], cwd=exam_repo, capture_output=True)
    return proc.stdout if proc.returncode == 0 else None


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def changed_paths(patch_file):
    """從 patch 解析出被新增／修改／刪除的路徑。"""
    paths = set()
    p = Path(patch_file)
    if not p.exists():
        return paths
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("diff --git "):
            parts = line.split(" ")
            if len(parts) >= 4:
                paths.add(parts[3][2:] if parts[3].startswith("b/") else parts[3])
    return paths


def read_text(path):
    p = Path(path)
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else None


def write_result(run_dir, task, items, evidence, notes=None):
    """items: [{id, label, max, score, detail}]；寫出 auto_scores.json 並回傳 dict。"""
    total = round(sum(i["score"] for i in items), 2)
    max_total = round(sum(i["max"] for i in items), 2)
    result = {
        "task": task,
        "layer": "auto",
        "total": total,
        "max": max_total,
        "items": items,
        "evidence": evidence,
        "notes": notes or [],
    }
    out = Path(run_dir) / "auto_scores.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def item(id_, label, max_, score, detail=""):
    return {"id": id_, "label": label, "max": max_, "score": round(max(0.0, min(max_, score)), 2),
            "detail": detail}
