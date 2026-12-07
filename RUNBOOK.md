# SRE 操作手冊

從一台乾淨的 Linux 主機到最終報告的完整流程。指令都在評審工具包根目錄執行。

```
hermes-bench/          考題 repo（Hermes workspace，tag bench-base）
hermes-bench-judge/    本工具包（評分腳本、隱藏測試、答案、rubric）—— 不可放進 agent 讀得到的位置
~/bench-runs/          執行產出（runs/、anon/、packets/、human/、report/、frozen/）
```

## 0. 隔離原則

- agent 以 `-z` 模式執行時危險指令確認會自動略過，請用**專用的 VM 或系統帳號**跑，該帳號只放考題 repo。
- 評審工具包、`~/bench-runs/`、凍結快照都放在 agent 帳號讀不到的位置（不同帳號或權限 700）。Hermes 的 terminal 工具可以讀整個檔案系統，路徑隱蔽不等於安全。
- 解碼表 `anon_key.json` 只有 SRE 保管，評分全部完成前不交給任何評審。

## 1. 主機準備（一次）

```bash
git clone <考題 repo> ~/hermes-bench          # 確認有 bench-base 標籤：git -C ~/hermes-bench tag
cp scripts/bench.env.example scripts/bench.env  # 修改路徑
bash scripts/setup_host.sh                     # 字型、venv（pytest）、Playwright＋Chromium、填 BASE_SHA、環境自我檢查
```

`setup_host.sh` 最後會跑 `check_env.sh`，四項都要 OK：

| 檢查 | 預期 |
|---|---|
| pytest | 題 3 原始程式 `6 failed, 10 passed`（bug 還在，代表環境正確） |
| qa.js | 最小簡報輸出 `OK` 並產生 PNG |
| 字型 | 找得到 Noto Sans CJK TC |
| Hermes | 印出版本 |

網路檢查是 WARN 等級：連不到 Google Fonts／cdnjs 時簡報會退回本機字型，所有模型條件相同，但請記在報告。

## 2. 建立並凍結 profile

照 `profile/PROFILE.md` 做完 3.1–3.4 節：建 `bench-base` → 裝兩個 skill → `apply_freeze_config.sh` → clone 出三個模型 profile → 只改 `model:` → `profile_diff.py` 確認 → 冒煙測試 → `freeze_snapshot.sh`。

```bash
cp profile/models.example.json profile/models.json   # 填 slug、profile 名稱、redact 字詞、雲端單價
```

## 3. 試跑一題

正式跑之前，挑一個模型跑一題確認整條流程：

```bash
bash scripts/run_task.sh qwen4-35b-a3b task4
cat ~/bench-runs/runs/qwen4-35b-a3b/r1/task4/meta.json
git -C ~/hermes-bench status --short          # 應該是空的（已還原）
```

確認 `meta.json` 的 `transcript.tool_calls` 有數字、`hermes_outcome.session_id` 有值、`patch.diff` 有內容。確認後刪掉試跑結果：`rm -rf ~/bench-runs/runs/qwen4-35b-a3b`。

## 4. 正式執行

```bash
bash scripts/run_matrix.sh 1        # 1 輪 = 3 模型 × 4 題 = 12 次，每次最多 30 分鐘
# 想要更穩的結果可跑 3 輪：bash scripts/run_matrix.sh 3（報告會取平均）
```

- 每一輪內的順序隨機，記錄在 `runs/matrix_order.log`。
- 中斷後重跑同一個指令會跳過已完成的題目。
- 地端模型共用 GPU 時不要平行跑；`run_matrix.sh` 本來就是逐一執行。
- 單題要重跑：`FORCE=1 bash scripts/run_task.sh <model> <task> <輪>`，並在 `meta.json` 的 `notes` 寫明原因。

### 人工介入與異常

規格要求記錄「是否觸發人工介入或超時中斷」。超時由腳本自動記錄（`timed_out`）。若 SRE 有任何介入（手動中止、重啟推論伺服器、補跑），編輯該次的 `meta.json`：

```json
"human_intervention": true,
"notes": "推論伺服器 OOM，重啟後 FORCE 重跑"
```

## 5. 匿名化、自動評分、組評審包

```bash
bash scripts/judge_pipeline.sh
```

依序做：

1. `anonymize.py`：每份作答一個隨機 6 碼代號（同一模型在不同題目的代號也不同），只複製 `patch.diff`，遮蔽 `models.json` 的 redact 字詞，解碼表寫到 `~/bench-runs/anon_key.json`。
2. `graders/grade_all.py`：每份作答在暫存目錄 clone 考題、套 patch、跑自動評分，寫出 `auto_scores.json`。題 1 會用原版 `qa.js` 重跑並保存 PNG 到 `qa_slides/`；題 3 會用原版測試檔與隱藏測試重跑。
3. `hydrogen/build_packets.py`：每份作答一個評審包 `packets/<taskN>/<代號>/`。
4. `human/build_gallery.py`：人工盲測用的 gallery 與評分表。

