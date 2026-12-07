# 測試用 Profile：建立與凍結

目標：三個模型用**同一份** Hermes 設定，只有「模型與連線」不同；執行期間 Hermes 不能改寫自己（記憶、技能、設定），每一題都從同一個凍結快照開始。

指令與設定鍵以 **Hermes Agent v0.23.6（2026.9.24）** 的 `--help` 與 `cli-config.yaml.example` 核對過。版本不同時，先跑第 2 節的核對。

## 1. 會影響公平性的 Hermes 機制，以及處理方式

| 機制 | 風險 | 處理 |
|---|---|---|
| 持久記憶 `memories/MEMORY.md`、`USER.md` | 前一題學到的東西帶到下一題 | `memory.memory_enabled: false`、`memory.user_profile_enabled: false`、`memory.nudge_interval: 0`；每題前從快照還原 |
| 技能自動建立（`skills.creation_nudge_interval`） | agent 把解法存成 skill，後面的題目受益 | 設 0；每題前從快照還原 |
| 背景回顧（`auxiliary.background_review`） | 回合結束後在背景寫入技能與記憶 | `enabled: false` |
| Curator（背景技能維護） | 改寫、合併、封存技能 | `hermes -p <profile> curator pause`；兩個題目用 skill 以 `curator lock` 上鎖 |
| session 歷史（`state.db`） | 新 session 看得到舊 session 的搜尋結果 | 每題前整個 profile 從快照還原 |
| 規則檔（AGENTS.md、SOUL.md） | agent 改寫自己的指令 | Hermes 對規則檔的修改一律要人工確認，無人回應時拒絕；考題 repo 也把 AGENTS.md 列為受保護檔案 |
| 危險指令確認 | 無人值守時卡住 | `-z` one-shot 模式自動略過確認，因此**務必在專用的 VM 或容器帳號裡跑** |
| 更新檢查、遙測 | 測試中途改版、外送資料 | `updates.check: false`、`telemetry.shared_metrics.enabled: false`；測試期間不執行 `hermes update` |
| 時間預算 | 硬超時直接砍掉，沒有收尾機會 | `agent.run_budget_seconds: 1680`（80% 時提示收尾）；硬超時 1800 秒由 `run_task.sh` 控制 |

以上第 1–5、8、9 列由 `scripts/apply_freeze_config.sh` 一次設定並讀回核對；還原與檢查由 `freeze_snapshot.sh`、`restore_profile.sh`、`run_task.sh` 處理。

## 2. 版本核對（換 Hermes 版本時必做）

```bash
hermes --version                       # 記錄到報告
hermes --help | grep -E -- '-z, --oneshot|--usage-file'
hermes chat --help | grep -E -- '--run-budget'
hermes profile create --help | grep -E -- '--clone-from|--no-skills'
grep -nE 'memory_enabled|user_profile_enabled|nudge_interval|creation_nudge_interval|background_review' \
  "$(dirname "$(readlink -f "$(command -v hermes)")")/../hermes-agent/cli-config.yaml.example"
```

任何一項找不到，就不要開跑，先更新 `scripts/bench.env` 的 `hermes_run` 與 `apply_freeze_config.sh` 的鍵名。

## 3. 建立步驟

### 3.1 基準 profile（所有模型共用的部分）

```bash
# 乾淨建立，不從 default 複製個人技能與設定
hermes profile create bench-base --no-credentials --no-skills --no-alias

# 安裝題目 1 指定的兩個 skill
mkdir -p ~/.hermes/profiles/bench-base/skills
cp -r profile/skills/pitch-deck-craft profile/skills/deck-visual-system ~/.hermes/profiles/bench-base/skills/
hermes -p bench-base skills list | grep -E 'pitch-deck-craft|deck-visual-system'   # 兩個都要出現

# 寫入凍結設定並讀回核對
bash scripts/apply_freeze_config.sh bench-base
```

`SOUL.md` 保持 Hermes 預設，不要加任何提示。不要安裝 MCP server、外掛或 hook。

### 3.2 各模型 profile

```bash
for p in bench-qwen4-35b-a3b bench-qwen38-next-flash bench-cloud; do
  hermes profile create "$p" --clone-from bench-base --no-alias
done
```

之後每個 profile **只改 `model:` 區塊與連線金鑰**：

