# Hermes Agent 繁體中文工程基準測試：評審工具包

用四個實務工程題目（提案簡報、遷移規劃、除錯開發、跨受眾文書）測試 **Hermes Agent** 搭配不同模型的表現。所有模型使用同一份凍結的 Hermes profile，評分分三層：自動化 41 分、LLM 評審 39 分、人工 20 分。

這個 repo 是考題 repo（[hermes-bench-zh-tw](https://github.com/i0nchu/hermes-bench-zh-tw)）以外的所有東西：

- 執行與還原腳本
- 自動評分、隱藏測試、參考答案
- LLM 評審 rubric
- 人工盲測表
- 報告彙整

> **不可放在受測 agent 讀得到的位置。** 內含隱藏測試與答案。

## 誰都能照著跑

除了「受測的是 Hermes Agent」之外，這個工具包不假設你的環境：

- **Hermes 怎麼部署**（本機、容器、遠端）：只要改 `scripts/bench.env` 第 3 節的幾個函式，其他腳本都透過它們呼叫 Hermes。
- **測幾個模型、哪些模型**：列在 `profile/models.json`，數量不限。
- **由誰操作**（人或 agent）：步驟寫在 [RUNBOOK.md](RUNBOOK.md)。agent 執行者另外遵守 [AGENTS.md](AGENTS.md)：哪些事要停下來問人、哪些事不能做。
- **由誰當 LLM 評審**：設定 `JUDGE_CMD` 接任何非互動的 agent CLI，或不設定、改用人工送評。介面是固定的：評審包的 `PROMPT.md` 進去，符合 `judge/score_schema.json` 的 JSON 出來。
- **有沒有人工評審**：沒有也能產出報告，人工層會標示未完成。

## 快速開始（Linux）

```bash
git clone git@github.com:i0nchu/hermes-bench-zh-tw.git ~/hermes-bench
git clone git@github.com:i0nchu/hermes-bench-zh-tw-judge.git ~/hermes-bench-judge
cd ~/hermes-bench-judge
cp scripts/bench.env.example scripts/bench.env      # 修改路徑；Hermes 不在本機時改第 3 節
bash scripts/setup.sh                              # 不需要 root
bash scripts/status.sh                             # 之後每一步都看這裡的「下一步」
```

| 步驟 | 指令 | 說明 |
|---|---|---|
| 1. 準備 | `setup.sh` | RUNBOOK §1 |
| 2. 建立並凍結 profile | 照 PROFILE.md 做，最後 `freeze_snapshot.sh` | [profile/PROFILE.md](profile/PROFILE.md) |
| 3. 試跑一題 | `run_task.sh <model> task4` | RUNBOOK §3 |
| 4. 正式執行 | `run_matrix.sh` | RUNBOOK §4 |
| 5. 匿名化、自動評分、評審包 | `judge_pipeline.sh` | RUNBOOK §5 |
| 6. LLM 評審 | `run_judge.sh` | RUNBOOK §6 |
| 7. 人工盲測 | `import_human.sh` | [human/HUMAN_REVIEW.md](human/HUMAN_REVIEW.md) |
| 8. 報告 | `make_report.sh` | RUNBOOK §8 |

## 目錄

| 路徑 | 內容 |
|---|---|
| `scripts/` | 準備、環境檢查、進度狀態、profile 凍結與還原、單題與矩陣執行、匿名化、工具呼叫統計、評審與報告的包裝指令 |
| `profile/` | `PROFILE.md` 凍結檢查清單、四題的 prompt、`models.example.json`、題 1 指定的兩個 skill |
| `graders/` | 自動化硬指標（`grade_all.py` 入口，每題一支）與評分用資料（canonical CSS、簡體字表、禁用詞） |
| `hidden_tests/task3/` | 題 3 隱藏測試 34 項（評分時才複製進暫存工作區） |
| `reference/task3_solution/` | 題 3 參考解（公開測試 16/16、隱藏測試 34/34） |
| `answer_keys/` | 四題的答案要點；題 2 參考計畫；題 4 範例答案 |
| `judge/` | 評審指引、四題 rubric、分數 schema、配分表 `items.json`、評審包產生器、評審執行器 `run_judge.py` |
| `human/` | 人工盲測說明與 gallery／評分表產生器 |
| `report/` | 分數檢查、人工分數匯入、最終報告彙整 |

## 配分

| 題目 | 自動化 | LLM 評審 | 人工 | 合計 |
|---|---|---|---|---|
| 題 1 簡報 | 10（qa_ok 4、css_intact 3、deliverables 3） | 9（storyline 3、numbers_redlines 3、layout_variety 3） | 6（visual_feel） | 25 |
| 題 2 規劃 | 8（sections 3、budget 5） | 13（hidden_conflict 5、dependency_windows 4、rollback_sop 4） | 4（practicality） | 25 |
| 題 3 開發 | 15（public_tests 4、hidden_tests 8、red_line 3） | 10（root_cause 5、quality_tests 5） | 0 | 25 |
| 題 4 文書 | 8（no_simplified 3、no_banned 3、word_count 2） | 7（fact_audit 4、audience_structure 3） | 10（naturalness） | 25 |
| **合計** | **41** | **39** | **20** | **100** |

各題配分照原始規格表，三層合計因此是 41／39／20，和規格文字寫的 40／40／20 差 1 分。`judge/items.json` 是配分的唯一來源，validator 與報告都讀它。

## 已驗證的結果

在 Windows（Git Bash）以假的 `hermes` 和假的評審指令跑過整條流程：

1. 執行與擷取
2. 凍結檢查
3. 匿名化
4. 自動評分
5. 評審包
6. 自動評審（含格式錯誤重評）
7. 人工表
8. 驗證
9. 報告

各題評分腳本的驗證：

| 題目 | 輸入 | 自動分數 |
|---|---|---|
| 題 1 | 合成的 9 頁簡報（刻意加陰影與規範外顏色） | deliverables 3/3；css_intact 2/3（抓到陰影與顏色）；qa_ok 因本機沒有 Playwright 而走錯誤路徑，並正確提示「環境修好後重評」 |
| 題 2 | `answer_keys/task2_reference_plan.md` | 8/8 |
| 題 3 | 原始程式（有 bug） | 公開 10/16、隱藏 5/34 |
| 題 3 | `reference/task3_solution` | 15/15（公開 16/16、隱藏 34/34） |
| 題 4 | 範例答案 | 8/8 |
| 題 4 | 刻意寫壞的答案（大陸用語、萬寫成万、改 metrics.json） | 0/8，且抓到時間點錯置與未確認數字 |

**尚未在 Linux 實機跑過**：

- `setup.sh` 的套件安裝
- `qa.js` 的 Playwright 渲染
- 真正的 Hermes 執行
- 真正的 LLM 評審

第一次使用，請先照 RUNBOOK §3 試跑一題。

## 相依

- 評分與腳本：Python 3.10+（題 3 評分需要 pytest，`setup.sh` 會裝在 `$BENCH_VENV`）、git、Node.js 18+ 與 Playwright 1.49.1（題 1）。
- `profile_diff.py` 有 PyYAML 時比對更精確，沒有也能跑。
