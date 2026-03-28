from datetime import datetime
import re

from app.scraper.base import BaseScraper

_SEARCH_API = "https://www.1111.com.tw/api/v1/search/jobs/"
_REFERER    = "https://www.1111.com.tw/"

_EXPERIENCE_MAP = {
    "0": "不拘",
    "1": "1年以下",
    "2": "1–2年",
    "3": "2–3年",
    "4": "3–4年",
    "5": "4–5年",
    "6": "5–7年",
    "7": "7–10年",
    "8": "10年以上",
}


class Job1111Scraper(BaseScraper):
    SOURCE_NAME = "1111"

    @property
    def headers(self) -> dict[str, str]:
        base = super().headers
        base["Referer"] = _REFERER
        base["Accept"]  = "application/json"
        return base

    async def fetch_jobs(self, keyword: str, page: int) -> list[dict]:
        params = {
            "page":                   str(page),
            "fromOffset":             str((page - 1) * 30),
            "sortBy":                 "ab",
            "sortOrder":              "desc",
            "keyword":                keyword,
            "isSyncedRecommendJobs":  "false",
        }
        resp = await self.get(_SEARCH_API, params=params)
        data = resp.json()

        hits: list[dict] = data.get("result", {}).get("hits", [])
        if not hits:
            return []

        pagination = data.get("result", {}).get("pagination", {})
        total_page = pagination.get("totalPage", 1)
        if page > total_page:
            return []

        return [self._parse_item(item, keyword) for item in hits]

    def _parse_item(self, item: dict, keyword: str) -> dict:
        # 刊登日期：格式 "2026/03/24 17:08:01"
        update_at: str = item.get("updateAt", "")
        try:
            dt = datetime.strptime(update_at[:10], "%Y/%m/%d")
            year, month = dt.year, dt.month
        except (ValueError, TypeError):
            now = datetime.now()
            year, month = now.year, now.month

        # 年資
        exp_code = str(item.get("require", {}).get("experience", "0"))
        experience = _EXPERIENCE_MAP.get(exp_code, "不拘")

        return {
            "source":              "1111",
            "job_id":              str(item.get("jobId", "")),
            "job_title":           item.get("title", ""),
            "company_name":        item.get("companyName", ""),
            "salary_range":        item.get("salary", "面議"),
            "address":             item.get("workCity", {}).get("name", ""),
            "industry":            item.get("industry", {}).get("name", ""),
            "experience_required": experience,
            "year":                year,
            "month":               month,
            "raw_description":     item.get("description", ""),
            "tags":                [],
            "search_keyword":      keyword,
            "scraped_at":          datetime.now().isoformat(),
        }
