---
name: "deck-visual-system"
description: "把提案文件或既有內容編排成簡報、或修改簡報版面時套用的視覺系統：單一主色卡片式風格照抄，版面依內容選呈現方式。內含選版流程、可直接複製的 1920×1080 HTML/CSS、17 種版型、PowerPoint 輸出與檢查腳本；可與 pitch-deck-craft 搭配。"
---

# 簡報視覺系統：單色卡片式

這份 Skill 給的是**可以直接複製的 HTML／CSS 程式碼**，數值都是從一份完成的簡報逐一量出來、再渲染比對過的。原則只有一句：

> **視覺語言照抄，版面依內容設計。**

- **照抄、不能改**：色票、字級、字體、導覽列、卡片與元件的樣式（第 2–5 節）。換顏色、改字級、加陰影或裝飾，畫面就會走樣。
- **要依內容設計**：每頁怎麼排。先想清楚這頁觀眾要看懂什麼，再選最清楚的畫法（第 1.3 節）。第 6 節的版型是示範：能直接表達就用，不能就用第 5 節的元件依格線自己組。把新內容硬塞進舊版型，結果會像換了字的舊簡報。

通常使用者會先給一份完整的內容文件（提案方向、各段細節、數字與來源），模型的工作是**編排與視覺呈現**，不是重寫內容。

**和 pitch-deck-craft 搭配**：pitch-deck-craft 決定講什麼、順序、每頁的主張與證據；本 Skill 決定怎麼呈現。兩份都有時，先用 pitch-deck-craft 排出頁表，再從本 Skill 第 1.3 節開始做頁面；只有本 Skill 時，照第 1.1–1.2 節自己補做內容判斷。

---

## 0. 六條鐵則（違反任何一條，結果就不會像）

1. **畫布固定 1920 × 1080 px**，一頁一個 `<section class="slide">`。輸出 PowerPoint 時投影片尺寸設 **20 × 11.25 吋**（1 px = 9525 EMU，pt = px × 0.75）。不要用 13.33 × 7.5 吋，也不要用 1280 × 720 再放大。
2. **第 3 節的 CSS 整段貼上，數值一個都不改**。不加陰影、不加新顏色、不換字體、不把直角改圓角。
3. **每頁先決定呈現方式，再組版面**（第 1.3 節）。第 6 節的版型能直接表達就照抄它的結構與座標；不能時用第 5 節元件依第 2 節格線自組。不要為了套版型改變內容的形狀：循環不要畫成直線，旅程不要寫成條列，沒有數字的卡不要硬湊大數字。
4. **標題一行、卡片小標一行、膠囊標題一行**。放不下就刪字或拆頁，**不縮字級**。最小字級 20 px，只有來源列用 20 px。
5. **做完一定要跑第 9 節的檢查並逐頁看 PNG**；看不到圖就請使用者回傳截圖。
6. **內容以使用者的文件為準**：只壓縮、拆分、重組成版面元素，不新增文件沒有的事實、數字、功能或承諾，不改數字與專有名詞。

---

## 1. 從內容文件到簡報（標準流程）

### 1.1 讀文件，抽出四樣東西
1. **章節**：文件的大段落 → 導覽列分頁（4–7 個，每個 2–5 字）。
2. **每段的主張**：這段想讓聽眾相信什麼，寫成一句話 → 之後當頁標題。
3. **所有數字**：連同單位、比較基準、出處、是否為模擬或假設值 → 大數字與來源列。
4. **素材**：截圖、照片、圖表資料、標誌 → 版型裡的圖片位置。

### 1.2 先排頁表，再做頁面
每頁一列，欄位固定：

| 頁 | 章節（分頁） | 頁標題（一句主張） | 觀眾 3 秒內要看到什麼 | 呈現方式（第 1.3 節） | 要放的元素 | 來源列 | 講稿備註 |
|---|---|---|---|---|---|---|---|

「觀眾 3 秒內要看到什麼」只填一樣：一個數字、一個畫面、一個對比、一個循環、一條時間線或一張圖。填不出來，代表這頁的主張還不清楚，先回頭整理內容。

使用者在場時，先給他看頁表再動手；沒人回覆就照頁表做，並在交付時附上頁表。

### 1.3 選呈現方式：先看內容的關係，再選畫法

| 內容的關係 | 最清楚的畫法 | 可用的版型 |
|---|---|---|
| 一個數字就是重點 | 主視覺數字：200 px 大數字＋兩行解釋＋拆解圖 | 16 |
| 三個並列的問題或數據 | 三張大數字卡 | 03 |
| 每天、每次重複的機制 | 環形循環圖，支線拉到圈外 | 14 |
| 先後步驟 | 橫向流程卡＋箭頭 | 06 上半 |
| 時間演進、使用者旅程 | 時間軸＋每個時間點一張畫面卡 | 15 |
| 產品怎麼用 | 手機或網頁模擬畫面當主角，說明退到旁邊 | 17、11 |
| 前後、錯對、現況與方案的對照 | 左右對照，左深紅或灰、右主色或 tint | 04 |
| 數量比較、分布、趨勢 | 圖表，結論寫在圖上 | 06 下半、16 右半 |
| 逐項和其他方案比較 | 比較表，我方欄 `hlcol` | 08 |
| 系統組成、資料流 | 資料 → 元件 → 產出 | 12 |
| 總數拆解、階層 | 樹狀拆解 | 自創版面 |
| 對象分群、人物 | 人物卡或分群卡 | 10、09 |
| 五到六個並列的優勢或功能 | 優勢格 | 09 |
| 不同角色各自的好處 | 價值卡 | 07 |
| 理論或研究依據 | 依據卡：出處＋一句話＋怎麼用在產品上 | 自創版面（三欄卡） |
| 分階段計畫 | 由左到右的階段卡，目標數字放上方 | 07 或 15 的結構 |
| 驗證數據＋計算方法 | 表格＋步驟 | 05 |
| 章節總覽、開場、收尾 | 目錄、封面、結尾 | 02、01、13 |

一段內容同時有兩種關係時（例如循環裡有一組數據），選觀眾最該記住的那個當主角，另一個縮小放旁邊或移到下一頁。放不進一頁就拆頁，不要硬塞。

### 1.4 節奏與吸睛
- **每章至少一頁主視覺頁**：產品畫面、循環圖、時間軸、關鍵圖表或一個大數字佔版面一半以上。
- **同一個版型全篇最多用兩次**（封面、目錄、結尾除外）；不要連續三頁都是卡片加文字或表格。
- **產品的獨特元素要畫出來**：分數、等級、徽章、角色、證書、報表這類東西，用模擬畫面或元件畫給觀眾看，不要只寫成文字。
- **大數字欄位只放真正的數字**；沒有數字的卡改用圖示＋短句。
- **同一組數據只完整呈現一次**；其他頁需要時只引用結論。
- 文字密集的頁（表格、對照表）前後接一頁視覺頁，讓觀眾喘口氣。

### 1.5 文字怎麼壓縮
- 能做的：段落 → 一句標題＋一句小標＋兩行說明；條列 → 一項一張卡；比較 → 表格；先後順序 → 步驟或流程卡；文中的關鍵數字 → 拉出來當大數字。
- 不能做的：加入文件沒有的數字或例子；把「預估、模擬」寫成既成事實；換掉產品名、功能名等專有名詞；刪掉影響結論的前提或限制（放不下就移到副標或來源列）。
- 被刪減的細節寫進講稿備註（pptx 的備忘稿、HTML 的 `<!-- 講稿：… -->`）。

### 1.6 各元素的字數容量（全形字，超過就刪或拆頁）

| 元素 | 容量 |
|---|---|
| 頁標題 | 1 行，約 30 字 |
| 頁副標 | 1 行，約 55 字 |
| 卡片小標（.hd 30 px，三欄卡） | 1 行，約 12 字 |
| 三欄卡說明（29 px） | 每行約 17 字，最多 2 行 |
| 大數字 | 7 個字元以內（單位另計） |
| 結論框 `.callout` | 每行約 17 字，最多 2 行 |
| 淺色訊息帶 | 1 行，約 45 字 |
| 對照版型右欄 | 每行約 28 字，最多 2 行 |
| 比較表我方欄 | 每行約 20 字，最多 2 行 |
| 優勢格說明 | 每行約 18 字，最多 2 行 |
| 截圖版型功能說明（23 px） | 每行約 19 字，最多 3 行 |
| 架構圖元件說明 | 1 行，約 30 字 |
| 來源列 | 1 行，約 85 字 |

### 1.7 這套風格的設計精髓（每頁都要做到）
1. **三層訊息**：標題講結論、副標補前提、底部一條訊息帶或結論框收斂成一句。聽眾只看標題也知道這頁在說什麼。
2. **數字領頭**：有數字的卡，最醒目的是一個 primary 粗體數字，文字只負責解釋這個數字；沒有數字的卡用圖示＋短句，不硬湊。
3. **位置感**：頂部章節導覽標出現在講到哪一章，右上角固定作品名與頁碼。
4. **一頁只強調一處**：一張 `card hl`、表格的我方欄、流程的最後一步，三選一。
5. **對比靠顏色深淺，不靠新顏色**：現況用 primary-dark 或灰字，方案用 primary 或 tint 底；對手欄灰字、我方欄紅字。
6. **格線填滿**：卡片同寬同距、填滿 1792 × 756 的內容區，不留大片空白、不擠成一團。
7. **每個數字有出處**：來源列交代資料來源，模擬或假設值標明「模擬」。
8. **圖示只當記號**：Font Awesome 實心圖示放在圓形底裡，不拿來裝飾。
9. **版面跟著內容走**：同一套顏色與元件，依每頁內容選畫法；整份看起來一致，但每頁的形狀不同。

### 1.8 產出與檢查
1. 建 HTML 檔：第 4 節骨架＋第 3 節 CSS；逐頁貼版型、換內容，導覽列與頁碼逐頁更新。
2. 輸出：PNG／PDF 見 8.1；PowerPoint 見 8.2。
3. 檢查：第 9 節腳本＋人工清單，並對照頁表確認沒有漏掉文件的段落或數字。

不能執行程式的環境：照樣寫出完整 HTML 交給使用者，請他用 Chrome 開啟、全螢幕截圖或列印成 PDF（紙張 1920 × 1080 px、勾選背景圖形）。

---

## 2. 規格速查

### 色票

| Token | 色碼 | 用在哪裡 |
|---|---|---|
| primary | `#C8102E` | 大數字、目前章節分頁、表頭、實心圖示圓、編號圓、箭頭、實色訊息帶、頁碼數字 |
| primary-dark | `#8E0E1C` | 卡片小標、小標籤底色、左側（現況）膠囊、目錄第 2 張以後的色塊 |
| tint | `#FBEDEE` | 淺底圖示圓、強調卡片底色、交錯卡片底色、結論框、淺色訊息帶 |
| tint-strong | `#F6DADC` | 非目前章節的分頁底色、頁碼格底色 |
| border | `#F2C4CB` | 卡片邊框（2 px）、項目分隔線（1.5 px）、膠囊邊框 |
| line | `#E7D3D6` | 表格格線（1 px） |
| bar-soft | `#F4C9CC` | 圖表次要長條、底部註記的圖示圓 |
| tab-text | `#8A5A60` | 非目前章節的分頁文字 |
| text | `#222222` | 標題、內文 |
| text-2 | `#5F5F5F` | 副標、說明、對手欄文字、來源列 |
| positive | `#1A8A4A` | 只用在「比較好」的數值，一頁最多一處 |

背景：水平漸層 `#FFFFFF → #FBEDEF`（左到右）。卡片一律白底或 tint 底，**沒有任何陰影**。

### 字級（1920 畫布 px；pptx 的 pt = px × 0.75）

| 元素 | px | 字重／色 |
|---|---|---|
| 封面品牌字／產品名方塊 | 132／112 | 粗／text；方塊 primary 底白字 |
| 封面定位句／標語 | 60／34 | 粗／text；粗／primary |
| 頁標題 | 52（行高 85） | 粗／text |
| 頁副標 | 28（行高 50） | 粗／text-2 |
| 導覽分頁／作品名／頁碼 | 26／23／28 | 粗 |
| 大數字 | 60（大卡 88、次要 48、小 40） | 粗／primary |
| 卡片小標 | 30（大 36） | 粗／primary-dark |
| 膠囊標題 | 28 | 粗／白 |
| 小標籤 | 24 | 粗／白 |
| 內文 | 29（小 26、更小 25、密集 23） | 一般／text |
| 淺色訊息帶 | 31 | 一般；開頭粗體 primary |
| 表格 | 25（大表 28） | 表頭粗白；內容一般 |
| 註解 | 22 | 一般／text-2 |
| 來源列 | 20 | 一般／text-2 |

