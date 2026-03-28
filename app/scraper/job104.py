from datetime import datetime
from typing import Any

from app.scraper.base import BaseScraper

_SEARCH_API = "https://www.104.com.tw/jobs/search/api/jobs"
_REFERER = "https://www.104.com.tw/jobs/search/"

_PERIOD_MAP = {
    0: "不拘",
    1: "1年以下",
    2: "1–3年",
    3: "3–5年",
    4: "5–10年",
    5: "10年以上",
}


class Job104Scraper(BaseScraper):
    SOURCE_NAME = "104"

    @property
    def headers(self) -> dict[str, str]:
        base = super().headers
        base["Referer"] = _REFERER
        return base

    async def fetch_jobs(self, keyword: str, page: int) -> list[dict]:
        params = {
            "keyword": keyword,
            "order":   "15",   # 最新刊登
            "asc":     "0",
            "s9":      "1",    # 只顯示有效職缺
            "ro":      "0",
            "page":    str(page),
            "rows":    "20",
        }
        resp = await self.get(_SEARCH_API, params=params)
        data = resp.json()

        jobs_raw: list[dict] = data.get("data", [])
        if not isinstance(jobs_raw, list) or not jobs_raw:
            return []

        # 確認還有更多頁
        pagination = data.get("metadata", {}).get("pagination", {})
        last_page = pagination.get("lastPage", 1)
        if page > last_page:
            return []

        return [self._parse_item(item, keyword) for item in jobs_raw]

    def _parse_item(self, item: dict[str, Any], keyword: str) -> dict:
        # 薪資
        salary_low  = item.get("salaryLow", 0) or 0
        salary_high = item.get("salaryHigh", 0) or 0
        if salary_low and salary_high:
            salary_range = f"{salary_low:,}–{salary_high:,}"
        elif salary_low:
            salary_range = f"{salary_low:,}+"
        else:
            salary_range = "面議"

        # 刊登日期：格式 "20260326"（YYYYMMDD）
        appear_date: str = str(item.get("appearDate", ""))
        try:
            dt = datetime.strptime(appear_date, "%Y%m%d")
            year, month = dt.year, dt.month
        except (ValueError, TypeError):
            now = datetime.now()
            year, month = now.year, now.month

        # pcSkills 欄位含技術標籤
        pc_skills: list[str] = [
            s["description"] for s in item.get("pcSkills", [])
            if isinstance(s, dict) and s.get("description")
        ]

        # remoteWorkType > 0 表示支援遠端
        remote = item.get("remoteWorkType", 0) or 0
        wfh_hint = "遠端工作" if remote > 0 else ""

        # 年資
        period_code = item.get("period", 0) or 0
        experience = _PERIOD_MAP.get(period_code, "不拘")

        return {
            "source":              "104",
            "job_id":              str(item.get("jobNo", "")),
            "job_title":           item.get("jobName", ""),
            "company_name":        item.get("custName", ""),
            "salary_range":        salary_range,
            "address":             item.get("jobAddrNoDesc", "") or item.get("jobAddress", ""),
            "industry":            item.get("coIndustryDesc", ""),
            "experience_required": experience,
            "year":                year,
            "month":               month,
            # description 作為主要描述，加上 pcSkills 強化技能偵測
            "raw_description":     item.get("description", "") + " " + " ".join(pc_skills) + " " + wfh_hint,
            "tags":                pc_skills,
            "search_keyword":      keyword,
            "scraped_at":          datetime.now().isoformat(),
        }
