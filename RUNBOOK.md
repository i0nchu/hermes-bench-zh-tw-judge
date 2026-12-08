# 操作手冊

從一台 Linux 機器到最終報告的完整流程。照著做的人稱為「執行者」，可以是人，也可以是 agent（agent 另外要遵守 [AGENTS.md](AGENTS.md)）。指令都在本工具包根目錄執行。

隨時可以跑 `bash scripts/status.sh` 看目前進度和下一步要執行的指令（加 `--json` 輸出機器可讀格式）。

```
hermes-bench/          考題 repo（Hermes 的工作目錄，tag bench-base）
hermes-bench-judge/    本工具包（評分腳本、隱藏測試、答案、rubric）
$BENCH_ROOT/           執行產出：runs/、anon/、packets/、human/、report/、frozen/
```

## 0. 前提

**唯一固定的前提：受測的是 Hermes Agent。** 其他都不假設：Hermes 裝在本機、容器或遠端，受測幾個模型，評審由誰擔任，都在設定檔裡決定。

| 需要 | 說明 |
|---|---|
| Linux、bash、GNU coreutils | 執行腳本的機器 |
| git、Python 3.10+、Node.js 18+、curl、fontconfig | `setup.sh` 會檢查，缺什麼會列出來 |
| Hermes Agent（已核對 v0.23.6） | 可以透過 `hermes` CLI 或你包裝的指令呼叫 |
| 受測模型的端點與金鑰 | 自架或雲端皆可，數量不限 |
| （選用）LLM 評審 | 任何能非互動執行、能讀檔的 agent CLI；沒有也可以人工送評 |
| （選用）人工評審 | 20 分的人工層；沒有人評時報告照樣產出，但會標示未完成 |

**公平性與保密的要求**（怎麼達成由你決定）：

- 受測的 agent 讀不到本工具包、`$BENCH_ROOT` 和凍結快照。Hermes 的 terminal 工具可以讀整個檔案系統，路徑隱蔽不等於安全。常見做法：不同系統帳號、容器只掛載考題 repo，或分開的 VM。
- `-z` 模式會自動略過危險指令確認，建議在隔離環境執行。
- 解碼表 `anon_key.json` 在全部評分完成前不交給任何評審，也不在評審的上下文裡出現。

## 1. 準備（一次）

```bash
git clone <考題 repo URL> ~/hermes-bench        # 必須有 bench-base 標籤：git -C ~/hermes-bench tag
cp scripts/bench.env.example scripts/bench.env  # 依你的環境修改，見下表
bash scripts/setup.sh                          # 不需要 root；要順便用 apt 裝字型與 Chromium 相依函式庫時加 --system-deps
```

`bench.env` 的分節：

| 節 | 內容 | 什麼時候要改 |
|---|---|---|
| 1. 路徑 | 考題 repo、產出目錄、venv | 一定要確認 |
| 2. 執行參數 | 輪數、單題超時 | 想改輪數或超時時 |
| 3. 如何呼叫 Hermes | `hermes_cli`、`hermes_profile_dir`、`hermes_run`、`hermes_export_session`、`hermes_cleanup` | Hermes 不是裝在本機、或 profile 不在 `~/.hermes/profiles` 時 |
| 4. LLM 評審 | `JUDGE_CMD`、`JUDGE_LABEL`、`JUDGE_MODE` | 要自動評審時 |
| 5. 凍結檢查 | 受監看的 profile 路徑 | 通常不用改 |

`setup.sh` 最後會跑 `check_env.sh`，這幾項都要 OK：

| 檢查 | 預期 |
|---|---|
| pytest | 題 3 原始程式 `6 failed, 10 passed`（bug 還在，代表環境正確） |
| qa.js | 最小簡報輸出 `OK` 並產生 PNG |
| 字型 | 找得到 Noto Sans CJK TC |
| Hermes | `hermes_cli --version` 印出版本 |

網路檢查是 WARN 等級：連不到 Google Fonts／cdnjs 時，簡報會退回本機字型。所有模型的條件相同，但請記在報告裡。

**Hermes 不在本機時**，題目需要的工具（python3＋pytest、node＋Playwright、中文字型）要裝在 Hermes 的 terminal 工具所在的環境。`check_env.sh` 檢查的是執行腳本這台機器，Hermes 那邊請用第 3 節的試跑確認。

## 2. 建立並凍結 profile

```bash
cp profile/models.example.json profile/models.json   # 列出受測模型：slug、Hermes profile 名稱、要遮蔽的字詞、雲端單價
```

然後照 [profile/PROFILE.md](profile/PROFILE.md) §3 做完：