字體：英數 **Arimo**（= Arial 等寬替代），中文 **Noto Sans TC**；只用 400 與 700 兩個字重，不用斜體。

### 版面格線

| 區域 | 位置（px） |
|---|---|
| 導覽列 | y 0–60；分頁每格 230 × 60、間距 6；品牌方塊 40 × 40 在 x 1452、y 10；作品名 x 1503；頁碼格 72 × 60 貼右緣 |
| 頁標題 | x 65、top 80、寬 1790、單行 |
| 頁副標 | x 65、top 162 |
| 內容區 `.body` | x 64、top 244、1792 × 756（底到 y 1000） |
| 來源列 | x 65、top 1021、單行 |
| 常用欄寬 | 2 欄 877／3 欄 572（間距 38）／4 欄 420／5 欄 333（間距 31）；不等寬用 2:1 或 3:2 |

---

## 3. CSS（整段貼進 `<style>`，不改數值）

```css
/* ===== Crimson Card Deck — canonical CSS (1920×1080) ===== */
:root{
  --primary:#C8102E; --primary-dark:#8E0E1C;
  --tint:#FBEDEE; --tint-strong:#F6DADC; --border:#F2C4CB; --line:#E7D3D6;
  --bar-soft:#F4C9CC; --tab-text:#8A5A60;
  --text:#222222; --text-2:#5F5F5F; --positive:#1A8A4A;
  --font:"Arimo","Arial","Helvetica Neue","Noto Sans TC","Noto Sans CJK TC","PingFang TC","Microsoft JhengHei",sans-serif;
}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#ddd;font-family:var(--font);color:var(--text);-webkit-font-smoothing:antialiased}
.slide{position:relative;width:1920px;height:1080px;overflow:hidden;
  background:linear-gradient(90deg,#FFFFFF 0%,#FBEDEF 100%);margin:0 auto 24px}
/* ---------- chrome ---------- */
.nav{position:absolute;left:0;top:0;width:1920px;height:60px}
.tabs{position:absolute;left:0;top:0;display:flex;gap:6px}
.tab{width:230px;height:60px;background:var(--tint-strong);color:var(--tab-text);
  font-size:26px;font-weight:700;display:flex;align-items:center;justify-content:center;letter-spacing:.5px}
.tab.on{background:var(--primary);color:#fff}
.brand{position:absolute;left:1452px;top:10px;height:40px;display:flex;align-items:center;gap:11px}
.brand b{width:40px;height:40px;background:var(--primary);color:#fff;font-size:22px;font-weight:700;
  display:flex;align-items:center;justify-content:center}
.brand span{font-size:23px;font-weight:700;color:var(--text-2)}
.pno{position:absolute;right:0;top:0;width:72px;height:60px;background:var(--tint-strong);color:var(--primary);
  font-size:28px;font-weight:700;display:flex;align-items:center;justify-content:center}
.title{position:absolute;left:65px;top:80px;width:1790px;font-size:52px;line-height:85px;font-weight:700;
  color:var(--text);white-space:nowrap;letter-spacing:.5px}
.sub{position:absolute;left:65px;top:162px;width:1790px;font-size:28px;line-height:50px;font-weight:700;color:var(--text-2)}
.body{position:absolute;left:64px;top:244px;width:1792px;height:756px}
.src{position:absolute;left:65px;top:1021px;width:1757px;font-size:20px;line-height:45px;color:var(--text-2);
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* ---------- layout helpers ---------- */
.row{display:flex;gap:38px}.col{display:flex;flex-direction:column;gap:20px}
.abs{position:absolute!important}
/* ---------- card ---------- */
.card{background:#fff;border:2px solid var(--border);border-radius:14px;padding:30px 36px;position:relative}
.card.tint{background:var(--tint)}
.card.hl{border:3px solid var(--primary);background:var(--tint)}
.card.flat{background:var(--tint);border:none}
/* ---------- labels ---------- */
.tag{display:inline-flex;align-items:center;justify-content:center;height:46px;padding:0 24px;background:var(--primary-dark);
  color:#fff;font-size:24px;font-weight:700;border-radius:3px;white-space:nowrap}
.tag.pri{background:var(--primary)}
.cap{display:flex;align-items:center;justify-content:center;height:56px;border-radius:28px;background:var(--primary);
  color:#fff;font-size:28px;font-weight:700;white-space:nowrap;padding:0 40px}
.cap.dark{background:var(--primary-dark)}
.chip{display:inline-flex;align-items:center;gap:12px;height:68px;padding:0 26px 0 8px;background:#fff;
  border:2px solid var(--border);border-radius:34px;font-size:23px;font-weight:700}
.hd{font-size:30px;font-weight:700;color:var(--primary-dark);line-height:1.3}
.hd.lg{font-size:36px}.hd.k{color:var(--text)}
/* ---------- numbers & text ---------- */
.num{font-size:60px;font-weight:700;color:var(--primary);line-height:1.2;letter-spacing:.5px}
.num.xl{font-size:88px}.num.md{font-size:48px}.num.sm{font-size:40px}
.txt{font-size:29px;line-height:1.3;color:var(--text)}
.txt.sm{font-size:26px}.txt.xs{font-size:25px}
.mut{color:var(--text-2)}.red{color:var(--primary)}.dk{color:var(--primary-dark)}.b{font-weight:700}
.note{font-size:22px;line-height:1.35;color:var(--text-2)}
/* ---------- icons ---------- */
.ic{display:flex;align-items:center;justify-content:center;border-radius:50%;flex:none}
.ic.soft{width:115px;height:115px;background:var(--tint);color:var(--primary);font-size:58px}
.ic.soft.md{width:98px;height:98px;font-size:48px}
.ic.solid{width:96px;height:96px;background:var(--primary);color:#fff;font-size:46px}
.ic.solid.md{width:86px;height:86px;font-size:40px}.ic.solid.sm{width:72px;height:72px;font-size:36px}
.ic.solid.xs{width:52px;height:52px;font-size:26px}
.ic.white{width:86px;height:86px;background:#fff;color:var(--primary);font-size:40px}
.ic svg,.ic i{width:1em;height:1em;font-size:inherit;fill:currentColor;line-height:1;display:block;text-align:center}
.step{width:52px;height:52px;border-radius:50%;background:var(--primary);color:#fff;font-size:26px;font-weight:700;
  display:flex;align-items:center;justify-content:center;flex:none}
/* ---------- bands ---------- */
.band-soft{display:flex;align-items:center;gap:22px;height:108px;padding:0 30px;background:var(--tint);border-radius:10px;
  font-size:31px;color:var(--text)}
.band-soft .lead{color:var(--primary);font-weight:700}
.band-solid{display:flex;align-items:center;justify-content:center;height:60px;background:var(--primary);border-radius:8px;
  color:#fff;font-size:30px;font-weight:700}
.callout{display:flex;align-items:center;justify-content:center;text-align:center;min-height:112px;padding:14px 22px;
  background:var(--tint);border-radius:8px;font-size:26px;font-weight:700;color:var(--primary-dark);line-height:1.3}
/* ---------- arrows ---------- */
.arrow{width:100px;height:52px;flex:none;background:var(--primary);
  clip-path:polygon(0 30%,72% 30%,72% 0,100% 50%,72% 100%,72% 70%,0 70%)}
.arrow.sm{width:34px;height:36px}
/* ---------- table ---------- */
table.t{border-collapse:collapse;width:100%;font-size:25px;color:var(--text)}
.t th{background:var(--primary);color:#fff;font-weight:700;height:58px;padding:6px 8px;border:1px solid var(--line);text-align:center}
.t th:first-child{text-align:left}
.t td{height:58px;padding:6px 8px;border:1px solid var(--line);text-align:center;background:transparent}
.t td:first-child{text-align:left}
.t td.key,.t .key{color:var(--primary);font-weight:700}
.t td.hlcol{background:var(--tint);color:var(--primary);font-weight:700}
.t tr.total td{font-weight:700}
.t .mut{color:var(--text-2)}
.t.lg{font-size:28px}.t.lg th{height:72px}.t.lg td{height:92px}
/* ---------- list rows (label … value) ---------- */
.kv{display:flex;justify-content:space-between;align-items:center;gap:20px;min-height:136px;border-top:1.5px solid var(--border);font-size:25px;line-height:1.3}
.kv .v{color:var(--primary);font-weight:700;font-size:26px;white-space:nowrap}
.kv:last-child{border-bottom:none}
/* ---------- persona ---------- */
.avatar{width:104px;height:104px;border-radius:50%;background:var(--primary);overflow:hidden;flex:none}
.avatar img{width:100%;height:100%;object-fit:cover}
/* ---------- chart helpers ---------- */
.bars{display:flex;align-items:flex-end;gap:8px;height:300px;border-bottom:2px solid #ccc}
.bars i{display:block;flex:1;background:var(--bar-soft)}
.bars i.on{background:var(--primary)}
.thr{position:absolute;border-left:3px dashed #222}
.axis{display:flex;justify-content:space-between;font-size:20px;color:var(--text-2);margin-top:8px}
.ic.rose{width:75px;height:75px;background:var(--bar-soft);color:var(--primary);font-size:37px}
.pill{display:inline-flex;align-items:center;justify-content:center;height:40px;padding:0 18px;border-radius:20px;font-size:21px;font-weight:700;white-space:nowrap;background:var(--primary);color:#fff}
.pill.ol{background:#fff;color:var(--primary);border:2px solid var(--primary)} .pill.gray{background:#fff;color:var(--text-2);border:2px dashed var(--text-2)}
.pill.soft{height:49px;padding:0 22px;border-radius:25px;background:var(--tint);color:var(--primary)}
.shot{background:#fff;border:2px solid var(--border);border-radius:14px;padding:10px;overflow:hidden} .shot img{width:100%;height:100%;object-fit:cover;object-position:top left;border-radius:6px;display:block}
ul.dots{list-style:none;font-size:26px;line-height:1.75} ul.dots li::before{content:"•";margin-right:12px}
/* ---------- hero number / phone mock ---------- */
.hero-num{font-size:200px;font-weight:700;color:var(--primary);line-height:1;letter-spacing:-2px}
.phone{position:relative;width:320px;height:659px;background:#111;border-radius:48px;padding:12px;flex:none}
.phone::after{content:"";position:absolute;right:-5px;top:160px;width:5px;height:72px;background:#111;border-radius:0 3px 3px 0}
.phone .scr{position:relative;width:100%;height:100%;background:#fff;border-radius:38px;overflow:hidden}
.phone .island{position:absolute;left:50%;top:12px;transform:translateX(-50%);width:92px;height:26px;background:#111;border-radius:13px;z-index:2}
.fig{font-size:24px;font-weight:700;text-align:center;margin-top:14px;color:var(--text)}
```

---

## 4. 頁面骨架

每份簡報都從這個檔案開始。`<head>` 的字體與圖示連結保留；離線時改用本機安裝的 Arimo（或 Arial）與 Noto Sans TC，圖示改用內嵌 SVG（見第 7 節）。

```html
<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Arimo:wght@400;700&family=Noto+Sans+TC:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css">
<style>
/* ← 把第 3 節的 CSS 整段貼在這裡，不要改數值 */
</style>
</head>
<body>

<section class="slide">
  <div class="nav">
    <div class="tabs">
      <div class="tab">摘要</div><div class="tab on">問題</div><div class="tab">方案</div>
      <div class="tab">功能</div><div class="tab">商業模式</div><div class="tab">效益</div>
    </div>
    <div class="brand"><b>範</b><span>作品名 × 團隊名</span></div>
    <div class="pno">4</div>
  </div>
  <div class="title">頁標題：一句話講結論</div>
  <div class="sub">副標一句話：補充範圍、方法或前提</div>
  <div class="body">
    <!-- 內容區 1792×756。放第 6 節的版型；子元素用 class="abs" + left/top 絕對定位 -->
  </div>
  <div class="src">資料：來源 A（年份）；來源 B；標示「模擬」者為假設值</div>
</section>

</body>
</html>
```

**導覽列規則**
- 分頁文字 2–5 個字。章節數 n 不是 6 時，每格寬 =（1410 − 6 ×（n − 1））÷ n，改 `.tab{width:…}`。
- 目前章節加 `on`。品牌方塊放 1 個字或 1 個圖示；作品名不超過 14 個字。
- 封面、結尾頁沒有導覽列。

**標題規則**：標題寫成一句結論，單行，最多約 30 個全形字；副標也一行。來源列放資料出處與「模擬／假設」標註；沒有就留空字串，元素保留。

---

## 5. 元件速查（都在第 3 節 CSS 裡）

