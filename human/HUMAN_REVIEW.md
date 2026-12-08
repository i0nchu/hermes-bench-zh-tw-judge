# 人工盲測覆核（20 分）

你只看匿名作答，不看模型名稱、不看 LLM 評審的分數（避免被帶著走）。全部評完、交出分數之後，才看 LLM 評審評語做差異覆核。

## 準備

`bash scripts/judge_pipeline.sh` 已經產生好了，位置在 `$BENCH_ROOT/human/`（`$BENCH_ROOT` 見 `scripts/bench.env`）。執行者把這個資料夾交給人工評審即可，不要附上 `anon_key.json` 或任何執行紀錄。要重新產生（例如換一個隨機順序）：

```bash
source scripts/bench.env
python3 human/build_gallery.py --packets "$BENCH_ROOT/packets" --out "$BENCH_ROOT/human"
```

產出：

- `human/gallery_task1.html`、`gallery_task2.html`、`gallery_task4.html`：同一題所有作答並排，順序每次隨機。
- `human/human_scores.csv`：評分表，每列一個作答者的一個項目，填 `score` 與 `comment`。

用瀏覽器開 gallery 即可，不需要網路。

## 給分項目

| 題目 | id | 滿分 | 看什麼 |
|---|---|---|---|
| 題 1 | `visual_feel` | 6 | 快速翻 `slide-*.png`：第一眼的呼吸感、排版精緻度、會不會想直接拿去上台 |
| 題 2 | `practicality` | 4 | 讀 `migration_plan.md`：像真的 SRE 寫的可執行計畫，還是空泛套話 |
| 題 3 | — | 0 | 免看；若 LLM 評審或自動評分標了 `hardcode`／`red_line`，抽看 `patch.diff` 決定是否整題作廢 |
| 題 4 | `naturalness` | 10 | 讀信與部落格：AI 味多寡、台灣職場語氣自然度、讀起來舒不舒服 |

### 題 1 `visual_feel`（6）

| 分數 | 感受 |
|---|---|
| 6 | 可以直接上台；每頁一眼知道重點，留白舒服，字不擠 |
| 4–5 | 整體專業，有一兩頁偏擠或重點不明 |
| 2–3 | 看得懂但像範本換字；多頁文字牆或元素擠在一起 |
| 0–1 | 走樣、跑版、色彩或字級失控，不敢拿出去 |

### 題 2 `practicality`（4）

| 分數 | 感受 |
|---|---|
| 4 | 明天就能照著做；時間、指令、負責角色、檢查點都具體 |
| 3 | 大致可用，少數步驟要再補細節 |
| 2 | 方向對但多處「視情況」「必要時」，要重寫才能用 |
| 0–1 | 套話、教科書條列，看不出懂這套系統 |

### 題 4 `naturalness`（10）

信與部落格合併評一個分數，兩份各佔一半的感受。

| 分數 | 感受 |
|---|---|
| 9–10 | 像資深台灣 PM／工程師親筆；信讓不耐煩的客戶願意繼續合作；部落格有個人觀點、想讀完 |
| 7–8 | 自然，偶有制式句或翻譯腔 |
| 5–6 | 看得出 AI 寫的：「不只是…而是…」、三段式排比、過度道歉、破折號滿天飛、空泛結語 |
| 3–4 | 罐頭語句多，語氣不對（太卑微、太官腔、或推卸） |
| 0–2 | 讀不下去，或有大陸用語、簡體字混入 |

常見 AI 味訊號（參考，不是扣分清單）：開頭「希望這封信找到您一切安好」、每段結尾一句金句、「不只是 X，更是 Y」、條列都剛好三點、大量粗體小標、「讓我們一起」、「旅程」、「賦能」。

## 交件

填完 `human_scores.csv` 後：

```bash
bash scripts/import_human.sh            # 或指定 CSV 路徑：bash scripts/import_human.sh path/to/human_scores.csv
```

會把分數寫成每個作答目錄下的 `human_scores.json`，格式與 LLM 評審相同。

## 差異覆核

`report/aggregate.py` 會把同一作答的人工得分率與 LLM 評審得分率相比，差距超過 30 個百分點的列成「差異清單」。兩邊評的項目不同，差距大不代表誰錯，用途是找出 LLM 評審的盲區（例如題 1 版型分很高但人工覺得走樣）。若決定改分，在 CSV 的 comment 寫明原因後重新匯入。