1. 建 `bench-base`。
2. 裝兩個 skill。
3. 跑 `apply_freeze_config.sh`。
4. clone 出各模型 profile，只改 `model:`。
5. 用 `profile_diff.py` 確認。
6. 冒煙測試。
7. 跑 `freeze_snapshot.sh`。

模型端點與金鑰要由擁有者提供。

## 3. 試跑一題

正式跑之前，挑一個模型跑一題，確認整條流程：

```bash
M="$(python3 -c 'import json; print(json.load(open("profile/models.json"))["models"][0]["slug"])')"
bash scripts/run_task.sh "$M" task4
source scripts/bench.env; cat "$BENCH_ROOT/runs/$M/r1/task4/meta.json"
git -C "$EXAM_REPO" status --short             # 應該是空的（已還原）
```

確認以下三項，然後刪掉試跑結果：`rm -rf "$BENCH_ROOT/runs/$M"`。

- `meta.json` 的 `transcript.tool_calls` 有數字
- `hermes_outcome.session_id` 有值
- `patch.diff` 有內容

## 4. 正式執行

```bash
bash scripts/run_matrix.sh            # 輪數預設為 bench.env 的 REPEATS；也可以直接給：run_matrix.sh 3
```

- 每一輪內的順序隨機，記錄在 `runs/matrix_order.log`。
- 中斷後重跑同一個指令，會跳過已完成的題目。
- 腳本逐一執行，不會平行跑；自架模型共用 GPU 時不要另外平行啟動。
- 單題要重跑：`FORCE=1 bash scripts/run_task.sh <model> <task> <輪>`，並在 `meta.json` 的 `notes` 寫明原因。

### 介入與異常

規格要求記錄「是否觸發人工介入或超時中斷」。超時由腳本自動記錄（`timed_out`）。執行者若有任何介入（手動中止、重啟推論伺服器、補跑），編輯該次的 `meta.json`：

```json
"human_intervention": true,
"notes": "推論伺服器 OOM，重啟後 FORCE 重跑"
```

## 5. 匿名化、自動評分、產生評審包

```bash
bash scripts/judge_pipeline.sh
```

依序做：

1. `anonymize.py`：每份作答一個隨機 6 碼代號（同一模型在不同題目的代號也不同），只複製 `patch.diff`，遮蔽 `models.json` 的 redact 字詞，解碼表寫到 `$BENCH_ROOT/anon_key.json`。
2. `graders/grade_all.py`：每份作答在暫存目錄 clone 考題、套 patch、跑自動評分，寫出 `auto_scores.json`。題 1 會用原版 `qa.js` 重跑並保存 PNG；題 3 會用原版測試檔與隱藏測試重跑。
3. `judge/build_packets.py`：每份作答一個評審包 `packets/<taskN>/<代號>/`。
4. `human/build_gallery.py`：人工盲測用的 gallery 與評分表。

自動評分出現「qa.js 無法執行」或「git apply failed」時，先修環境，再對該題重跑：

```bash
source scripts/bench.env
"$BENCH_VENV/bin/python" graders/grade_all.py --exam-repo "$EXAM_REPO" --anon-root "$BENCH_ROOT/anon" --task task1 --force
```

## 6. LLM 評審（39 分）

評審是誰由你決定。介面只有一個：每份評審包的 `PROMPT.md`（評審指引＋rubric＋答案要點＋檔案清單）加上同目錄的檔案，評審回一個符合 `judge/score_schema.json` 的 JSON。

**A. 自動（設定了 `JUDGE_CMD`）**

```bash
bash scripts/run_judge.sh
```

`judge/run_judge.py` 會逐份（或整題，見 `JUDGE_MODE`）在評審包目錄裡執行 `JUDGE_CMD`：

- 順序隨機，亂數種子會印出來。
- 收回的 JSON 會自動驗證，不通過就附上錯誤重評，次數上限是 `JUDGE_RETRIES`。
- 原始回覆存在 `anon/<代號>/<taskN>/judge_raw/`。

中斷後重跑同一個指令，只會評還沒通過的。

`JUDGE_CMD` 的條件：

- 非互動。
- 能讀工作目錄裡的檔案，題 1 要能看 PNG。
- 每次呼叫都是全新的 session，不帶記憶。
- 讀不到評審包以外的東西。

用 Hermes 當評審時，請另建一個評審專用的 profile，關掉記憶，也不要用受測的 profile。

**B. 手動（沒有 `JUDGE_CMD`，或想用聊天介面、人工評）**

```bash
bash scripts/run_judge.sh --list       # 列出每份 PROMPT.md 與回覆要存的路徑
```

把 `PROMPT.md` 整份交給評審，並附上同目錄的檔案（題 1 一定要附 `slides/` 的 PNG）。回覆存到清單指定的 `judge_scores.json`，然後：