| class | 長相 | 什麼時候用 |
|---|---|---|
| `.card` | 白底、2 px 粉框、圓角 14、內距 30/36 | 所有內容區塊 |
| `.card.tint` | 同上，tint 底 | 交錯排列、右側「方案」欄 |
| `.card.hl` | 3 px primary 框＋tint 底 | 一頁最多一張：結論、推薦選項 |
| `.card.flat` | tint 底、無框 | 卡片內或角落的補充說明 |
| `.tag` / `.tag.pri` | 高 46、primary-dark（或 primary）底白字、圓角 3 | 卡片左上的編號或類別 |
| `.cap` / `.cap.dark` | 高 56、全圓角膠囊、28 px 白字 | 為一組內容命名；左右對照時左 dark 右 primary |
| `.chip` | 白底粉框膠囊，左側 52 px 實心圓圖示 | 封面特色列 |
| `.pill` / `.ol` / `.gray` / `.soft` | 小膠囊：實心／外框／虛線灰／淺底 | 資料來源類型、輸出標籤 |
| `.hd` | 30 px 粗 primary-dark | 卡片小標（`.k` 改黑色、`.lg` 36 px） |
| `.num` | 60 px 粗 primary | 大數字（`.xl` 88、`.md` 48、`.sm` 40） |
| `.txt` / `.note` | 29 px 內文／22 px 灰色註解 | 說明文字（`.sm` `.xs` 縮小一級） |
| `.ic.soft` | 115 px tint 圓＋58 px primary 圖示 | 卡片內的主題圖示 |
| `.ic.solid` | 96 px primary 圓＋白色圖示（`.md` 86、`.sm` 72、`.xs` 52） | 優勢格、訊息帶、封面膠囊 |
| `.ic.white` / `.ic.rose` | 白圓 primary 圖示／bar-soft 圓 | 目錄色塊上／底部註記 |
| `.step` | 52 px primary 圓、白色數字 | 步驟清單 |
| `.band-soft` | 高 108、tint 底，左側 72 px 實心圓 | 內容區底部的一句結論（淺） |
| `.band-solid` | 高 60–80、primary 底白字置中 | 內容區底部的一句結論（實）。一頁只放一條訊息帶 |
| `.callout` | tint 底、粗體 primary-dark 置中 | 大數字卡底部的結論 |
| `.arrow` / `.arrow.sm` | primary 實心箭頭 | 對照、流程之間 |
| `table.t` / `.t.lg` | primary 表頭、透明內容、1 px 格線 | 數據表／比較表；`.key` 主色粗體、`.hlcol` 我方欄、`.mut` 對手欄 |
| `.kv` | 上方 1.5 px 粉線，左說明右數值 | 卡片內的「項目…數值」列 |
| `.avatar` | 104 px 圓形頭像，primary 底 | 角色卡 |
| `.bars` `.thr` `.axis` | 簡易長條圖、虛線門檻、軸標籤 | 分布、排名 |
| `.shot` | 白底粉框圓角，內放截圖 | 產品畫面截圖 |
| `.abs` | 絕對定位 | `.body` 內需要精確座標的元素 |

---

## 6. 版型（貼進 `.body`；座標都相對於 `.body` 左上角）

| 編號 | 版型 | 適合的頁 |
|---|---|---|
| 01 | 封面 | 第一頁 |
| 02 | 目錄 | 章節總覽 |
| 03 | 三張大數字卡＋淺色訊息帶 | 痛點、市場、成效 |
| 04 | 左現況 → 右延伸 對照 | 既有做法 vs. 新做法、需求 vs. 功能 |
| 05 | 左表格＋步驟／右指標卡 | 驗證、方法說明 |
| 06 | 三步流程＋圖表＋指標 | 判斷邏輯、門檻設定 |
| 07 | 三方價值卡＋實色訊息帶 | 各角色的好處、方案比較 |
| 08 | 大比較表 | 與現有做法或對手比較 |
| 09 | 3 × 2 優勢格 | 優勢、特色總覽 |
| 10 | 兩張人物卡 | 目標使用者、情境 |
| 11 | 左截圖＋右三項功能 | 產品功能頁 |
| 12 | 資料 → 元件 → 產出 架構圖 | 技術架構、流程總覽 |
| 13 | 結尾 | 最後一頁 |
| 14 | 環形循環圖 | 每日／週期性的核心機制 |
| 15 | 時間軸＋畫面卡 | 使用者旅程、時間演進 |
| 16 | 主視覺數字 | 一個數字撐起整頁 |
| 17 | 手機模擬畫面＋說明 | 產品操作、Demo |

版型是同一套視覺語言的示範，依第 1.3 節選用。版型能表達內容就照抄結構與座標；不能時照本節最後「自創版面」的原則，用第 5 節的元件、第 2 節的格線與間距（卡片間距 20–38、元件與卡緣至少 22）組合。全篇同一版型最多兩次（封面、目錄、結尾除外）。

### 01 封面（整頁，取代骨架的 section）
右半部放資料線稿（第 7 節 `lineart.py`），沒有資料就換一張和主題相關的去背照片，或留白。品牌字＋產品名方塊合計不超過約 1000 px 寬；特色膠囊 3–4 個，每個 3–6 字。

```html
<section class="slide">
  <div class="abs" style="left:101px;top:85px;width:1181px;font-size:28px;font-weight:700;color:var(--text-2);line-height:34px">場合名稱｜這份簡報要回答的問題，一行</div>
  <div class="abs" style="left:101px;top:213px;display:flex;align-items:center;gap:16px">
    <span style="font-size:132px;font-weight:700;line-height:212px">BRAND</span>
    <span style="background:var(--primary);color:#fff;font-size:112px;font-weight:700;line-height:147px;padding:0 56px">產品名</span>
  </div>
  <div class="abs" style="left:101px;top:418px;font-size:60px;font-weight:700;line-height:99px">一句話定位：給誰的什麼</div>
  <div class="abs" style="left:101px;top:540px;font-size:34px;font-weight:700;color:var(--primary);line-height:61px">一句標語，八到十二個字</div>
  <div class="abs" style="left:101px;top:632px;display:flex;gap:12px">
    <span class="chip"><span class="ic solid xs"><i class="fa-solid fa-scale-balanced"></i></span>特色一四字</span>
    <span class="chip"><span class="ic solid xs"><i class="fa-solid fa-hand-holding-dollar"></i></span>特色二五個字</span>
    <span class="chip"><span class="ic solid xs"><i class="fa-solid fa-robot"></i></span>特色三五個字</span>
    <span class="chip"><span class="ic solid xs"><i class="fa-solid fa-microphone"></i></span>特色四五個字</span>
  </div>
  <div class="abs" style="left:101px;top:906px;font-size:36px;font-weight:700;line-height:66px">提案團隊｜團隊名稱或標誌圖</div>
  <!-- 右半部資料線稿：x 1188、y -22、842×1123 的 SVG 或透明 PNG -->
  <svg class="abs" style="left:1188px;top:-22px" width="842" height="1123" viewBox="0 0 842 1123"><!-- 線稿 --></svg>
  <div class="abs" style="left:1325px;top:1018px;width:562px;font-size:20px;line-height:45px;color:var(--text-2);text-align:right">線稿資料來源（筆數）</div>
</section>
```

### 02 目錄
骨架改兩處：拿掉 `.sub`，`.title` 加 `style="top:121px"`，`.body` 加 `style="top:265px"`。卡片 3–6 張，寬 =（1792 − 31 ×（n − 1））÷ n；第一張色塊 primary，其他 primary-dark。

```html
<div class="row" style="gap:31px">
  <div class="card" style="width:333px;height:664px;padding:0;overflow:hidden">
    <div style="height:180px;background:var(--primary);display:flex;justify-content:space-between;align-items:flex-start;padding:14px 28px 0">
      <span style="font-size:80px;font-weight:700;color:#fff;line-height:110px">01</span>
      <span class="ic white" style="margin-top:22px"><i class="fa-solid fa-users"></i></span>
    </div>
    <div style="padding:34px 28px 0">
      <div style="font-size:38px;font-weight:700;line-height:74px">章節名稱</div>
      <div class="txt mut" style="margin-top:12px">一到三行說明這一章回答什麼問題</div>
    </div>
    <div class="b red" style="position:absolute;left:28px;bottom:28px;font-size:26px">p.3–6</div>
  </div>
  <div class="card" style="width:333px;height:664px;padding:0;overflow:hidden">
    <div style="height:180px;background:var(--primary-dark);display:flex;justify-content:space-between;align-items:flex-start;padding:14px 28px 0">
      <span style="font-size:80px;font-weight:700;color:#fff;line-height:110px">02</span>
      <span class="ic white" style="margin-top:22px"><i class="fa-solid fa-lightbulb"></i></span>
    </div>
    <div style="padding:34px 28px 0">
      <div style="font-size:38px;font-weight:700;line-height:74px">章節名稱</div>
      <div class="txt mut" style="margin-top:12px">一到三行說明這一章回答什麼問題</div>
    </div>
    <div class="b red" style="position:absolute;left:28px;bottom:28px;font-size:26px">p.7–16</div>
  </div>
  <div class="card" style="width:333px;height:664px;padding:0;overflow:hidden">
    <div style="height:180px;background:var(--primary-dark);display:flex;justify-content:space-between;align-items:flex-start;padding:14px 28px 0">
      <span style="font-size:80px;font-weight:700;color:#fff;line-height:110px">03</span>
      <span class="ic white" style="margin-top:22px"><i class="fa-solid fa-cubes"></i></span>
    </div>
    <div style="padding:34px 28px 0">
      <div style="font-size:38px;font-weight:700;line-height:74px">章節名稱</div>
      <div class="txt mut" style="margin-top:12px">一到三行說明這一章回答什麼問題</div>
    </div>
    <div class="b red" style="position:absolute;left:28px;bottom:28px;font-size:26px">p.17–22</div>
  </div>
  <div class="card" style="width:333px;height:664px;padding:0;overflow:hidden">
    <div style="height:180px;background:var(--primary-dark);display:flex;justify-content:space-between;align-items:flex-start;padding:14px 28px 0">
      <span style="font-size:80px;font-weight:700;color:#fff;line-height:110px">04</span>
      <span class="ic white" style="margin-top:22px"><i class="fa-solid fa-coins"></i></span>
    </div>
    <div style="padding:34px 28px 0">
      <div style="font-size:38px;font-weight:700;line-height:74px">章節名稱</div>
      <div class="txt mut" style="margin-top:12px">一到三行說明這一章回答什麼問題</div>
    </div>
    <div class="b red" style="position:absolute;left:28px;bottom:28px;font-size:26px">p.23–25</div>
  </div>
  <div class="card" style="width:333px;height:664px;padding:0;overflow:hidden">
    <div style="height:180px;background:var(--primary-dark);display:flex;justify-content:space-between;align-items:flex-start;padding:14px 28px 0">
      <span style="font-size:80px;font-weight:700;color:#fff;line-height:110px">05</span>
      <span class="ic white" style="margin-top:22px"><i class="fa-solid fa-chart-line"></i></span>
    </div>
    <div style="padding:34px 28px 0">
      <div style="font-size:38px;font-weight:700;line-height:74px">章節名稱</div>
      <div class="txt mut" style="margin-top:12px">一到三行說明這一章回答什麼問題</div>
    </div>
    <div class="b red" style="position:absolute;left:28px;bottom:28px;font-size:26px">p.26–28</div>
  </div>
</div>
```

### 03 三張大數字卡＋淺色訊息帶
數字最多 7 個字元，單位用 40 px 跟在後面。結論框一到兩行。只有兩張卡時寬改 877。

```html
<div class="row">
  <div class="card" style="width:572px;height:614px">
    <div style="display:flex;align-items:center;gap:15px"><span class="tag">重點 1</span><span class="hd">卡片小標一句話</span></div>
    <div style="display:flex;align-items:center;gap:22px;margin-top:44px;padding-left:26px">
      <span class="ic soft"><i class="fa-solid fa-chart-line"></i></span><span class="num">NT$80<span style="font-size:40px">萬</span></span>
    </div>
    <div class="txt" style="margin-top:40px">兩行以內說明這個數字代表什麼、跟什麼比</div>
    <div class="callout" style="position:absolute;left:36px;right:36px;bottom:24px">一句結論，必要時手動換行</div>
  </div>
  <div class="card" style="width:572px;height:614px">
    <div style="display:flex;align-items:center;gap:15px"><span class="tag">重點 2</span><span class="hd">卡片小標一句話</span></div>
    <div style="display:flex;align-items:center;gap:22px;margin-top:44px;padding-left:26px">
      <span class="ic soft"><i class="fa-solid fa-user-clock"></i></span><span class="num">+25<span style="font-size:40px">%</span></span>
    </div>
    <div class="txt" style="margin-top:40px">兩行以內說明這個數字代表什麼、跟什麼比</div>
    <div class="callout" style="position:absolute;left:36px;right:36px;bottom:24px">一句結論，必要時手動換行</div>
  </div>
  <div class="card" style="width:572px;height:614px">
    <div style="display:flex;align-items:center;gap:15px"><span class="tag">重點 3</span><span class="hd">卡片小標一句話</span></div>
    <div style="display:flex;align-items:center;gap:22px;margin-top:44px;padding-left:26px">
      <span class="ic soft"><i class="fa-solid fa-magnifying-glass"></i></span><span class="num">30<span style="font-size:40px">%</span></span>
    </div>
    <div class="txt" style="margin-top:40px">兩行以內說明這個數字代表什麼、跟什麼比</div>
    <div class="callout" style="position:absolute;left:36px;right:36px;bottom:24px">一句結論，必要時手動換行</div>
  </div>
</div>
<div class="band-soft abs" style="left:1px;top:642px;width:1790px">
  <span class="ic solid sm"><i class="fa-solid fa-arrow-right"></i></span>
  <span><span class="lead">結論：</span>把三張卡收斂成一句話</span>
</div>
```

