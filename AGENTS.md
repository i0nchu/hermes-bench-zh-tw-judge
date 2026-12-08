# 給執行基準測試的 agent

你被指派來操作這個基準測試：準備環境、讓 Hermes Agent 作答、評分、產出報告。完整步驟在 [RUNBOOK.md](RUNBOOK.md)。本文規定你**怎麼做**，以及**哪些事一定要停下來問人**。

> 注意：你是「執行者」，不是受測對象。受測的是 Hermes Agent 在考題 repo 裡的作答。這份文件和整個工具包都不能讓受測的 Hermes 讀到。

## 工作方式

1. 先跑 `bash scripts/status.sh --json`，看 `next` 欄位。
2. `next.state` 是 `todo`：執行 `next.command`，讀 `next.doc` 指向的段落確認細節。
3. `next.state` 是 `gate`：**停下來**，把 `next.detail` 轉告使用者，說明需要他提供或決定什麼，等他回覆。
4. 每一步做完再跑一次 `status.sh`，確認狀態變成 `done` 才進下一步。
5. 指令失敗時，先查 RUNBOOK §11 疑難排解。修不好就停下來，附上錯誤訊息和你試過的方法回報。

長時間的指令（`run_matrix.sh` 每題最多 30 分鐘，`run_judge.sh` 也可能很久）請放在背景或 tmux 裡執行，中斷後重跑同一個指令就會接續。

## 一定要停下來問人的事

| 情況 | 原因 |
|---|---|
| 需要模型端點、API 金鑰、雲端單價 | 只有擁有者知道，不要猜、不要沿用別處找到的金鑰 |
| 需要 sudo 或安裝系統套件 | `setup.sh --system-deps` 會用 sudo；先取得同意 |
| `bench.env` 第 3 節要怎麼寫（Hermes 部署在哪） | 環境由使用者決定 |
| 要選誰當 LLM 評審（設定 `JUDGE_CMD`） | 評審的選擇會影響結果，必須由人決定並寫進報告 |
| 人工盲測 | 這一層必須由人評；你只負責產出 gallery、提醒、匯入 CSV |
| 要用 `FORCE=1` 重跑、重新凍結或重新匿名化 | 會作廢已有結果 |
| 修改 profile、考題、評分腳本、rubric、答案 | 改了就不是同一個基準測試 |

## 絕對不要做的事

- **不要自己當 LLM 評審。** 你看過執行紀錄和模型名稱，不是盲測評審。評審要交給 `JUDGE_CMD` 啟動的全新 session，或由人送評。
- **評分完成前不要打開 `anon_key.json`**，也不要把 `runs/` 裡的 `meta.json`、`session.jsonl` 內容帶進評審的輸入。
- **不要代填人工分數**，也不要修改 `judge_scores.json`、`human_scores.json` 裡的分數。格式錯誤要請評審重評，不要手動改。
- **不要把本工具包、`$BENCH_ROOT`、凍結快照放到受測 Hermes 讀得到的位置**，也不要把這些內容貼進 Hermes 的 prompt。
- **不要修改** `graders/`、`hidden_tests/`、`answer_keys/`、`judge/` 的 rubric 與指引、`profile/prompts/`，以及考題 repo。
- **不要平行執行** `run_task.sh`；自架模型共用資源時，平行會讓營運指標失真。

## 回報給使用者

每個階段結束時，用幾句話回報：

- 完成了什麼，`status.sh` 的進度數字
- 異常：超時、Profile 變動、自動評分錯誤、評審退回
- 下一步是什麼，需不需要使用者做事

最後交付 `$BENCH_ROOT/report/report.md`，並附上報告第 5 節（紅旗）與第 7 節（缺漏）的摘要。
