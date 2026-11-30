# Wiki 操作紀錄（log.md）

> LLM Wiki 的時間序紀錄：每次 ingest / query / lint 都追加一行。

## 2026-11-30 階段 0：先討論（還沒生成任何頁面）

和 AI 討論後定下的範圍：

| 問題 | 決定 | 理由 |
|---|---|---|
| 主題？ | 貓狗不能吃的人類食物 | 新手也看得懂；而且 LLM 很容易在「劑量、物種」上寫錯，適合練習檢查流程 |
| 範圍？ | 只談「食物」；百合、精油、人類藥物不收 | 避免主題發散，簡報控制在 15 張內 |
| 讀者？ | 沒養過或剛開始養寵物的人 | 簡報不給藥物劑量，只講「何時該去醫院」 |
| 來源怎麼選？ | 至少 5 篇，獸醫參考書＋政府＋台灣在地 | 要能交叉驗證；在地資料提供台灣情境 |
| 衝突怎麼辦？ | 分 A/B/C 三級，A > B > C，寫進 conflicts.md | 讓「該信誰」有規則可循，而不是讓模型自己挑 |
| Wiki 長什麼樣？ | raw → wiki → slides 三層，每行都要引用 | 讓檢查器可以自動溯源 |

## 2026-11-30 階段 1：ingest（8 篇）

- ingest S1 ASPCA 危險食物清單 → 建 overview / other-foods / chocolate / grapes / allium / xylitol 骨架
- ingest S2 FDA 木糖醇 → 更新 xylitol、cat-vs-dog（雪貂也會）
- ingest S3 Merck 巧克力 → chocolate 加入劑量階梯、半衰期
- ingest S4 Merck 洋蔥大蒜 → allium 加入劑量、延遲溶血時間
- ingest S5 Merck 葡萄 → grapes 加入「每 4.5 kg 1 顆」、貓證據不足
- ingest S6 Merck 木糖醇 → xylitol 加入 100 / 500 mg/kg、貓不受影響
- ingest S7 上弦動物醫院 → overview 加入台灣急診統計、first-aid 加入台灣處置與費用
- ingest S8 中華民國保護動物協會 → 發現 3 處與 A 級來源衝突 → 建 conflicts.md（C1–C3）

## 2026-11-30 階段 2：lint

- conflicts.md 加入 C4（木糖醇發作時間範圍）、C5（葡萄毒性成分未定論）、C6（單一來源數字）
- `tools/check.py` Wiki 部分（W1/W2）：0 錯誤

## 2026-11-30 階段 3：query → 生成簡報

- query：「給新手的 15 張教學簡報，每張要能溯源」→ 讀 index.md → 依序讀 overview、四大地雷、cat-vs-dog、first-aid
- 檢查 5 次、注入測試 1 次，詳見 docs/check-log.md 與 docs/review-log.md