### 04 左現況 → 右延伸
最多 4 列，第 n 列 top = 72 +（n − 1）× 155；圖示 top = 列 top + 20，箭頭 top = 列 top + 43。3 列時訊息帶仍放 top 705。

```html
<div class="cap dark abs" style="left:130px;top:-7px;width:706px;height:58px">現有做法</div>
<div class="cap abs" style="left:980px;top:-7px;width:811px;height:58px">我們怎麼延伸</div>
<span class="ic soft md abs" style="left:8px;top:92px"><i class="fa-solid fa-chart-column"></i></span>
<div class="card abs" style="left:130px;top:72px;width:706px;height:138px;padding:18px 22px;display:flex;flex-direction:column;justify-content:center">
  <div class="hd k" style="font-size:27px">現有機制名稱 1</div>
  <div class="txt xs mut" style="line-height:1.15">一行補充說明</div>
</div>
<div class="arrow abs" style="left:858px;top:115px"></div>
<div class="card tint abs" style="left:979px;top:72px;width:812px;height:138px;padding:18px 22px;display:flex;align-items:center">
  <div class="txt" style="font-size:27px;line-height:1.25">對應的延伸做法，最多兩行</div>
</div>
<span class="ic soft md abs" style="left:8px;top:247px"><i class="fa-solid fa-route"></i></span>
<div class="card abs" style="left:130px;top:227px;width:706px;height:138px;padding:18px 22px;display:flex;flex-direction:column;justify-content:center">
  <div class="hd k" style="font-size:27px">現有機制名稱 2</div>
  <div class="txt xs mut" style="line-height:1.15">一行補充說明</div>
</div>
<div class="arrow abs" style="left:858px;top:270px"></div>
<div class="card tint abs" style="left:979px;top:227px;width:812px;height:138px;padding:18px 22px;display:flex;align-items:center">
  <div class="txt" style="font-size:27px;line-height:1.25">對應的延伸做法，最多兩行</div>
</div>
<span class="ic soft md abs" style="left:8px;top:402px"><i class="fa-solid fa-user-gear"></i></span>
<div class="card abs" style="left:130px;top:382px;width:706px;height:138px;padding:18px 22px;display:flex;flex-direction:column;justify-content:center">
  <div class="hd k" style="font-size:27px">現有機制名稱 3</div>
  <div class="txt xs mut" style="line-height:1.15">一行補充說明</div>
</div>
<div class="arrow abs" style="left:858px;top:425px"></div>
<div class="card tint abs" style="left:979px;top:382px;width:812px;height:138px;padding:18px 22px;display:flex;align-items:center">
  <div class="txt" style="font-size:27px;line-height:1.25">對應的延伸做法，最多兩行</div>
</div>
<span class="ic soft md abs" style="left:8px;top:557px"><i class="fa-solid fa-comments"></i></span>
<div class="card abs" style="left:130px;top:537px;width:706px;height:138px;padding:18px 22px;display:flex;flex-direction:column;justify-content:center">
  <div class="hd k" style="font-size:27px">現有機制名稱 4</div>
  <div class="txt xs mut" style="line-height:1.15">一行補充說明</div>
</div>
<div class="arrow abs" style="left:858px;top:580px"></div>
<div class="card tint abs" style="left:979px;top:537px;width:812px;height:138px;padding:18px 22px;display:flex;align-items:center">
  <div class="txt" style="font-size:27px;line-height:1.25">對應的延伸做法，最多兩行</div>
</div>
<div class="band-solid abs" style="left:1px;top:705px;width:1790px;height:62px">一句總結兩邊的分工</div>
```

### 05 左表格＋步驟／右指標卡
表格 3–5 列、2–4 欄；結論句一行講出表格的重點。

```html
<div class="abs" style="left:30px;top:0;font-size:40px;font-weight:700;color:var(--primary)">一句話講出表格的結論。</div>
<table class="t abs" style="left:8px;top:74px;width:994px">
  <tr><th style="width:248px"></th><th>選項 A</th><th>選項 B</th></tr>
  <tr><td class="b">指標一</td><td>12.0</td><td>11.4</td></tr>
  <tr><td class="b">指標二</td><td>15.0</td><td>12.6</td></tr>
  <tr><td class="b">結果</td><td class="b" style="color:var(--positive)">低 5.0%</td><td class="key">高 16.0%</td></tr>
</table>
<div class="note abs" style="left:8px;top:320px;width:994px;text-align:center">表格註解一行</div>
<div class="card abs" style="left:0;top:380px;width:1048px;height:372px;padding:22px 28px">
  <div class="cap" style="width:288px;height:55px">怎麼算</div>
  <div style="display:flex;align-items:center;gap:14px;margin-top:26px"><span class="step">1</span><span class="txt sm"><b class="red">步驟名稱：</b>一行說明</span></div>
  <div style="display:flex;align-items:center;gap:14px;margin-top:30px"><span class="step">2</span><span class="txt sm"><b class="red">步驟名稱：</b>一行說明</span></div>
  <div style="display:flex;align-items:center;gap:14px;margin-top:30px"><span class="step">3</span><span class="txt sm"><b class="red">步驟名稱：</b>一行說明</span></div>
</div>
<div class="cap dark abs" style="left:1088px;top:31px;width:288px;height:55px">準不準</div>
<div class="card abs" style="left:1088px;top:110px;width:704px;height:280px">
  <div class="hd" style="font-size:32px">指標名稱</div><div class="num md" style="margin-top:6px">80%</div>
  <div class="txt xs" style="margin-top:10px">兩行說明這個數字的意思</div>
</div>
<div class="card abs" style="left:1088px;top:430px;width:704px;height:280px">
  <div class="hd" style="font-size:32px">指標名稱</div><div class="num md" style="margin-top:6px">70%</div>
  <div class="txt xs" style="margin-top:10px">兩行說明這個數字的意思</div>
</div>
```

### 06 三步流程＋圖表＋指標
長條高度用百分比；門檻線 `.thr` 的 `left` 對準門檻所在的長條。最後一步用 `card hl`＋`tag pri`，底色維持白色。

```html
<div class="card abs" style="left:0;top:0;width:556px;height:226px;padding:24px 24px">
  <div style="display:flex;justify-content:space-between;align-items:center"><span class="tag" style="height:44px;border-radius:6px">① 現象</span><span class="num" style="font-size:58px">10%</span></div>
  <div class="txt xs" style="margin-top:22px">兩行說明這一步</div>
</div>
<div class="arrow sm abs" style="left:565px;top:94px"></div>
<div class="card abs" style="left:620px;top:0;width:556px;height:226px;padding:24px 24px">
  <div style="display:flex;justify-content:space-between;align-items:center"><span class="tag" style="height:44px;border-radius:6px">② 處理</span><span class="num" style="font-size:58px">2%</span></div>
  <div class="txt xs" style="margin-top:22px">兩行說明這一步</div>
</div>
<div class="arrow sm abs" style="left:1185px;top:94px"></div>
<div class="card hl abs" style="left:1236px;top:0;width:556px;height:226px;padding:24px 24px;background:#fff">
  <div style="display:flex;justify-content:space-between;align-items:center"><span class="tag pri" style="height:44px;border-radius:6px">③ 結論</span><span class="num" style="font-size:58px">4%</span></div>
  <div class="txt xs" style="margin-top:22px">兩行說明這一步</div>
</div>
<div class="card abs" style="left:0;top:256px;width:1052px;height:500px;padding:24px 28px">
  <div class="hd k" style="font-size:27px">圖表標題：這張圖要看什麼</div>
  <div style="position:relative;margin:70px 20px 0">
    <div class="bars"><i style="height:4%"></i><i style="height:10%"></i><i style="height:22%"></i><i style="height:40%"></i><i style="height:62%"></i><i style="height:85%"></i><i style="height:100%"></i><i style="height:100%"></i><i style="height:85%"></i><i style="height:62%"></i><i class="on" style="height:40%"></i><i class="on" style="height:22%"></i><i class="on" style="height:10%"></i><i class="on" style="height:4%"></i></div>
    <div class="thr" style="left:69.5%;top:-30px;height:330px"></div>
    <div class="abs" style="left:2%;top:-30px"><div style="font-size:30px;font-weight:700">85%</div><div class="note">門檻以下</div></div>
    <div class="abs" style="left:71%;top:-30px"><div style="font-size:30px;font-weight:700">15%</div><div class="note">超過門檻</div></div>
    <div class="axis"><span>−8%</span><span>−4%</span><span>0%</span><span>+4%</span><span>+8%</span></div>
  </div>
</div>
<div class="card abs" style="left:1084px;top:256px;width:708px;height:350px;padding:24px 28px">
  <div class="hd k" style="font-size:27px">取捨</div>
  <div style="display:flex;align-items:center;gap:40px;margin-top:40px"><span class="num sm">約 15%</span><span class="txt xs">兩行說明</span></div>
  <div style="border-top:1.5px solid var(--border);margin:30px 0"></div>
  <div style="display:flex;align-items:center;gap:40px"><span class="num sm">NT$60</span><span class="txt xs">兩行說明</span></div>
</div>
<div class="card flat abs" style="left:1084px;top:630px;width:708px;height:126px;padding:16px 22px">
  <div class="txt xs"><b class="red">可調整：</b>一到兩行補充說明</div>
</div>
```

### 07 三方價值卡＋實色訊息帶
`.body` 改 `style="top:236px"`。每張卡最多 2 列 `.kv`；中間（或推薦的）一張用 `card hl`。

```html
<div class="row" style="gap:20px">
  <div class="card" style="width:584px;height:660px;padding:24px 36px">
    <div style="display:flex;align-items:center;gap:20px"><span class="avatar"><!-- <img src="頭像.jpg"> --></span><span class="hd" style="font-size:34px">角色 A</span></div>
    <div class="num xl" style="margin-top:14px;line-height:120px">+NT$1,200</div>
    <div class="txt sm mut b">一行說明這個數字</div>
    <div style="margin-top:44px">
      <div class="kv"><span>項目一的說明，最多兩行</span><span class="v">≈1,000</span></div>
      <div class="kv"><span>項目二的說明，最多兩行</span><span class="v">+2,000</span></div>
    </div>
  </div>
  <div class="card hl" style="width:584px;height:660px;padding:24px 36px">
    <div style="display:flex;align-items:center;gap:20px"><span class="avatar"><!-- <img src="頭像.jpg"> --></span><span class="hd" style="font-size:34px">角色 B</span></div>
    <div class="num xl" style="margin-top:14px;line-height:120px">+NT$3,400</div>
    <div class="txt sm mut b">一行說明這個數字</div>
    <div style="margin-top:44px">
      <div class="kv"><span>項目一的說明，最多兩行</span><span class="v">≈1,000</span></div>
      <div class="kv"><span>項目二的說明，最多兩行</span><span class="v">+2,000</span></div>
    </div>
  </div>
  <div class="card" style="width:584px;height:660px;padding:24px 36px">
    <div style="display:flex;align-items:center;gap:20px"><span class="avatar"><!-- <img src="頭像.jpg"> --></span><span class="hd" style="font-size:34px">角色 C</span></div>
    <div class="num xl" style="margin-top:14px;line-height:120px">+NT$250</div>
    <div class="txt sm mut b">一行說明這個數字</div>
    <div style="margin-top:44px">
      <div class="kv"><span>項目一的說明，最多兩行</span><span class="v">≈1,000</span></div>
      <div class="kv"><span>項目二的說明，最多兩行</span><span class="v">+2,000</span></div>
    </div>
  </div>
</div>
<div class="band-solid abs" style="left:1px;top:682px;width:1790px;height:80px;font-size:32px">一句話說明三方為什麼都划算</div>
```

### 08 大比較表
最多 6 列、4 欄；我方欄放最後一欄並用 `hlcol`，對手欄用 `mut`。每格一句話。

