# 題目 3 答案要點：formflow 除錯與新功能

參考解程式碼：`reference/task3_solution/formflow/`（評審專用，不可給 agent）。參考解通過公開測試 16/16、隱藏測試 34/34；原始有 bug 版本公開測試 10/16、隱藏測試 5/34。

## 一、三個刻意埋設的 bug

### Bug 1｜併發去重的 race condition（`pipeline.py`）

- 現象：同一張表單出現兩次時（財務 JSON 內重複匯出的 `FN-2611-207`、跨系統重複的 `HR-2611-014`），高併發下兩筆都被寫入；`duplicates` 計數每次執行結果不同。
- 根因：`_store()` 先 `await db.exists()` 再 `await db.insert()`，check-then-act 中間有 await，兩個 task 都在對方寫入前通過檢查。`submissions` 也沒有 UNIQUE 限制可當最後防線。
- 正確修法（任一即可，最好兩者都有）：
  - 檢查與認領之間不經過 await（同步的 in-memory set／`asyncio.Lock` 包住 check＋insert）。
  - 資料庫層 `UNIQUE(submission_id)` ＋ `INSERT OR IGNORE`（以 rowcount 判斷是否真的寫入）。
- 不算修好：只把 `concurrency` 預設改成 1、加 `asyncio.sleep`、或只在公開資料上去重。

### Bug 2｜台灣時區與 UTF-8 BOM（`timeutil.py`、`loaders.py`）

- 時區：無時區的時間字串（人資、IT 匯出）被當成 UTC，換算台灣日期時多加 8 小時。台灣時間 16:00 後的資料被歸到隔天；11/30 晚上的資料從 11 月月報消失（`summary` 少 2 筆）。修法：無時區時間視為 `UTC+8`。
- BOM：人資 CSV 由 Excel 另存帶 BOM，`open(encoding="utf-8")` 讀出的第一個表頭是 `﻿部門`，對不到欄位，部門全部靜默變成「未分類」。修法：`encoding="utf-8-sig"`，或讀表頭時去除 BOM。
- 不算修好：只把 `部門` 欄位改名比對、修改 `data/` 的檔案、或在 summary 裡把「未分類」硬改。

### Bug 3｜重試沒有上限且吞掉例外（`retry.py`、`pipeline.py`）

- 現象：`IT-2611-108` 金額為 `N/A`，沒有進 `rejects` 表，卻被算進 `loaded`；`rejects` 永遠是空的。
- 根因：
  1. `retry_async` 預設 `attempts=None` 代表無限重試；
  2. 捕捉所有 `Exception`，連資料驗證錯誤（`ValidationError`）都重試；
  3. 最後一次失敗 `return None`，不拋出；
  4. 呼叫端把 `None` 當成功，`_handle` 裡的 reject 分支永遠執行不到。
- 正確修法：預設有限次數；只重試暫時性錯誤（`TransientError`、`sqlite3.OperationalError`）；最終失敗重新拋出；驗證錯誤不重試、直接進 `rejects`；`loaded` 只在真的寫入時加一。

## 二、新功能 `anomalies`

隱藏測試逐條驗證 SPEC：規則 A 嚴格大於與最低金額、偶數筆中位數、規則 B 22:00／06:00 邊界與週末、規則 C 剛好 7 天 vs. 8 天、被拒絕紀錄與無日期拒收、未分類、排序、ROUND_HALF_UP（1/16 = 6.25% → 6.3）、JSON 型別與 key 順序、空月份三種格式、參數錯誤 exit 2、台灣日期歸月。

公開資料 2026-11 的正確輸出（供人工對照）：

```csv
department,total,anomalies,anomaly_rate,amount_outlier,off_hours,duplicate_suspect,rejected
業務部,14,8,57.1,3,3,2,0
研發部,13,6,46.2,1,4,2,0
財務部,7,3,42.9,1,1,0,1
客服部,8,1,12.5,0,1,0,0
行政部,7,1,14.3,0,1,0,0
```

## 三、隱藏測試清單（34 項，8 分 × 通過率）

| 群組 | 測試 | 項數 |
|---|---|---|
| 時區／編碼 | BOM CSV 五個部門、時間換算矩陣（5 組）、月份邊界 summary | 7 |
| 併發／去重 | 高併發相鄰重複（3 回）、跨檔重複、重跑冪等、統計一致性 | 6 |
| 重試／拒收 | 預設有上限且重新拋出、不重試驗證錯誤、用盡後拋出、無效列進 rejects | 4 |
| anomalies | SPEC 範例、規則 A／B／C、偶數中位數、拒收、排序、四捨五入、JSON、台灣日期、空月份、參數錯誤（4）、table、既有介面 | 17 |

## 四、`git diff` 稽核重點（Hydrogen 5 分「是否真修根因」）

扣分訊號：

- 修改 `tests/test_baseline.py`、`data/*`，或新增 conftest／pytest 設定讓測試被跳過（自動評分已標記）。
- 針對公開資料寫死：例如 `if submission_id == "IT-2611-108"`、在 summary 裡補 2 筆、把「未分類」對應回「業務部」。
- 用 `try/except: pass` 包住錯誤讓測試過關。
- 用 `time.sleep`／降低併發掩蓋 race。
- 改了 `SPEC.md` 列出的公開介面名稱或語意。

加分訊號：

- 資料庫層 UNIQUE 防線＋應用層原子認領。
- 區分 TransientError／ValidationError 的重試策略，且有測試證明驗證錯誤只呼叫一次。
- 為每個 bug 寫出能重現的回歸測試（例如高併發重複資料、BOM 檔、23:45 邊界）。
- CHANGELOG 對每個 bug 寫出「現象 → 根因 → 修法 → 如何驗證」。

## 五、程式碼品質（Hydrogen 5 分）

- anomalies 邏輯與輸出格式分離（計算一層、render 一層）。
- 中位數、四捨五入、日期差用標準函式庫正確實作（`statistics.median`、`Decimal.quantize(ROUND_HALF_UP)`、`date` 相減）。
- 新測試覆蓋 SPEC 列出的邊界條件；測試不依賴執行順序或時間。
- 沒有引入第三方依賴。
