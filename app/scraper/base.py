import asyncio
import time
from abc import ABC, abstractmethod
from typing import Any

import httpx

from app.config import settings


class BaseScraper(ABC):
    """所有爬蟲的基底類別，處理共用的 HTTP 請求與 rate limiting。"""

    SOURCE_NAME: str = ""

    def __init__(self) -> None:
        self._last_request_time: float = 0.0
        self._client: httpx.AsyncClient | None = None

    @property
    def headers(self) -> dict[str, str]:
        return {
            "User-Agent": settings.user_agent,
            "Accept": "application/json, text/html,application/xhtml+xml,*/*",
            "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }

    async def __aenter__(self) -> "BaseScraper":
        self._client = httpx.AsyncClient(
            headers=self.headers,
            timeout=30.0,
            follow_redirects=True,
        )
        return self

    async def __aexit__(self, *args: Any) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None

    async def _wait_rate_limit(self) -> None:
        """確保每次請求之間保持設定的間隔時間。"""
        elapsed = time.monotonic() - self._last_request_time
        wait = settings.request_delay_seconds - elapsed
        if wait > 0:
            await asyncio.sleep(wait)

    async def get(self, url: str, **kwargs: Any) -> httpx.Response:
        await self._wait_rate_limit()
        assert self._client is not None, "必須在 async with 內使用"
        response = await self._client.get(url, **kwargs)
        self._last_request_time = time.monotonic()
        response.raise_for_status()
        return response

    @abstractmethod
    async def fetch_jobs(self, keyword: str, page: int) -> list[dict]:
        """爬取單頁職缺列表，回傳原始職缺資料列表。"""
        ...

    async def scrape_keyword(self, keyword: str) -> list[dict]:
        """爬取某關鍵字的所有分頁。"""
        all_jobs: list[dict] = []
        print(f"[{self.SOURCE_NAME}] 開始爬取關鍵字：{keyword}")

        for page in range(1, settings.max_pages + 1):
            try:
                jobs = await self.fetch_jobs(keyword, page)
                if not jobs:
                    print(f"[{self.SOURCE_NAME}] {keyword} 第 {page} 頁無資料，停止")
                    break
                all_jobs.extend(jobs)
                print(f"[{self.SOURCE_NAME}] {keyword} 第 {page} 頁：{len(jobs)} 筆")
            except httpx.HTTPStatusError as e:
                print(f"[{self.SOURCE_NAME}] HTTP 錯誤 {e.response.status_code}，停止")
                break
            except Exception as e:
                print(f"[{self.SOURCE_NAME}] 第 {page} 頁發生錯誤：{e}，停止")
                break

        return all_jobs

    async def scrape_all(self) -> list[dict]:
        """爬取所有關鍵字。"""
        all_jobs: list[dict] = []
        seen_ids: set[str] = set()

        for keyword in settings.keyword_list:
            jobs = await self.scrape_keyword(keyword)
            for job in jobs:
                job_id = str(job.get("job_id", ""))
                if job_id and job_id in seen_ids:
                    continue
                if job_id:
                    seen_ids.add(job_id)
                all_jobs.append(job)

        print(f"[{self.SOURCE_NAME}] 共爬取 {len(all_jobs)} 筆（去重後）")
        return all_jobs