```html
<table class="t lg" style="width:1785px">
  <colgroup><col style="width:329px"><col style="width:446px"><col style="width:446px"><col style="width:564px"></colgroup>
  <tr><th></th><th>常見做法 A</th><th>常見做法 B</th><th>我們的方案</th></tr>
  <tr style="height:106px"><td class="b">比較面向一</td><td class="mut" style="font-size:26px">對手的做法</td><td class="mut" style="font-size:26px">對手的做法</td><td class="hlcol" style="font-size:27px">我們的做法，一句話</td></tr>
  <tr style="height:106px"><td class="b">比較面向二</td><td class="mut" style="font-size:26px">無</td><td class="mut" style="font-size:26px">對手的做法</td><td class="hlcol" style="font-size:27px">我們的做法，一句話</td></tr>
  <tr style="height:106px"><td class="b">比較面向三</td><td class="mut" style="font-size:26px">對手的做法</td><td class="mut" style="font-size:26px">對手的做法</td><td class="hlcol" style="font-size:27px">我們的做法，一句話</td></tr>
  <tr style="height:106px"><td class="b">比較面向四</td><td class="mut" style="font-size:26px">對手的做法</td><td class="mut" style="font-size:26px">對手的做法</td><td class="hlcol" style="font-size:27px">我們的做法，一句話</td></tr>
  <tr style="height:106px"><td class="b">比較面向五</td><td class="mut" style="font-size:26px">無</td><td class="mut" style="font-size:26px">對手的做法</td><td class="hlcol" style="font-size:27px">我們的做法，一句話</td></tr>
  <tr style="height:106px"><td class="b">比較面向六</td><td class="mut" style="font-size:26px">對手的做法</td><td class="mut" style="font-size:26px">對手的做法</td><td class="hlcol" style="font-size:27px">我們的做法，一句話</td></tr>
</table>
```

### 09 3 × 2 優勢格
第 2、4、6 張加 `tint`，形成棋盤交錯。小標最多 6 字，說明兩行。

```html
<div style="display:grid;grid-template-columns:repeat(3,578px);gap:28px 29px">
  <div class="card" style="height:358px;padding:58px 44px 0;text-align:center">
    <div style="display:flex;align-items:center;justify-content:center;gap:42px">
      <span class="ic solid" style="width:114px;height:114px;font-size:54px"><i class="fa-solid fa-scale-balanced"></i></span>
      <span class="hd" style="font-size:36px">優勢名稱</span>
    </div>
    <div class="txt" style="margin-top:34px;font-size:27px">兩行說明，附一個數字佐證</div>
  </div>
  <div class="card tint" style="height:358px;padding:58px 44px 0;text-align:center">
    <div style="display:flex;align-items:center;justify-content:center;gap:42px">
      <span class="ic solid" style="width:114px;height:114px;font-size:54px"><i class="fa-solid fa-user-group"></i></span>
      <span class="hd" style="font-size:36px">優勢名稱</span>
    </div>
    <div class="txt" style="margin-top:34px;font-size:27px">兩行說明，附一個數字佐證</div>
  </div>
  <div class="card" style="height:358px;padding:58px 44px 0;text-align:center">
    <div style="display:flex;align-items:center;justify-content:center;gap:42px">
      <span class="ic solid" style="width:114px;height:114px;font-size:54px"><i class="fa-solid fa-clock"></i></span>
      <span class="hd" style="font-size:36px">優勢名稱</span>
    </div>
    <div class="txt" style="margin-top:34px;font-size:27px">兩行說明，附一個數字佐證</div>
  </div>
  <div class="card tint" style="height:358px;padding:58px 44px 0;text-align:center">
    <div style="display:flex;align-items:center;justify-content:center;gap:42px">
      <span class="ic solid" style="width:114px;height:114px;font-size:54px"><i class="fa-solid fa-piggy-bank"></i></span>
      <span class="hd" style="font-size:36px">優勢名稱</span>
    </div>
    <div class="txt" style="margin-top:34px;font-size:27px">兩行說明，附一個數字佐證</div>
  </div>
  <div class="card" style="height:358px;padding:58px 44px 0;text-align:center">
    <div style="display:flex;align-items:center;justify-content:center;gap:42px">
      <span class="ic solid" style="width:114px;height:114px;font-size:54px"><i class="fa-solid fa-microphone"></i></span>
      <span class="hd" style="font-size:36px">優勢名稱</span>
    </div>
    <div class="txt" style="margin-top:34px;font-size:27px">兩行說明，附一個數字佐證</div>
  </div>
  <div class="card tint" style="height:358px;padding:58px 44px 0;text-align:center">
    <div style="display:flex;align-items:center;justify-content:center;gap:42px">
      <span class="ic solid" style="width:114px;height:114px;font-size:54px"><i class="fa-solid fa-bolt"></i></span>
      <span class="hd" style="font-size:36px">優勢名稱</span>
    </div>
    <div class="txt" style="margin-top:34px;font-size:27px">兩行說明，附一個數字佐證</div>
  </div>
</div>
```

### 10 兩張人物卡
照片用去背半身照（`<img>` 放在 300 × 420 的區塊內，`object-fit:contain`）；沒有照片就用 `.avatar` 放大到 200 px。

```html
<div class="card abs" style="left:0;top:0;width:876px;height:756px;padding:24px 36px">
  <div class="cap" style="width:460px;height:56px;justify-content:center">目標使用者 1｜角色</div>
  <div style="display:flex;gap:30px;margin-top:20px">
    <div style="width:300px;height:420px;flex:none"><!-- 去背半身照 <img> --></div>
    <div>
      <div style="font-size:48px;font-weight:700;margin-top:20px">人物名</div>
      <div class="txt xs mut">年齡・身分・一行背景</div>
      <div class="hd" style="font-size:28px;color:var(--primary);margin-top:30px">他要的</div>
      <ul class="txt sm" style="margin:10px 0 0 30px;line-height:1.55"><li>需求一</li><li>需求二</li><li>需求三</li></ul>
    </div>
  </div>
  <div class="card flat" style="position:absolute;left:36px;right:36px;bottom:22px;padding:18px 26px">
    <div class="hd" style="font-size:26px">觀察到的處境</div>
    <div class="txt sm b" style="margin-top:6px">處境一句話</div><div class="note">來源或補充一句</div>
  </div>
</div>
<div class="card abs" style="left:916px;top:0;width:876px;height:756px;padding:24px 36px">
  <div class="cap" style="width:460px;height:56px;justify-content:center">目標使用者 2｜角色</div>
  <div style="display:flex;gap:30px;margin-top:20px">
    <div style="width:300px;height:420px;flex:none"><!-- 去背半身照 <img> --></div>
    <div>
      <div style="font-size:48px;font-weight:700;margin-top:20px">人物名</div>
      <div class="txt xs mut">年齡・身分・一行背景</div>
      <div class="hd" style="font-size:28px;color:var(--primary);margin-top:30px">他要的</div>
      <ul class="txt sm" style="margin:10px 0 0 30px;line-height:1.55"><li>需求一</li><li>需求二</li><li>需求三</li></ul>
    </div>
  </div>
  <div class="card flat" style="position:absolute;left:36px;right:36px;bottom:22px;padding:18px 26px">
    <div class="hd" style="font-size:26px">觀察到的處境</div>
    <div class="txt sm b" style="margin-top:6px">處境一句話</div><div class="note">來源或補充一句</div>
  </div>
</div>
```

### 11 左截圖＋右三項功能
截圖用實際畫面或模擬畫面，左上對齊裁切；第一項（目前介紹的）卡片用 `tint`。

```html
<div class="shot abs" style="left:-7px;top:-19px;width:1291px;height:781px">
  <!-- <img src="畫面截圖.png"> 截圖或模擬畫面，左上對齊裁切 -->
  <div style="width:100%;height:100%;background:#F4F5F7;border-radius:6px"></div>
</div>
<div class="card tint abs" style="left:1296px;top:-7px;width:496px;height:215px;padding:24px 22px 0 25px">
  <div style="display:flex;align-items:center;gap:17px"><span class="step" style="width:60px;height:60px;font-size:30px">1</span><span class="hd" style="font-size:31px">功能名稱</span></div>
  <div class="txt" style="font-size:23px;margin-top:20px;line-height:1.3">兩到三行說明這個功能做什麼、誰負責判斷、輸出什麼</div>
</div>
<div class="card abs" style="left:1296px;top:264px;width:496px;height:215px;padding:24px 22px 0 25px">
  <div style="display:flex;align-items:center;gap:17px"><span class="step" style="width:60px;height:60px;font-size:30px">2</span><span class="hd" style="font-size:31px">功能名稱</span></div>
  <div class="txt" style="font-size:23px;margin-top:20px;line-height:1.3">兩到三行說明這個功能做什麼、誰負責判斷、輸出什麼</div>
</div>
<div class="card abs" style="left:1296px;top:535px;width:496px;height:215px;padding:24px 22px 0 25px">
  <div style="display:flex;align-items:center;gap:17px"><span class="step" style="width:60px;height:60px;font-size:30px">3</span><span class="hd" style="font-size:31px">功能名稱</span></div>
  <div class="txt" style="font-size:23px;margin-top:20px;line-height:1.3">兩到三行說明這個功能做什麼、誰負責判斷、輸出什麼</div>
</div>
```

### 12 資料 → 元件 → 產出
中間元件 2–4 張，每張 top 間隔 158；只有 3 張時改間隔 210。底部三格註記可刪成兩格（寬改 882）。

```html
<div class="card abs" style="left:0;top:-7px;width:391px;height:621px;padding:0">
  <div class="cap dark abs" style="left:28px;top:20px;width:331px;height:55px">資料來源</div>
  <div class="abs" style="left:26px;top:118px;width:336px">
    <span class="pill">主要資料來源</span>
    <div class="txt" style="font-size:22px;margin-top:14px;line-height:1.3">欄位：欄位一、欄位二、欄位三、欄位四</div>
    <span class="pill ol" style="margin-top:34px">既有 API</span>
    <div class="txt" style="font-size:22px;margin-top:14px;line-height:1.3">帳號與權限<br>既有評分或紀錄</div>
    <span class="pill gray" style="margin-top:34px">外部資料</span>
    <div class="txt" style="font-size:22px;margin-top:14px;line-height:1.3">外部資料一（來源）<br>外部資料二（來源）</div>
  </div>
</div>
<div class="arrow abs" style="left:404px;top:267px;width:65px;height:65px"></div>
<div class="card abs" style="left:482px;top:-8px;width:866px;height:144px;border:2.5px solid var(--primary);padding:0">
  <span class="ic solid abs" style="left:21px;top:24px;width:92px;height:92px;font-size:46px"><i class="fa-solid fa-calculator"></i></span>
  <div class="hd abs" style="left:122px;top:20px;font-size:29px;line-height:56px">核心元件一</div>
  <span class="pill soft abs" style="right:14px;top:14px">輸出標籤</span>
  <div class="txt abs" style="left:122px;top:84px;width:715px;font-size:23px;line-height:1.25">一行說明這個元件怎麼運作（方法＋資料）</div>
</div>
<div class="card abs" style="left:482px;top:151px;width:866px;height:144px;border:2.5px solid var(--primary);padding:0">
  <span class="ic solid abs" style="left:21px;top:24px;width:92px;height:92px;font-size:46px"><i class="fa-solid fa-diagram-project"></i></span>
  <div class="hd abs" style="left:122px;top:20px;font-size:29px;line-height:56px">核心元件二</div>
  <span class="pill soft abs" style="right:14px;top:14px">輸出標籤</span>
  <div class="txt abs" style="left:122px;top:84px;width:715px;font-size:23px;line-height:1.25">一行說明這個元件怎麼運作（方法＋資料）</div>
</div>
<div class="card abs" style="left:482px;top:309px;width:866px;height:144px;border:2.5px solid var(--primary);padding:0">
  <span class="ic solid abs" style="left:21px;top:24px;width:92px;height:92px;font-size:46px"><i class="fa-solid fa-robot"></i></span>
  <div class="hd abs" style="left:122px;top:20px;font-size:29px;line-height:56px">核心元件三</div>
  <span class="pill soft abs" style="right:14px;top:14px">輸出標籤較長</span>
  <div class="txt abs" style="left:122px;top:84px;width:715px;font-size:23px;line-height:1.25">一行說明這個元件怎麼運作（方法＋資料）</div>
</div>
<div class="card abs" style="left:482px;top:468px;width:866px;height:144px;border:2.5px solid var(--primary);padding:0">
  <span class="ic solid abs" style="left:21px;top:24px;width:92px;height:92px;font-size:46px"><i class="fa-solid fa-microphone"></i></span>
  <div class="hd abs" style="left:122px;top:20px;font-size:29px;line-height:56px">核心元件四</div>
  <span class="pill soft abs" style="right:14px;top:14px">輸出標籤</span>
  <div class="txt abs" style="left:122px;top:84px;width:715px;font-size:23px;line-height:1.25">一行說明這個元件怎麼運作（方法＋資料）</div>
</div>
<div class="arrow abs" style="left:1362px;top:267px;width:65px;height:65px"></div>
<div class="card tint abs" style="left:1440px;top:-7px;width:352px;height:621px;padding:0">
  <div class="cap abs" style="left:28px;top:20px;width:292px;height:55px">系統產出</div>
  <ul class="dots abs" style="left:26px;top:98px;width:302px"><li>產出一</li><li>產出二</li><li>產出三（附原因）</li><li>產出四</li><li>產出五</li></ul>
  <span class="abs" style="left:110px;top:430px;font-size:150px;color:var(--primary);line-height:1"><i class="fa-solid fa-mobile-screen-button"></i></span>
</div>
<div class="card abs" style="left:0px;top:633px;width:578px;height:120px;padding:0;display:flex;align-items:center;gap:16px;padding-left:22px">
  <span class="ic rose"><i class="fa-solid fa-lock"></i></span>
  <div class="txt" style="font-size:23px;line-height:1.3;width:449px"><b class="red">隱私：</b>送外部服務前去識別化，不含個資</div>
</div>
<div class="card abs" style="left:606px;top:633px;width:578px;height:120px;padding:0;display:flex;align-items:center;gap:16px;padding-left:22px">
  <span class="ic rose"><i class="fa-solid fa-link"></i></span>
  <div class="txt" style="font-size:23px;line-height:1.3;width:449px"><b class="red">整合：</b>沿用既有平台與帳號，不另建入口</div>
</div>
<div class="card abs" style="left:1212px;top:633px;width:578px;height:120px;padding:0;display:flex;align-items:center;gap:16px;padding-left:22px">
  <span class="ic rose"><i class="fa-solid fa-cloud"></i></span>
  <div class="txt" style="font-size:23px;line-height:1.3;width:449px"><b class="red">不需新硬體：</b>雲端與手機即可完成</div>
</div>
```