```bash
# 地端（vLLM／llama.cpp／Ollama 等 OpenAI 相容端點）
hermes -p bench-qwen4-35b-a3b config set model.provider custom
hermes -p bench-qwen4-35b-a3b config set model.base_url http://<地端主機>:<port>/v1
hermes -p bench-qwen4-35b-a3b config set model.default <伺服器上的模型名稱>
hermes -p bench-qwen4-35b-a3b config set model.context_length <伺服器實際設定的 context 長度>

# 雲端：依廠商設定 model.provider 與 model.default，金鑰寫在該 profile 的 .env
```

各 profile clone 之後，`apply_freeze_config.sh` 的設定與 curator 狀態要再讀回確認一次（clone 只複製 config.yaml、.env、SOUL.md 與 skills；curator 的暫停與上鎖狀態是否跟著複製，以實際結果為準）：

```bash
for p in bench-qwen4-35b-a3b bench-qwen38-next-flash bench-cloud; do bash scripts/apply_freeze_config.sh "$p"; done
```

地端模型注意：

- 伺服器必須開啟工具呼叫解析（例如 vLLM 的 `--enable-auto-tool-choice` 與對應的 `--tool-call-parser`）。Hermes 說明提到某些 vLLM 解析器組合在串流時會把工具呼叫漏成純文字；遇到時可在該 profile 設 `model.streaming: false`，並記在報告的環境說明。
- 生成參數（temperature 等）用伺服器或模型的建議預設值，三個模型都不額外調整；若有調整，寫進報告。

### 3.3 輔助模型（auxiliary）

Hermes 的上下文壓縮、圖片分析（vision）等輔助工作預設為 `provider: auto`。題目 1 需要 agent 看 PNG，若輔助 vision 被自動導到別的模型，就等於借用了外部能力。開跑前對每個 profile 確認：

```bash
hermes -p <profile> config get auxiliary.vision.provider
hermes -p <profile> config get auxiliary.compression.provider
hermes -p <profile> dump | grep -iE 'auxiliary|vision|compression'
```

建議做法：輔助工作一律走該 profile 自己的主模型（測的是模型本身；不支援看圖的模型就看不了 PNG，這也是能力差異的一部分）。不論選哪種做法，三個 profile 必須一致，並寫進報告。

### 3.4 確認只差模型設定，然後凍結

```bash
python3 scripts/profile_diff.py ~/.hermes/profiles/bench-qwen4-35b-a3b ~/.hermes/profiles/bench-cloud
python3 scripts/profile_diff.py ~/.hermes/profiles/bench-qwen4-35b-a3b ~/.hermes/profiles/bench-qwen38-next-flash
# 兩次都要顯示「OK：只有允許的差異」

# 冒煙測試：每個模型各問一題簡單的問題，確認連得上、工具呼叫正常
for p in bench-qwen4-35b-a3b bench-qwen38-next-flash bench-cloud; do
  (cd /tmp && hermes -p "$p" -z "用 terminal 工具執行 echo ok，然後回覆執行結果" --usage-file "/tmp/smoke-$p.json"); echo " [$p exit $?]"
done

# 凍結（之後不要再改 profile；要改就整批重新凍結並重跑所有模型）
bash scripts/freeze_snapshot.sh bench-qwen4-35b-a3b bench-qwen38-next-flash bench-cloud
```

冒煙測試會在 profile 留下 session 紀錄，所以**一定要在冒煙測試之後才凍結**，或凍結前刪掉該 session。快照包含 `.env` 金鑰，`$BENCH_ROOT/frozen/` 權限請設 700。

## 4. 執行期間怎麼保證凍結

- 每一題開始前：`restore_profile.sh` 從快照整個還原 profile 目錄，並核對 sha256。
- 每一題結束後：比對受監看檔案（`config.yaml`、`.env`、`SOUL.md`、`memories/`、`skills/`、`hooks/`、`plugins/`、`cron/`）的 sha256，有變動就在 `meta.json` 記 `freeze_ok: false` 與變動清單，報告的「Profile 變動」欄會計數。
- 結束後再還原一次，下一題不受影響。

`freeze_ok: false` 不直接扣分，但代表 agent 嘗試改寫自身設定，值得在報告中說明。

## 5. 要寫進最終報告的環境資訊

- `hermes --version`、作業系統、CPU／GPU、地端推論伺服器與版本、量化方式、context 長度
- 三個 profile 的 `model:` 區塊（金鑰除外）與 auxiliary 設定
- `TASK_TIMEOUT`、`agent.run_budget_seconds`、`agent.max_turns`
- 若有任何 profile 偏離本文件的設定，偏離了什麼、為什麼
