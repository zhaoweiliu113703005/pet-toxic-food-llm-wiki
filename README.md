# 🐾 寵物危險食物 LLM Wiki ＋ 教學 HTML 簡報

第十週作業：用 LLM Wiki 做一份教學 HTML 簡報。

- **主題**：哪些人類食物不能給貓狗吃？為什麼？吃到了怎麼辦？
- **簡介**：以 8 篇來源（Merck 獸醫手冊 4 篇、FDA、ASPCA、上弦動物醫院、中華民國保護動物協會）建立三層式 LLM Wiki（raw → wiki → slides），再讓 AI 只根據 Wiki 產生 15 張教學簡報。每個數字都能從簡報追回 Wiki、再追回原始資料，並由 `tools/check.py` 自動檢查。

## 目錄

| 路徑 | 內容 |
|---|---|
| `CLAUDE.md` | Wiki 維護規則（schema） |
| `raw/` | 8 篇原始資料筆記（S1–S8） |
| `wiki/` | Wiki 知識頁（index、overview、四大地雷、其他食物、貓狗差異、急救、衝突紀錄、來源） |
| `slides/index.html` | 教學 HTML 簡報 |
| `tools/check.py` | 溯源檢查器（W1–W2、P1–P6） |
| `docs/workflow.md` | Loop / Graph 設計 |
| `docs/check-log.md` | 檢查器實際執行紀錄 |
| `docs/review-log.md` | 語意審查紀錄 |
| `docs/reflection.md` | 反思 |
| `log.md` | Wiki 操作紀錄（討論 → ingest → lint → query） |

## 本機執行檢查

```bash
pip install beautifulsoup4
python3 tools/check.py
```