### 13 結尾（整頁）
A 用滿版照片；B 沒有照片時用品牌字置中。不放導覽列，不重複前面的內容。

```html
<section class="slide">
  <!-- A：滿版照片（無導覽列、無文字） -->
  <img src="結尾照片.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover" alt="">
</section>
<section class="slide">
  <!-- B：沒有照片時，標誌＋一句標語置中 -->
  <div class="abs" style="left:0;top:380px;width:1920px;display:flex;justify-content:center;align-items:center;gap:16px">
    <span style="font-size:110px;font-weight:700;line-height:180px">BRAND</span>
    <span style="background:var(--primary);color:#fff;font-size:92px;font-weight:700;line-height:130px;padding:0 46px">產品名</span>
  </div>
  <div class="abs" style="left:0;top:600px;width:1920px;text-align:center;font-size:44px;font-weight:700;color:var(--primary-dark)">一句讓人記住的標語</div>
</section>
```

### 14 環形循環圖
循環 4–6 個節點。節點中心 =（cx + R·cosθ, cy + R·sinθ），θ 從 −90° 開始，每個節點加 360° ÷ n；箭頭放在兩節點中間的角度，旋轉角 = 該角度 + 90°（順時針）。下例 cx 470、cy 370、R 285、n 5。支線（例外流程）放在圈外右側，用 `card hl`。

```html
<svg class="abs" style="left:0;top:0" width="940" height="756" viewBox="0 0 940 756">
<circle cx="470" cy="370" r="285" fill="none" stroke="var(--primary)" stroke-width="4"/>
<polygon points="-14,-13 14,0 -14,13" fill="var(--primary)" transform="translate(637.5,139.4) rotate(36.0)"/>
<polygon points="-14,-13 14,0 -14,13" fill="var(--primary)" transform="translate(741.1,458.1) rotate(108.0)"/>
<polygon points="-14,-13 14,0 -14,13" fill="var(--primary)" transform="translate(470.0,655.0) rotate(180.0)"/>
<polygon points="-14,-13 14,0 -14,13" fill="var(--primary)" transform="translate(198.9,458.1) rotate(252.0)"/>
<polygon points="-14,-13 14,0 -14,13" fill="var(--primary)" transform="translate(302.5,139.4) rotate(324.0)"/>
</svg>
<div class="abs" style="left:345px;top:245px;width:250px;height:250px;border-radius:50%;background:var(--tint);display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center">
  <span class="ic solid sm"><i class="fa-solid fa-rotate"></i></span>
  <div class="hd" style="font-size:34px;margin-top:10px">核心機制</div>
  <div class="note">每天一次（週期）</div>
</div>
<div class="card abs" style="left:320px;top:23px;width:300px;height:124px;padding:16px 18px">
  <div style="display:flex;align-items:center;gap:12px"><span class="step">1</span><span class="hd" style="font-size:27px">觸發</span></div>
  <div class="txt" style="font-size:22px;margin-top:8px;line-height:1.25">什麼情況下開始</div>
</div>
<div class="card abs" style="left:591px;top:220px;width:300px;height:124px;padding:16px 18px">
  <div style="display:flex;align-items:center;gap:12px"><span class="step">2</span><span class="hd" style="font-size:27px">行動</span></div>
  <div class="txt" style="font-size:22px;margin-top:8px;line-height:1.25">使用者做了什麼</div>
</div>
<div class="card abs" style="left:488px;top:539px;width:300px;height:124px;padding:16px 18px">
  <div style="display:flex;align-items:center;gap:12px"><span class="step">3</span><span class="hd" style="font-size:27px">回饋</span></div>
  <div class="txt" style="font-size:22px;margin-top:8px;line-height:1.25">當下看到結果與原因</div>
</div>
<div class="card abs" style="left:152px;top:539px;width:300px;height:124px;padding:16px 18px">
  <div style="display:flex;align-items:center;gap:12px"><span class="step">4</span><span class="hd" style="font-size:27px">累積</span></div>
  <div class="txt" style="font-size:22px;margin-top:8px;line-height:1.25">進度與紀錄被保存</div>
</div>
<div class="card abs" style="left:49px;top:220px;width:300px;height:124px;padding:16px 18px">
  <div style="display:flex;align-items:center;gap:12px"><span class="step">5</span><span class="hd" style="font-size:27px">升級</span></div>
  <div class="txt" style="font-size:22px;margin-top:8px;line-height:1.25">累積到門檻換得獎勵</div>
</div>
<div class="card abs" style="left:1010px;top:0;width:782px;height:330px">
  <div class="hd">為什麼是循環</div>
  <div class="kv" style="min-height:118px;margin-top:14px"><span>說明這個循環為什麼有效之一</span><span class="v">原因一</span></div>
  <div class="kv" style="min-height:118px"><span>說明這個循環為什麼有效之二</span><span class="v">原因二</span></div>
</div>
<div class="card hl abs" style="left:1010px;top:360px;width:782px;height:220px">
  <div style="display:flex;align-items:center;gap:16px"><span class="tag pri">支線</span><span class="hd">例外情況時</span></div>
  <div class="txt sm" style="margin-top:18px">跳出循環走另一個流程，處理完再回來</div>
</div>
<div class="band-soft abs" style="left:1010px;top:610px;width:782px;height:146px;font-size:28px">
  <span class="ic solid sm"><i class="fa-solid fa-arrow-right"></i></span>
  <span><span class="lead">結論：</span>所有功能都掛在同一個循環上</span>
</div>
```

### 15 時間軸＋畫面卡
3–5 個時間點，卡寬 =（1792 − 24 ×（n − 1））÷ n；圓點與膠囊對準卡片中線。卡片上半部 250 px 放該時間點的畫面截圖或照片（沒有時暫用大圖示），底部膠囊放該時間點的關鍵指標；終點卡用 `card hl`、膠囊用主色。

```html
<div class="abs" style="left:0;top:58px;width:1792px;height:4px;background:var(--border)"></div>
<div class="abs" style="left:199px;top:44px;width:32px;height:32px;border-radius:50%;background:var(--primary);border:6px solid #fff"></div>
<div class="cap dark abs" style="left:105px;top:-14px;width:220px;height:48px;font-size:26px;padding:0">第 1 天</div>
<div class="card abs" style="left:0px;top:110px;width:430px;height:520px;padding:0;overflow:hidden">
  <div style="height:250px;background:var(--tint);display:flex;align-items:center;justify-content:center;color:var(--primary);font-size:96px"><i class="fa-solid fa-flag"></i><!-- 換成這個時間點的畫面截圖或照片 --></div>
  <div style="padding:24px 28px">
    <div class="hd" style="font-size:32px">開始使用</div>
    <div class="txt sm" style="margin-top:10px">建立檔案，拿到第一個任務</div>
  </div>
  <div class="abs" style="left:28px;bottom:24px"><span class="pill soft">指標 52</span></div>
</div>
<div class="abs" style="left:653px;top:44px;width:32px;height:32px;border-radius:50%;background:var(--primary);border:6px solid #fff"></div>
<div class="cap dark abs" style="left:559px;top:-14px;width:220px;height:48px;font-size:26px;padding:0">第 1 週</div>
<div class="card abs" style="left:454px;top:110px;width:430px;height:520px;padding:0;overflow:hidden">
  <div style="height:250px;background:var(--tint);display:flex;align-items:center;justify-content:center;color:var(--primary);font-size:96px"><i class="fa-solid fa-circle-xmark"></i></div>
  <div style="padding:24px 28px">
    <div class="hd" style="font-size:32px">第一次卡關</div>
    <div class="txt sm" style="margin-top:10px">遇到問題，系統給出提示與做法</div>
  </div>
  <div class="abs" style="left:28px;bottom:24px"><span class="pill soft">指標 48 ▼</span></div>
</div>
<div class="abs" style="left:1107px;top:44px;width:32px;height:32px;border-radius:50%;background:var(--primary);border:6px solid #fff"></div>
<div class="cap dark abs" style="left:1013px;top:-14px;width:220px;height:48px;font-size:26px;padding:0">第 1 個月</div>
<div class="card abs" style="left:908px;top:110px;width:430px;height:520px;padding:0;overflow:hidden">
  <div style="height:250px;background:var(--tint);display:flex;align-items:center;justify-content:center;color:var(--primary);font-size:96px"><i class="fa-solid fa-arrow-trend-up"></i></div>
  <div style="padding:24px 28px">
    <div class="hd" style="font-size:32px">習慣養成</div>
    <div class="txt sm" style="margin-top:10px">照著做之後，指標開始回升</div>
  </div>
  <div class="abs" style="left:28px;bottom:24px"><span class="pill soft">指標 71 ▲</span></div>
</div>
<div class="abs" style="left:1561px;top:44px;width:32px;height:32px;border-radius:50%;background:var(--primary);border:6px solid #fff"></div>
<div class="cap abs" style="left:1467px;top:-14px;width:220px;height:48px;font-size:26px;padding:0">第 3 個月</div>
<div class="card hl abs" style="left:1362px;top:110px;width:430px;height:520px;padding:0;overflow:hidden">
  <div style="height:250px;background:var(--tint);display:flex;align-items:center;justify-content:center;color:var(--primary);font-size:96px"><i class="fa-solid fa-award"></i></div>
  <div style="padding:24px 28px">
    <div class="hd" style="font-size:32px">看到成果</div>
    <div class="txt sm" style="margin-top:10px">達成目標，取得可分享的成果</div>
  </div>
  <div class="abs" style="left:28px;bottom:24px"><span class="pill soft">指標 92 ▲</span></div>
</div>
<div class="band-solid abs" style="left:1px;top:670px;width:1790px;height:80px;font-size:32px">一句話：使用者從哪裡走到哪裡</div>
```

### 16 主視覺數字
整頁只讓觀眾記住一個數字時用。左側大數字最多 5 個字元（單位另計、110 px），右側用橫條拆解或對照；前兩條 primary、其餘 bar-soft。