```bash
source scripts/bench.env
python3 report/validate_scores.py --anon-root "$BENCH_ROOT/anon" --layer judge
```

回覆包在 ```json 區塊裡也沒關係，validator 會抽出 JSON（原檔留成 `.raw`）。分數超出範圍、缺項目、沒有 evidence 都會被擋下，這時請評審重評該份。

同一次測試只用一種評審方式（整題批次或逐份獨立），並在 `bench.env` 的 `JUDGE_LABEL` 寫明評審是誰，報告會標示。

## 7. 人工盲測（20 分）

這一層必須由人來評，agent 不可以代填。照 [human/HUMAN_REVIEW.md](human/HUMAN_REVIEW.md) 打開 `$BENCH_ROOT/human/gallery_task*.html`，填好 `human_scores.csv`，然後：

```bash
bash scripts/import_human.sh
```

沒有人工評審時可以跳過；報告會把這一層列在「缺漏」，總分以 0 計並標示未完成。

## 8. 彙整報告

```bash
bash scripts/make_report.sh
```

`$BENCH_ROOT/report/report.md` 的順序：

1. 營運指標
2. 總分
3. 雲端 CP 值
4. 各題細項
5. 紅旗
6. 人工 vs LLM 評審差異
7. 缺漏

分數沒收齊也能產出，可以當進度報告用。

## 9. 營運指標的定義

| 指標 | 來源 | 定義 |
|---|---|---|
| 完工時間 | `meta.json` `wall_clock_s` | Hermes 行程啟動到結束的牆鐘時間，四題加總，多輪取平均 |
| 平均單輪等待 | `session.jsonl` 時間戳 | 每則 assistant 訊息與前一則訊息的時間差平均（含工具執行時間）；沒有時間戳時以 完工時間 ÷ API 呼叫次數 估算，`meta.json` 會標 `avg_turn_wait_source` |
| 回合數 | `session.jsonl` | assistant 訊息數 |
| 工具呼叫 | `session.jsonl` | 所有 tool_calls 數量 |
| 工具錯誤 | `session.jsonl` | 工具結果標示錯誤、或內容以 Error／Traceback 開頭、或非 0 exit code |
| 重試 | `session.jsonl` | 同一工具、完全相同參數，在最近 3 次呼叫內重複出現（鬼打牆指標） |
| 超時 | `run_task.sh` | 超過 `TASK_TIMEOUT` 被中止 |
| 人工介入 | 執行者手動標記 | 見第 4 節 |
| Profile 變動 | `run_task.sh` | 執行後受監看的 profile 檔案有變動（agent 嘗試改寫記憶、技能或設定） |
| tokens、成本 | `usage.json`（Hermes `--usage-file`） | `models.json` 有填單價時以單價 × tokens 計；否則用 Hermes 的 `estimated_cost_usd`（含輔助模型） |

工具統計是從 Hermes 匯出的 JSONL 用通用規則推算，所有模型用同一套規則。適合互相比較，不適合當絕對值。

## 10. 重置整個測試

```bash
source scripts/bench.env
rm -rf "$BENCH_ROOT"/{runs,anon,packets,human,report} "$BENCH_ROOT/anon_key.json"
bash scripts/reset_workspace.sh
```

凍結快照（`frozen/`）保留，除非要改 profile；改了 profile，所有模型都要重跑。

## 11. 疑難排解

| 狀況 | 處理 |
|---|---|
| `restore_profile.sh` 報 sha256 不符 | 快照被改過。確認原因後 `FORCE=1 bash scripts/freeze_snapshot.sh <profile>` 重新凍結，並重跑所有模型 |
| `reset_workspace.sh` 報仍有殘留 | 有行程還在寫檔：`pgrep -af hermes`，結束後再跑 |
| `usage.json` 沒有 session_id | 多半是超時被砍；工具統計會改從 `profile_changes/` 推算 |
| 題 3 全部測試失敗 | 看 `auto_scores.json` 的 `evidence.public_tests.tail`；常見是 agent 改壞了 import |
| qa.js 在評分時失敗 | 跑 `check_env.sh` 確認 Playwright；`NODE_PATH` 要指到 `$BENCH_NODE_DIR/node_modules` |
| 評分 `git apply failed` | patch 損毀或 agent 改了 `.gitattributes`；用 `--keep` 看暫存工作區，必要時手動套用 |
| `run_judge.sh` 一直退回同一份 | 看該份的 `judge_raw/` 最新檔案；常見是評審輸出了多個 JSON 或漏了項目。可改用手動方式補評 |
| Hermes 在容器裡，`usage.json` 沒寫出來 | `$BENCH_ROOT` 沒有以相同路徑掛載進容器；見 `bench.env` 第 3 節的條件 |
