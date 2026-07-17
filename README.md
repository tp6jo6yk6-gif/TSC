# 台股 AI 投資研究系統 V11.1

這是系統化 MVP 骨架，將資料抓取、驗證、清洗、模型特徵、報告與資料寫入分開。

## 核心原則

1. 官方來源成功，直接採用，`VerificationStatus=Official`。
2. 官方來源全部失敗，才啟動可信來源交叉驗證。
3. 兩個可信來源一致，標記 `Cross Verified`。
4. 僅單一備援來源時，標記 `Backup` 並降低可信度。
5. 來源衝突標記 `PARTIAL`，不得平均或推估。
6. 全部失敗才標記 `Missing`。
7. 盤前預測建立後不可覆寫；盤後只能新增驗證結果。
8. 每日只累積樣本，週六才允許依 Cross-Learning 微調權重。

## 專案結構

```text
src/core        共用資料模型、驗證器、資料庫介面
src/collectors  各官方與備援資料來源抓取器
src/models      固定公式計分與 Market Regime
src/reports     盤前、盤後、夜間、週報生成
src/jobs        排程入口
sql             PostgreSQL / Supabase schema
tests           測試
.github/workflows GitHub Actions 排程
```

## 本地執行

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
python -m src.jobs.morning
```

## 環境變數

複製 `.env.example` 為 `.env`：

- `DATABASE_URL`
- `OPENAI_API_KEY`
- `REPORT_TIMEZONE=Asia/Taipei`

## 下一階段

- 補齊 TWSE、TPEx、TAIFEX 實際 endpoint 與 HTML selector
- 加入 Playwright 動態頁面備援
- 串接 Supabase
- 串接 OpenAI API 生成正式報告
- 加入 Email / LINE / Slack 發送