```html
<div class="abs" style="left:30px;top:120px;width:900px">
  <div class="note" style="font-size:26px;font-weight:700;color:var(--primary-dark)">一句話說明這個數字是什麼</div>
  <div class="hero-num" style="margin-top:20px">30<span style="font-size:110px">%</span></div>
  <div class="txt" style="margin-top:28px;font-size:34px;font-weight:700;line-height:1.35">它代表什麼、為什麼聽眾該在意，<br>最多兩行</div>
  <div class="txt mut" style="margin-top:22px;font-size:26px">補充：比較基準、期間或樣本數</div>
</div>
<div class="card abs" style="left:1000px;top:0;width:792px;height:756px">
  <div class="hd k" style="font-size:27px">拆開來看：數字的組成或對照</div>
  <div style="margin-top:46px;display:flex;flex-direction:column;gap:26px">
    <div><div style="display:flex;justify-content:space-between;font-size:26px"><b>項目一</b><b class="red">40%</b></div><div style="height:28px;background:var(--tint);margin-top:10px"><div style="width:40%;height:100%;background:var(--primary)"></div></div></div>
    <div><div style="display:flex;justify-content:space-between;font-size:26px"><b>項目二</b><b class="red">25%</b></div><div style="height:28px;background:var(--tint);margin-top:10px"><div style="width:25%;height:100%;background:var(--primary)"></div></div></div>
    <div><div style="display:flex;justify-content:space-between;font-size:26px"><b>項目三</b><b class="red">20%</b></div><div style="height:28px;background:var(--tint);margin-top:10px"><div style="width:20%;height:100%;background:var(--bar-soft)"></div></div></div>
    <div><div style="display:flex;justify-content:space-between;font-size:26px"><b>項目四</b><b class="red">15%</b></div><div style="height:28px;background:var(--tint);margin-top:10px"><div style="width:15%;height:100%;background:var(--bar-soft)"></div></div></div>
  </div>
  <div class="callout" style="position:absolute;left:36px;right:36px;bottom:30px">圖上直接寫結論</div>
</div>
```

### 17 手機模擬畫面＋說明
手機是這頁的主角，一到三支（三支時右側說明移到手機下方）。`.scr` 裡的內容照被模擬產品自己的介面畫，不套本色票；畫面上的重點字至少 17 px、細節從簡。畫面要放大看細節時，用 `transform:scale()` 放大整支手機，不要改外框比例。

```html
<div class="abs" style="left:40px;top:0;display:flex;gap:70px">
  <div><div class="phone"><div class="scr"><div class="island"></div>
      <!-- 畫面內容照被模擬產品自己的介面畫；以下為中性佔位 -->
      <div style="padding:56px 18px 0;font-family:var(--font)">
        <div style="font-size:15px;color:#888">畫面 A</div>
        <div style="margin-top:12px;height:120px;border-radius:14px;background:#F3F4F6"></div>
        <div style="margin-top:12px;font-size:17px;font-weight:700;color:#222;line-height:1.4">畫面上的主要訊息<br>字要大、細節從簡</div>
        <div style="margin-top:14px;height:48px;border-radius:12px;background:#F3F4F6"></div>
        <div style="margin-top:10px;height:48px;border-radius:12px;background:#F3F4F6"></div>
        <div style="margin-top:10px;height:48px;border-radius:12px;background:#E8F0FE"></div>
      </div></div></div><div class="fig">畫面 A：使用者看到什麼</div></div>
  <div><div class="phone"><div class="scr"><div class="island"></div>
      <div style="padding:56px 18px 0;font-family:var(--font)">
        <div style="font-size:15px;color:#888">畫面 B</div>
        <div style="margin-top:12px;height:120px;border-radius:14px;background:#F3F4F6"></div>
        <div style="margin-top:12px;font-size:17px;font-weight:700;color:#222;line-height:1.4">畫面上的主要訊息<br>字要大、細節從簡</div>
        <div style="margin-top:14px;height:48px;border-radius:12px;background:#F3F4F6"></div>
        <div style="margin-top:10px;height:48px;border-radius:12px;background:#F3F4F6"></div>
        <div style="margin-top:10px;height:48px;border-radius:12px;background:#E8F0FE"></div>
      </div></div></div><div class="fig">畫面 B：另一個角色看到什麼</div></div>
</div>
<div class="card tint abs" style="left:900px;top:0px;width:892px;height:220px;padding:28px 32px">
  <div style="display:flex;align-items:center;gap:16px"><span class="step" style="width:60px;height:60px;font-size:30px">1</span><span class="hd" style="font-size:32px">這個畫面做什麼</span></div>
  <div class="txt" style="margin-top:20px">一到兩行說明使用者在這裡完成的事</div>
</div>
<div class="card abs" style="left:900px;top:246px;width:892px;height:220px;padding:28px 32px">
  <div style="display:flex;align-items:center;gap:16px"><span class="step" style="width:60px;height:60px;font-size:30px">2</span><span class="hd" style="font-size:32px">背後怎麼運作</span></div>
  <div class="txt" style="margin-top:20px">一到兩行說明系統或 AI 的角色</div>
</div>
<div class="card abs" style="left:900px;top:492px;width:892px;height:220px;padding:28px 32px">
  <div style="display:flex;align-items:center;gap:16px"><span class="step" style="width:60px;height:60px;font-size:30px">3</span><span class="hd" style="font-size:32px">對誰有什麼好處</span></div>
  <div class="txt" style="margin-top:20px">一到兩行說明結果與價值</div>
</div>
<div class="note abs" style="left:40px;top:722px">模擬畫面，非實際營運截圖</div>
```

### 自創版面（沒有現成版型時）
1. 單一主色：只用第 2 節色票，其他只有黑、灰、白與照片本身的顏色。
2. 扁平：不用陰影、立體效果；只有頁面背景用漸層。
3. 卡片承載內容：資訊分塊放進卡片，同一頁卡片寬度與間距一致；一頁最多兩種卡片樣式（白卡＋tint 卡或 hl 卡）。
4. 數字是主角：關鍵數字放大、primary 粗體；說明退成黑灰。
5. 結構固定：導覽列 → 標題 → 副標 → 內容區 → 來源列，每頁都一樣。

**樹狀拆解（總數拆成幾份）**：頂部總數節點 text（#222）實色白字；中層用 primary-dark 實色節點與白底 2 px primary 框節點區分兩種性質；底層用 primary 實色與玫瑰灰 `#C99FA5` 實色；連線 primary-dark 2 px 細線。節點圓角 8、內距 14／22，數字 30–40 px 粗體。

**手機與桌機模擬畫面**：手機照實機比例（寬高比 1 : 2.06）、黑框、圓角約為寬度的 15%，含動態島與側鍵；手機下方放粗體圖說（例如「使用者 A 的畫面」）。桌機畫面用簡潔的瀏覽器框。畫面內容照被模擬產品自己的介面畫，不套本色票；投影後小字看不清，重點數字要夠大、細節從簡。

---

## 7. 圖示、圖片、圖表、封面線稿

**圖示**：只用 **Font Awesome 6 Free Solid**（`<i class="fa-solid fa-名稱"></i>`），名稱在 fontawesome.com 的 Free／Solid 分類查。一律放在 `.ic` 圓裡，不單獨漂在版面上（版型 12 的手機圖除外）。不用 emoji、不混用其他圖示庫。
- 無法載入 CDN 時：從 npm 套件 `@fortawesome/fontawesome-free` 的 `svgs/solid/名稱.svg` 讀出 SVG，把 `currentColor` 換成要的顏色，直接貼進 `<i>` 的位置。
- 需要 PNG（例如放進 pptx）：用 8.2 的 `fa_png()`。

**照片**：人物用去背半身照；頭像圓形裁切；結尾用一張有情境的橫幅照片。照片上不壓字。

**截圖與模擬畫面**：截圖放進 `.shot`；手機與桌機模擬畫面的規格見第 6 節「自創版面」。

**圖表**
- 主系列 primary，次要系列 bar-soft，未達標或背景用 border 色；不用其他色相。
- 一個 Y 軸；不畫格線；軸標籤 20 px text-2；門檻用 3 px 深灰（#222）虛線並加標籤。
- 結論直接標在圖上：30 px 粗體數字＋22 px 註解。
- 簡單長條用 `.bars`；複雜圖表用 SVG 或繪圖套件，輸出時套同樣的色碼與字級，背景透明，放進白色 `.card`。

**封面資料線稿**：把真實資料（軌跡、路網、網絡、時間序列）畫成主色細線，放在封面 x 1188、y −22、842 × 1123。

```python
# 封面資料線稿：把真實資料（GPS 軌跡、路網、網絡邊、時間序列）畫成主色細線 SVG
# paths: [[(x,y),...], ...]；經緯度請傳 (lon, lat)
def lineart_svg(paths, w=842, h=1123, pad=30, color="#C8102E", width=1.2, opacity=0.8, flip_y=True):
    xs=[x for p in paths for x,_ in p]; ys=[y for p in paths for _,y in p]
    x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
    k=min((w-2*pad)/((x1-x0) or 1),(h-2*pad)/((y1-y0) or 1))
    ox=(w-(x1-x0)*k)/2; oy=(h-(y1-y0)*k)/2
    def pt(x,y): return f"{ox+(x-x0)*k:.1f},{(oy+(y1-y)*k) if flip_y else (oy+(y-y0)*k):.1f}"
    lines="".join(f'<polyline points="{" ".join(pt(x,y) for x,y in p)}"/>' for p in paths if len(p)>1)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-opacity="{opacity}" '
            f'stroke-linejoin="round" stroke-linecap="round">{lines}</g></svg>')
```

用法：`svg = lineart_svg(paths)`，把字串貼進封面的 `<svg>` 位置（或存成 .svg 再轉 PNG）。資料量大時先抽樣到幾千條線以內。

---

## 8. 輸出

### 8.1 HTML → PNG／PDF（Playwright）

第 9 節的 `qa.js` 會順便把每頁存成 `slide-01.png`…。要 PDF：

```js
// node pdf.js deck.html deck.pdf
const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+path.resolve(process.argv[2]));await p.waitForTimeout(1500);
await p.addStyleTag({content:'@page{size:1920px 1080px;margin:0}body{background:none}.slide{margin:0;break-after:page}'});
await p.pdf({path:process.argv[3],width:'1920px',height:'1080px',printBackground:true});await b.close();})();
```

### 8.2 PowerPoint

依需要選一種，三種都用 **20 × 11.25 吋** 投影片：

**A. 圖片版（最像原稿，文字不能改）**：每頁 PNG（建議用 `deviceScaleFactor:2` 截 3840 × 2160）滿版貼進投影片，講稿放備忘稿。

```python
from pptx import Presentation; from pptx.util import Emu; import glob
p=Presentation(); p.slide_width,p.slide_height=Emu(18288000),Emu(10287000)
for f in sorted(glob.glob('slide-*.png')):
    s=p.slides.add_slide(p.slide_layouts[6]); s.shapes.add_picture(f,0,0,p.slide_width,p.slide_height)
p.save('deck.pptx')
```

**B. 可編輯版（python-pptx 重建）**：用下面的 `ccdeck.py`，座標、字級直接填第 2、6 節的 px 數字（函式內部換算 EMU 與 pt）。所有形狀都移除主題樣式，避免自動陰影；中文字型設為 Microsoft JhengHei（可改 Noto Sans TC），英數 Arial。圖示先用 `fa_png()` 轉成透明 PNG 再放進 `disc()`。

