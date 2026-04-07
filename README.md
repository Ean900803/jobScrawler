# 職缺分析爬蟲

## 目的

透過蒐集台灣主流求職網站（104、1111）的軟體工程師職缺數據，以 NLP 斷詞分析職缺需求趨勢，作為現代工程師求職與技能規劃的參考依據。

### 核心分析問題

1. 2025–2026 台灣工程師職缺現況結構分析
2. AI / Prompt 相關技能需求佔比是否上升
3. 哪些程式語言的職缺在成長，哪些在萎縮

## 技術棧

- **語言**: Python 3.12
- **套件管理**: uv
- **HTTP 客戶端**: httpx（async）
- **HTML 解析**: BeautifulSoup4 / lxml
- **NLP 斷詞**: jieba（繁體中文）
- **資料處理**: pandas
- **報表匯出**: openpyxl（Excel .xlsx）

## 資料來源

| 來源          | URL                      | 備註             |
| ------------- | ------------------------ | ---------------- |
| 104 人力銀行  | https://www.104.com.tw/  | 台灣最大求職平台 |
| 1111 人力銀行 | https://www.1111.com.tw/ | 第二大求職平台   |

## 專案結構

```
job-scraper/
├── app/
│   ├── main.py               # 主程式入口
│   ├── config.py             # 設定（.env）
│   ├── scraper/              # 爬蟲模組（104、1111）
│   ├── parser/               # jieba 斷詞與技能提取
│   ├── processor/            # 資料清洗與統計分析
│   └── exporter/             # Excel 匯出
├── data/
│   ├── raw/                  # 原始爬取資料（JSON/CSV）
│   ├── processed/            # 處理後資料
│   └── output/               # 最終 Excel 報表
├── dicts/
│   └── tech_terms.txt        # jieba 自定義技術詞典
├── .env
└── pyproject.toml
```

## 環境設定

複製 `.env` 範本並依需求調整：

```
REQUEST_DELAY_SECONDS=2
USER_AGENT=Mozilla/5.0 ...

SEARCH_KEYWORDS=軟體工程師,後端工程師,前端工程師,全端工程師
MAX_PAGES=50
```

## 運行方式

```bash
# 安裝相依套件
uv sync

# 執行完整流程（爬取 + 分析 + 匯出）
uv run python -m app.main

# 指定單一來源
uv run python -m app.main --source 104
uv run python -m app.main --source 1111

# 略過爬取，使用已快取資料直接匯出
uv run python -m app.main --export-only
```

## 輸出格式

Excel 報表包含三個工作表：

- **原始資料**: 每筆職缺的詳細欄位（職缺名稱、公司、薪資、地點、技能等）
- **統計摘要**: 各技能、語言、框架的出現頻率
- **趨勢分析**: 按年月分組的職缺變化趨勢

## 使用規範

- 遵守各網站的 robots.txt
- 每次請求間隔至少 1–2 秒，避免對目標網站造成負擔
- 資料僅供分析研究，不作商業用途
