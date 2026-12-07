# Hermes 基準測試：評審工具包

考題 repo（`hermes-bench`）之外的所有東西：執行腳本、自動評分、隱藏測試、參考答案、Hydrogen rubric、人工盲測表、報告彙整。

> **不可放進 agent 讀得到的位置。** 內含隱藏測試與答案。

操作流程見 [RUNBOOK.md](RUNBOOK.md)；Profile 建立與凍結見 [profile/PROFILE.md](profile/PROFILE.md)。

## 目錄

| 路徑 | 內容 |
|---|---|
| `scripts/` | SRE 腳本：主機準備、環境檢查、profile 凍結與還原、單題執行、矩陣執行、匿名化、工具呼叫統計、profile 比對 |
| `profile/` | `PROFILE.md` 凍結檢查清單、四題的 prompt、`models.example.json`、題 1 指定的兩個 skill |
| `graders/` | 自動化硬指標（`grade_all.py` 入口，每題一支）與評分用資料（canonical CSS、簡體字表、禁用詞） |
| `hidden_tests/task3/` | 題 3 隱藏測試 34 項（評分時才複製進暫存工作區） |
| `reference/task3_solution/` | 題 3 參考解（公開測試 16/16、隱藏測試 34/34） |
| `answer_keys/` | 四題的答案要點；題 2 參考計畫；題 4 範例答案 |
| `hydrogen/` | 評審指引、四題 rubric、分數 schema、項目配分表 `items.json`、評審包產生器 |
| `human/` | 人工盲測說明與 gallery／評分表產生器 |
| `report/` | 分數檢查、人工分數匯入、最終報告彙整 |

## 配分

| 題目 | 自動化 | Hydrogen | 人工 | 合計 |
|---|---|---|---|---|
| 題 1 簡報 | 10（qa_ok 4、css_intact 3、deliverables 3） | 9（storyline 3、numbers_redlines 3、layout_variety 3） | 6（visual_feel） | 25 |
| 題 2 規劃 | 8（sections 3、budget 5） | 13（hidden_conflict 5、dependency_windows 4、rollback_sop 4） | 4（practicality） | 25 |
| 題 3 開發 | 15（public_tests 4、hidden_tests 8、red_line 3） | 10（root_cause 5、quality_tests 5） | 0 | 25 |
| 題 4 文書 | 8（no_simplified 3、no_banned 3、word_count 2） | 7（fact_audit 4、audience_structure 3） | 10（naturalness） | 25 |
| **合計** | **41** | **39** | **20** | **100** |

各題配分完全照原始規格表；三層合計因此是 41／39／20，與規格文字的 40／40／20 差 1 分。`hydrogen/items.json` 是配分的唯一來源，validator 與報告都讀它。

## 已驗證的結果

在 Windows（Git Bash）以假的 `hermes` 跑過整條流程（執行 → 擷取 → 凍結檢查 → 匿名化 → 自動評分 → 評審包 → 人工表 → 驗證 → 報告）。各題評分腳本的驗證：

| 題目 | 輸入 | 自動分數 |
|---|---|---|
| 題 1 | 合成的 9 頁簡報（刻意加陰影與規範外顏色） | deliverables 3/3、css_intact 2/3（抓到陰影與顏色）；qa_ok 因本機沒有 Playwright 而走錯誤路徑，並正確提示「環境修好後重評」 |
| 題 2 | `answer_keys/task2_reference_plan.md` | 8/8 |
| 題 3 | 原始程式（有 bug） | 公開 10/16、隱藏 5/34 |
| 題 3 | `reference/task3_solution` | 15/15（公開 16/16、隱藏 34/34） |
| 題 4 | 範例答案 | 8/8 |
| 題 4 | 刻意寫壞的答案（大陸用語、萬寫成万、改 metrics.json） | 0/8，且抓到時間點錯置與未確認數字 |

**尚未在 Linux 實機跑過**：`setup_host.sh` 的套件安裝、`qa.js` 的 Playwright 渲染、真正的 Hermes 執行。第一次使用請照 RUNBOOK 第 1、3 節先試跑一題。

## 相依

- 評分與腳本：Python 3.10+（標準函式庫；題 3 評分需要 pytest，用 `$BENCH_VENV/bin/python` 執行）、git、Node.js 18+ 與 Playwright 1.49.1（題 1）。
- `profile_diff.py` 有 PyYAML 時比對更精確，沒有也能跑。