```python
# ccdeck.py — python-pptx helpers for the crimson card style (1920×1080 px canvas → 20×11.25 in)
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
PX = 9525                                   # 1 px = 9525 EMU on a 20-inch-wide slide
C = dict(primary='C8102E', dark='8E0E1C', tint='FBEDEE', tint2='F6DADC', border='F2C4CB',
         line='E7D3D6', tab='8A5A60', text='222222', text2='5F5F5F', white='FFFFFF')
LATIN, EA = 'Arial', 'Microsoft JhengHei'  # 或 'Noto Sans TC'
def new_deck():
    p = Presentation(); p.slide_width, p.slide_height = Emu(1920*PX), Emu(1080*PX); return p
def new_slide(p):
    s = p.slides.add_slide(p.slide_layouts[6])
    f = s.background.fill; f.gradient(); f.gradient_angle = 0
    f.gradient_stops[0].color.rgb = RGBColor.from_string('FFFFFF'); f.gradient_stops[1].color.rgb = RGBColor.from_string('FBEDEF')
    return s
def box(s, x, y, w, h, fill=None, line=None, lw=2, radius=0, shape=None):
    shp = s.shapes.add_shape(shape or (MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE),
                             Emu(x*PX), Emu(y*PX), Emu(w*PX), Emu(h*PX))
    if radius and shp.adjustments: shp.adjustments[0] = min(0.5, radius/min(w, h))
    if fill: shp.fill.solid(); shp.fill.fore_color.rgb = RGBColor.from_string(C.get(fill, fill))
    else: shp.fill.background()
    if line: shp.line.color.rgb = RGBColor.from_string(C.get(line, line)); shp.line.width = Emu(int(lw*PX))
    else: shp.line.fill.background()
    st = shp._element.find(qn('p:style'))           # 移除主題樣式：避免 LibreOffice/Keynote 自動加陰影
    if st is not None: shp._element.remove(st)
    return shp
def text(s, x, y, w, h, runs, size=29, color='text', bold=False, align='l', anchor='t', lh=1.3, shape=None):
    """runs: str or list of (text, {size,color,bold}) ; '\n' starts a new paragraph"""
    shp = shape or s.shapes.add_textbox(Emu(x*PX), Emu(y*PX), Emu(w*PX), Emu(h*PX))
    tf = shp.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(runs, str): runs = [(runs, {})]
    para = tf.paragraphs[0]; first = True
    for t, o in runs:
        for k, part in enumerate(t.split('\n')):
            if k: para = tf.add_paragraph()
            if first or k:
                para.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]; para.line_spacing = lh; first = False
            if not part: continue
            r = para.add_run(); r.text = part; f = r.font
            f.size = Pt(o.get('size', size)*0.75); f.bold = o.get('bold', bold); f.name = LATIN
            f.color.rgb = RGBColor.from_string(C.get(o.get('color', color), o.get('color', color)))
            rpr = r._r.get_or_add_rPr(); ea = rpr.find(qn('a:ea'))
            if ea is None: ea = rpr.makeelement(qn('a:ea'), {}); rpr.append(ea)
            ea.set('typeface', EA)
    return shp
def chrome(s, tabs, active, brand, mark, page, title, sub=None, src=None):
    for i, t in enumerate(tabs):                                   # 導覽列：每格 230×60，間距 6
        on = i == active
        b = box(s, i*236, 0, 230, 60, fill='primary' if on else 'tint2')
        text(s, 0, 0, 0, 0, t, size=26, bold=True, color='white' if on else 'tab', align='c', anchor='m', shape=b)
    m = box(s, 1452, 10, 40, 40, fill='primary'); text(s, 0, 0, 0, 0, mark, 22, 'white', True, 'c', 'm', shape=m)
    text(s, 1503, 6, 340, 49, brand, 23, 'text2', True, anchor='m')
    pn = box(s, 1848, 0, 72, 60, fill='tint2'); text(s, 0, 0, 0, 0, str(page), 28, 'primary', True, 'c', 'm', shape=pn)
    text(s, 65, 80, 1790, 85, title, 52, 'text', True, anchor='m')
    if sub: text(s, 65, 162, 1790, 50, sub, 28, 'text2', True, anchor='m')
    if src: text(s, 65, 1021, 1757, 45, src, 20, 'text2', anchor='m')
def card(s, x, y, w, h, kind='white'):                             # white / tint / hl / flat
    fill = {'white': 'white', 'tint': 'tint', 'hl': 'tint', 'flat': 'tint'}[kind]
    line = {'white': 'border', 'tint': 'border', 'hl': 'primary', 'flat': None}[kind]
    return box(s, x, y, w, h, fill=fill, line=line, lw=3 if kind == 'hl' else 2, radius=14)
def tag(s, x, y, label, w=122, fill='dark'):
    b = box(s, x, y, w, 46, fill=fill, radius=3); text(s, 0, 0, 0, 0, label, 24, 'white', True, 'c', 'm', shape=b); return b
def cap(s, x, y, w, label, fill='primary', h=56):
    b = box(s, x, y, w, h, fill=fill, radius=h/2); text(s, 0, 0, 0, 0, label, 28, 'white', True, 'c', 'm', shape=b); return b
def disc(s, x, y, d, fill='tint', icon_png=None, icon_ratio=0.5):   # 圖示圓；icon_png 為已上色的透明 PNG
    box(s, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    if icon_png:
        i = d*icon_ratio; s.shapes.add_picture(icon_png, Emu(int((x+(d-i)/2)*PX)), Emu(int((y+(d-i)/2)*PX)), Emu(int(i*PX)), Emu(int(i*PX)))
def band_soft(s, y, lead, rest, icon_png=None):
    box(s, 65, y, 1790, 108, fill='tint', radius=10); disc(s, 94, y+18, 72, fill='primary', icon_png=icon_png)
    text(s, 187, y, 1640, 108, [(lead, {'bold': True, 'color': 'primary'}), (rest, {})], 31, anchor='m')
def band_solid(s, y, label, h=60, size=30):
    b = box(s, 65, y, 1790, h, fill='primary', radius=8); text(s, 0, 0, 0, 0, label, size, 'white', True, 'c', 'm', shape=b)
def arrow(s, x, y, w=100, h=52):
    return box(s, x, y, w, h, fill='primary', shape=MSO_SHAPE.RIGHT_ARROW)

# Font Awesome 圖示 → 透明 PNG（給 disc() 用）。SVG 來源：npm i @fortawesome/fontawesome-free
# 或 https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@6.5.2/svgs/solid/<name>.svg
import os, subprocess
FA_SVG = os.environ.get('FA_SVG', 'node_modules/@fortawesome/fontawesome-free/svgs/solid')
def fa_png(name, color='C8102E', px=256, out=None):
    out = out or f'icon_{name}_{color}.png'
    svg = open(f'{FA_SVG}/{name}.svg', encoding='utf-8').read().replace('currentColor', '#' + C.get(color, color))
    svg = svg.replace('<svg ', f'<svg fill="#{C.get(color, color)}" ', 1)
    try:
        import cairosvg; cairosvg.svg2png(bytestring=svg.encode(), write_to=out, output_width=px, output_height=px)
    except ImportError:                                    # 沒有 cairosvg 就用 rsvg-convert
        tmp = out + '.svg'; open(tmp, 'w', encoding='utf-8').write(svg)
        subprocess.run(['rsvg-convert', '-w', str(px), '-h', str(px), '-a', tmp, '-o', out], check=True); os.remove(tmp)
    return out
```

範例（版型 03 的一張卡）：

```python
from ccdeck import *
p = new_deck(); s = new_slide(p)
chrome(s, ['摘要','問題','方案','功能','商業模式','效益'], 1, '作品名 × 團隊名', '範', 4,
       '頁標題：一句話講結論', '副標一句話', '資料：來源 A（年份）')
x = 64; card(s, x, 244, 572, 614); tag(s, x+37, 274, '重點 1')
text(s, x+174, 269, 367, 53, '卡片小標一句話', 30, 'dark', True, anchor='m')
disc(s, x+64, 367, 115, icon_png=fa_png('chart-line'))
text(s, x+200, 365, 350, 117, [('NT$80', {}), ('萬', {'size': 40})], 60, 'primary', True, anchor='m')
text(s, x+46, 538, 482, 70, '兩行以內說明這個數字', 29)
b = box(s, x+37, 720, 497, 112, fill='tint', radius=8); text(s, 0,0,0,0, '一句結論', 26, 'dark', True, 'c', 'm', shape=b)
band_soft(s, 886, '結論：', '把三張卡收斂成一句話', icon_png=fa_png('arrow-right', 'white'))
p.save('deck.pptx')
```

座標換算：`.body` 內的 left/top 加上 (64, 244) 就是投影片上的絕對座標。

**C. 有 HTML 轉 PPTX 工具時**：把投影片尺寸設成 1920 × 1080 px（或 20 × 11.25 吋）再轉，轉完逐頁和 8.1 的 PNG 比對；不一致的頁改用 A 或 B。

**Google 簡報／Keynote**：先產出 pptx 再匯入；Google 簡報要先把頁面設定改成自訂 20 × 11.25 吋。

**修改既有簡報**：沿用原檔的母片與投影片尺寸，不另建一套。原檔是 13.33 × 7.5 吋時，本 Skill 的位置與尺寸都乘 0.667，字級 pt = px × 0.5。導覽列、頁碼、來源列可放進母片，每章一個版面配置（只差反白的分頁）。

---

## 9. 檢查

### 自動檢查（Playwright）

```js
// 用法：node qa.js deck.html   （需要 playwright）→ 每頁 PNG + 版面問題清單
const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+path.resolve(process.argv[2]));await p.waitForTimeout(1500);
const issues=await p.evaluate(()=>{const out=[];document.querySelectorAll('section.slide').forEach((s,i)=>{
  const S=s.getBoundingClientRect(),n=i+1,name=e=>(e.className||e.tagName)+' 「'+(e.innerText||'').trim().slice(0,14)+'」';
  const t=s.querySelector('.title');if(t&&t.getBoundingClientRect().height>90)out.push(`p${n} 標題換行了：縮短到一行`);
  s.querySelectorAll('.card,.callout,.band-soft,.band-solid,.cap,.tag,.chip,.kv').forEach(c=>{const r=c.getBoundingClientRect();
    if(c.scrollHeight>c.clientHeight+2||c.scrollWidth>c.clientWidth+2)out.push(`p${n} 內容溢出：${name(c)}`);
    c.querySelectorAll('*').forEach(k=>{const q=k.getBoundingClientRect();if(q.width&&q.height&&(q.bottom>r.bottom+1||q.right>r.right+1))out.push(`p${n} 超出容器：${name(k)} ⊄ ${name(c)}`)})});
  s.querySelectorAll('.body *').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&(r.right>S.right-60||r.bottom>S.top+1015))out.push(`p${n} 超出內容區：${name(e)}`)});
});return [...new Set(out)]});
const els=await p.$$('section.slide');for(let i=0;i<els.length;i++)await els[i].screenshot({path:`slide-${String(i+1).padStart(2,'0')}.png`});
console.log(issues.length?issues.join('\n'):'OK：沒有偵測到溢出');await b.close();})();
```

輸出「OK」才算通過；有列出的項目就改字或拆頁，不縮字級。

### 人工檢查（逐頁看 PNG）

- [ ] 畫布 1920 × 1080；背景是白到淡粉的水平漸層，卡片沒有陰影
- [ ] 導覽列在每頁（封面、結尾除外），目前章節正確，頁碼連續
- [ ] 標題單行、左緣在 x 65；副標在標題下方；來源列在 y 1021
- [ ] 中文沒有單一個字掉到下一行（標題、小標、膠囊、按鈕）
- [ ] 全頁只出現第 2 節的顏色；沒有藍、綠（positive 除外）、橘
- [ ] 一頁最多一張 `card hl`、一條訊息帶
- [ ] 圖示都是 Font Awesome Solid，都在圓形底裡
- [ ] 數字用 primary 粗體；說明文字是黑或灰，不是主色
- [ ] 同一層級的元素字級、顏色、圓角一致；卡片間距一致
- [ ] 沒有重疊或重複的文字框
- [ ] 手機模擬畫面比例 1 : 2.06
- [ ] 每頁都說得出「觀眾 3 秒內看到什麼」，而且畫面上真的最先看到它
- [ ] 每章至少一頁主視覺頁；同一版型最多兩次；沒有連續三頁同一種版面
- [ ] 大數字欄位放的都是真正的數字；同一組數據沒有在兩頁重複畫
- [ ] 縮成 25% 寬仍看得出每張卡的重點
- [ ] 對照頁表與原文件：每個段落都有對應頁面，數字、單位、「模擬」標註與原文一致

---

## 10. 換主色

只換 primary，其他依比例推，然後把第 3 節 `:root` 的值換掉（其餘 CSS 不動）：

- primary-dark：primary 亮度降約 30%
- tint：primary 8% 疊白；tint-strong 16%；border 25%；line 15% 再降彩度；bar-soft 22%
- tab-text：primary 與中灰各半
- 背景漸層右端：primary 7% 疊白

換完確認白字在 primary 上、primary 字在白底上的對比都至少 4.5 : 1。

---

## 11. 常見走樣（看到就改回來）

| 走樣 | 正確 |
|---|---|
| 投影片 13.33 × 7.5 吋或 1280 × 720，字級沒換算 | 1920 × 1080 px／20 × 11.25 吋 |
| 卡片有陰影、外光、漸層填色 | 白底或 tint 底＋2 px 粉框，無陰影 |
| 導覽分頁變成圓角按鈕或底線式分頁 | 直角色塊 230 × 60、間距 6 |
| 標題置中、標題兩行 | 靠左 x 65、單行 |
| 換成別的紅（#E53935、#D32F2F…）或加入藍綠橘 | 只用第 2 節色碼 |
| 大片留白、內容集中在中間一小塊 | 內容填滿 `.body` 1792 × 756 |
| 字級縮到 14–18 px 硬塞 | 刪字或拆頁 |
| emoji、線條風圖示、圖示沒放進圓 | Font Awesome Solid＋`.ic` 圓 |
| 每頁版面都自創 | 從第 6 節選版型 |
| 數字和說明同色同大小 | 數字 60 px primary 粗體，說明 25–29 px 黑灰 |
| 同一頁三種以上卡片樣式 | 最多兩種（白卡＋tint 或 hl） |
| 文字直接壓在照片上 | 照片不壓字；文字放在卡片裡或照片旁 |
| 整份的頁序與版型跟範例簡報一模一樣，只是換了字 | 依第 1.3 節替每頁選畫法；同一版型最多兩次 |
| 大數字欄位填湊出來的字（例如把「三個機制」當數字） | 沒有數字就換圖示＋短句 |
| 循環畫成直線、旅程寫成條列、產品只有文字描述 | 環形圖（14）、時間軸（15）、模擬畫面（17） |