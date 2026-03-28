# CLAUDE.md — 工程師職缺爬蟲分析

## Project Overview

爬取台灣主流求職網站（104、1111）的軟體工程師職缺資料，透過 NLP 斷詞分析職缺需求趨勢，最終匯出結構化的 Excel 報表。

### 核心問題

1. 2025–2026 台灣工程師現況結構分析
2. AI / Prompt 相關技能需求佔比是否上升
3. 哪些程式語言的職缺在成長，哪些在萎縮

## Tech Stack

- **Language**: Python 3.12
- **Package Manager**: uv
- **HTTP Client**: httpx（async）或 requests
- **HTML Parser**: BeautifulSoup4 / lxml
- **NLP 斷詞**: jieba（繁體中文斷詞）
- **Data Processing**: pandas
- **Export**: openpyxl（Excel .xlsx）
- **Environment**: .env（dotenv）

## Data Sources

| 來源          | URL                      | 備註             |
| ------------- | ------------------------ | ---------------- |
| 104 人力銀行  | https://www.104.com.tw/  | 台灣最大求職平台 |
| 1111 人力銀行 | https://www.1111.com.tw/ | 第二大求職平台   |

## Implementation Steps

### Step 1: 分析網站結構

- 確認職缺列表頁的 URL pattern 與分頁機制
- 確認職缺詳情頁的 URL pattern
- 找出需要的資料在 HTML 的哪些元素裡
- 檢查是否有 API endpoint 可直接取得 JSON（優先使用）

### Step 2: 確認反爬蟲機制

- 檢查 robots.txt
- 確認是否需要 cookie / session
- 確認是否有 rate limit
- 確認是否需要模擬瀏覽器（Playwright / Selenium）
- 設定合理的 request interval（至少 1-2 秒），避免對目標網站造成負擔

### Step 3: 爬取職缺資料

- 搜尋條件：軟體工程師、後端工程師、前端工程師、全端工程師等關鍵字
- 爬取每筆職缺的完整描述、技能需求、公司資訊
- 儲存原始資料為 JSON 或 CSV 作為中間檔案（方便 debug、避免重複爬取）

### Step 4: jieba 斷詞處理

- 載入自定義詞典，確保技術名詞不被切錯：
  - 程式語言：Python、JavaScript、TypeScript、Java、C#、Go、Rust、PHP、Ruby、Kotlin、Swift
  - 框架：React、Vue、Angular、Next.js、FastAPI、Django、Spring Boot、Laravel、.NET、Flutter
  - AI 相關：ChatGPT、Prompt Engineering、LLM、RAG、LangChain、AI Agent、Copilot、機器學習、深度學習
  - 其他技術：Docker、Kubernetes、AWS、GCP、Azure、CI/CD、DevOps、GraphQL、REST API
- 對職缺描述進行斷詞
- 匹配技能關鍵字

### Step 5: 資料處理

- 清洗與標準化（統一語言名稱，例如 JS → JavaScript）
- 分類每筆職缺的程式語言、框架、是否需要 AI 技能
- 判斷是否支援遠端工作（WFH）
- 歸類產業別
- 按年月分組統計

### Step 6: 匯出 Excel

- 使用 openpyxl 或 pandas `to_excel()` 匯出
- 包含多個 sheet（原始資料、統計摘要、趨勢分析）

## Output Schema

每筆職缺匯出的欄位：

| 欄位名稱               | 型別      | 說明                         |
| ---------------------- | --------- | ---------------------------- |
| `programming_language` | list[str] | 職缺要求的程式語言（可多個） |
| `framework`            | list[str] | 職缺要求的框架（可多個）     |
| `if_need_ai_skill`     | bool      | 是否要求 AI 相關技能         |
| `address`              | str       | 工作地點                     |
| `year`                 | int       | 職缺刊登年份                 |
| `month`                | int       | 職缺刊登月份                 |
| `industry`             | str       | 公司產業別                   |
| `if_wfh`               | bool      | 是否支援遠端工作             |

### 額外欄位（建議）

| 欄位名稱              | 型別     | 說明                     |
| --------------------- | -------- | ------------------------ |
| `source`              | str      | 資料來源（104 / 1111）   |
| `job_title`           | str      | 職缺名稱                 |
| `company_name`        | str      | 公司名稱                 |
| `salary_range`        | str      | 薪資範圍（原始字串）     |
| `experience_required` | str      | 要求年資                 |
| `raw_description`     | str      | 原始職缺描述（方便回溯） |
| `scraped_at`          | datetime | 爬取時間                 |

## Project Structure

```
job-scraper/
├── app/
│   ├── __init__.py
│   ├── main.py               # 主程式入口
│   ├── config.py              # 設定（.env）
│   ├── scraper/               # 爬蟲 domain
│   │   ├── __init__.py
│   │   ├── base.py            # 爬蟲基底類別
│   │   ├── job104.py          # 104 爬蟲實作
│   │   └── job1111.py         # 1111 爬蟲實作
│   ├── parser/                # 解析 domain
│   │   ├── __init__.py
│   │   ├── jieba_setup.py     # jieba 自定義詞典設定
│   │   └── skill_extractor.py # 技能關鍵字提取
│   ├── processor/             # 資料處理 domain
│   │   ├── __init__.py
│   │   ├── cleaner.py         # 資料清洗
│   │   └── analyzer.py        # 統計分析
│   └── exporter/              # 匯出 domain
│       ├── __init__.py
│       └── excel.py           # Excel 匯出
├── data/
│   ├── raw/                   # 原始爬取資料（JSON/CSV）
│   ├── processed/             # 處理後資料
│   └── output/                # 最終 Excel 報表
├── dicts/
│   └── tech_terms.txt         # jieba 自定義技術詞典
├── tests/
│   └── __init__.py
├── .env
├── .gitignore
└── pyproject.toml
```

## .env

```
# Request
REQUEST_DELAY_SECONDS=2
USER_AGENT=Mozilla/5.0 ...

# Search
SEARCH_KEYWORDS=軟體工程師,後端工程師,前端工程師,全端工程師
MAX_PAGES=50
```

## Common Commands

```bash
# Install dependencies
uv add httpx beautifulsoup4 lxml jieba pandas openpyxl

# Run scraper
uv run python -m app.main

# Run specific source only
uv run python -m app.main --source 104
uv run python -m app.main --source 1111

# Export only (skip scraping, use cached data)
uv run python -m app.main --export-only
```

## Ethics & Rate Limiting

- 遵守各網站的 robots.txt
- 每次 request 間隔至少 1-2 秒
- 設定合理的 User-Agent
- 只爬取公開可見的職缺資訊
- 資料僅用於分析研究，不做商業用途
- 如網站提供官方 API，優先使用 API

## References

- [104 人力銀行](https://www.104.com.tw/)
- [1111 人力銀行](https://www.1111.com.tw/)
- [jieba 繁體中文斷詞](https://github.com/fxsjy/jieba)
- [pandas Documentation](https://pandas.pydata.org/docs/)
