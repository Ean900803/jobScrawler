import re
from datetime import datetime

# 語言名稱標準化對應表（別名 → 標準名稱）
_LANG_NORMALIZE: dict[str, str] = {
    "js":         "JavaScript",
    "javascript": "JavaScript",
    "ts":         "TypeScript",
    "typescript": "TypeScript",
    "golang":     "Go",
    "go lang":    "Go",
    "csharp":     "C#",
    "c sharp":    "C#",
    "cpp":        "C++",
    "c plus plus": "C++",
}

# 地點清洗：移除多餘空白、統一縣市名稱
_CITY_NORMALIZE: dict[str, str] = {
    "台北": "台北市",
    "臺北": "台北市",
    "新北": "新北市",
    "桃園": "桃園市",
    "台中": "台中市",
    "臺中": "台中市",
    "台南": "台南市",
    "臺南": "台南市",
    "高雄": "高雄市",
    "新竹": "新竹市",
    "苗栗": "苗栗縣",
    "彰化": "彰化縣",
    "南投": "南投縣",
    "雲林": "雲林縣",
    "嘉義": "嘉義市",
    "屏東": "屏東縣",
    "宜蘭": "宜蘭縣",
    "花蓮": "花蓮縣",
    "台東": "台東縣",
    "臺東": "台東縣",
    "澎湖": "澎湖縣",
    "金門": "金門縣",
    "連江": "連江縣",
    "基隆": "基隆市",
    "竹北": "新竹縣",
}


def normalize_language(lang: str) -> str:
    return _LANG_NORMALIZE.get(lang.lower(), lang)


def normalize_city(address: str) -> str:
    if not address:
        return ""
    address = re.sub(r"\s+", " ", address.strip())
    for short, full in _CITY_NORMALIZE.items():
        if address.startswith(short) and not address.startswith(full):
            return full + address[len(short):]
    return address


def clean_job(job: dict) -> dict:
    """清洗單筆職缺資料。"""
    # 標準化語言名稱
    langs = [normalize_language(l) for l in job.get("programming_language", [])]
    # 去重並保持順序
    seen: set[str] = set()
    deduped_langs: list[str] = []
    for l in langs:
        if l not in seen:
            seen.add(l)
            deduped_langs.append(l)

    # 地點標準化
    address = normalize_city(job.get("address", ""))

    # 年份修正：若爬取失敗給當年
    year = job.get("year", 0)
    month = job.get("month", 0)
    now = datetime.now()
    if not year:
        year = now.year
    if not month or not (1 <= month <= 12):
        month = now.month

    return {
        **job,
        "programming_language": deduped_langs,
        "address":              address,
        "year":                 year,
        "month":                month,
    }


def clean_jobs(jobs: list[dict]) -> list[dict]:
    return [clean_job(j) for j in jobs]