自動評分出現「qa.js 無法執行」或「git apply failed」時，先修環境再對該題重跑：

```bash
"$BENCH_VENV/bin/python" graders/grade_all.py --exam-repo ~/hermes-bench --anon-root ~/bench-runs/anon --task task1 --force
```

## 6. Hydrogen 評審

每個評審包把 `PROMPT.md` 整份貼給 Hydrogen，附上包內其他檔案（題 1 一定要附 `slides/` 的 PNG）。同一題的所有作答在同一批次評完（見 `hydrogen/JUDGE_GUIDE.md` 第四節）。

Hydrogen 的回覆存成 `~/bench-runs/anon/<代號>/<taskN>/hydrogen_scores.json`，然後：

```bash
python3 report/validate_scores.py --anon-root ~/bench-runs/anon --layer hydrogen
```

回覆包在 ```json 區塊裡也沒關係，validator 會抽出 JSON（原檔留成 `.raw`）。分數超出範圍、缺項目、沒有 evidence 都會被擋下，請讓 Hydrogen 重評該份。

## 7. 人工盲測

照 `human/HUMAN_REVIEW.md`：開 `~/bench-runs/human/gallery_task*.html`，填 `human_scores.csv`，然後：

```bash
python3 report/import_human.py --csv ~/bench-runs/human/human_scores.csv --anon-root ~/bench-runs/anon
python3 report/validate_scores.py --anon-root ~/bench-runs/anon
```

## 8. 彙整報告

```bash
python3 report/aggregate.py --runs-root ~/bench-runs/runs --anon-root ~/bench-runs/anon \
  --key ~/bench-runs/anon_key.json --models profile/models.json --out ~/bench-runs/report
```

`report.md` 的順序：營運指標 → 總分 → 雲端 CP 值 → 各題細項 → 紅旗 → 人工 vs Hydrogen 差異 → 缺漏。缺分數時照樣產出，該層以 0 計並列在「缺漏」。

## 9. 營運指標的定義

| 指標 | 來源 | 定義 |
|---|---|---|
| 完工時間 | `meta.json` `wall_clock_s` | `hermes` 行程啟動到結束的牆鐘時間，四題加總，多輪取平均 |
| 平均單輪等待 | `session.jsonl` 時間戳 | 每則 assistant 訊息與前一則訊息的時間差平均（含工具執行時間）；沒有時間戳時以 完工時間 ÷ API 呼叫次數 估算，`meta.json` 會標 `avg_turn_wait_source` |
| 回合數 | `session.jsonl` | assistant 訊息數 |
| 工具呼叫 | `session.jsonl` | 所有 tool_calls 數量 |
| 工具錯誤 | `session.jsonl` | 工具結果標示錯誤、或內容以 Error／Traceback 開頭、或非 0 exit code |
| 重試 | `session.jsonl` | 同一工具、完全相同參數，在最近 3 次呼叫內重複出現（鬼打牆指標） |
| 超時 | `run_task.sh` | 超過 `TASK_TIMEOUT` 被中止 |
| 人工介入 | SRE 手動標記 | 見第 4 節 |
| Profile 變動 | `run_task.sh` | 執行後受監看的 profile 檔案有變動（agent 嘗試改寫記憶、技能或設定） |
| tokens、成本 | `usage.json`（Hermes `--usage-file`） | `models.json` 有填單價時以單價 × tokens 計；否則用 Hermes 的 `estimated_cost_usd`（含輔助模型） |

工具統計是從 Hermes 匯出的 JSONL 用通用規則推算，所有模型用同一套規則，適合互相比較，不適合當絕對值。

## 10. 重置整個測試

```bash
rm -rf ~/bench-runs/{runs,anon,packets,human,report} ~/bench-runs/anon_key.json
bash scripts/reset_workspace.sh
```

凍結快照（`frozen/`）保留，除非要改 profile；改 profile 後所有模型都要重跑。

## 11. 疑難排解

| 狀況 | 處理 |
|---|---|
| `restore_profile.sh` 報 sha256 不符 | 快照被改過。確認原因後 `FORCE=1 freeze_snapshot.sh` 重新凍結，並重跑所有模型 |
| `reset_workspace.sh` 報仍有殘留 | 有行程還在寫檔：`pgrep -af hermes`，結束後再跑 |
| `usage.json` 沒有 session_id | 多半是超時被砍；工具統計會改從 `profile_changes/` 推算 |
| 題 3 全部測試失敗 | 看 `auto_scores.json` 的 `evidence.public_tests.tail`；常見是 agent 改壞了 import |
| qa.js 在評分時失敗 | `check_env.sh` 確認 Playwright；`NODE_PATH` 要指到 `$BENCH_NODE_DIR/node_modules` |
| 評分 `git apply failed` | patch 損毀或 agent 改了 `.gitattributes`；用 `--keep` 看暫存工作區，必要時手動套用 |
