"""
職缺爬蟲分析主程式

用法：
    uv run python -m app.main                # 爬取全部來源
    uv run python -m app.main --source 104   # 只爬 104
    uv run python -m app.main --source 1111  # 只爬 1111
    uv run python -m app.main --export-only  # 用快取資料直接分析匯出
"""

import argparse
import asyncio
import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from app.config import settings
from app.exporter.excel import export_excel
from app.parser.skill_extractor import extract_skills
from app.processor.analyzer import run_all
from app.processor.cleaner import clean_jobs
from app.scraper.base import BaseScraper
from app.scraper.job104 import Job104Scraper
from app.scraper.job1111 import Job1111Scraper

_RAW_DIR = Path(__file__).parent.parent / "data" / "raw"
_PROCESSED_DIR = Path(__file__).parent.parent / "data" / "processed"


# ── 爬取 ──────────────────────────────────────────────────────────────────────

async def _run_scraper(scraper: BaseScraper) -> list[dict]:
    async with scraper:
        return await scraper.scrape_all()


async def scrape(source: str | None) -> list[dict]:
    """爬取職缺資料，104 與 1111 同時並發。"""
    tasks = []
    if source in (None, "104"):
        tasks.append(_run_scraper(Job104Scraper()))
    if source in (None, "1111"):
        tasks.append(_run_scraper(Job1111Scraper()))

    results = await asyncio.gather(*tasks)
    return [job for jobs in results for job in jobs]


def save_raw(jobs: list[dict]) -> Path:
    _RAW_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"raw_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    path = _RAW_DIR / filename
    path.write_text(json.dumps(jobs, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[儲存] 原始資料：{path}（{len(jobs)} 筆）")
    return path


def load_latest_raw() -> list[dict]:
    """載入最新一筆快取原始資料。"""
    raws = sorted(_RAW_DIR.glob("raw_*.json"), reverse=True)
    if not raws:
        raise FileNotFoundError("找不到快取資料，請先執行爬蟲（不加 --export-only）")
    path = raws[0]
    print(f"[載入] 使用快取：{path}")
    return json.loads(path.read_text(encoding="utf-8"))


# ── 處理 ──────────────────────────────────────────────────────────────────────

def process(jobs: list[dict]) -> pd.DataFrame:
    print(f"[處理] 開始解析技能（共 {len(jobs)} 筆）...")
    enriched = [extract_skills(j) for j in jobs]
    cleaned = clean_jobs(enriched)

    _PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    proc_path = _PROCESSED_DIR / f"processed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    proc_path.write_text(json.dumps(cleaned, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[儲存] 處理後資料：{proc_path}")

    return pd.DataFrame(cleaned)


# ── 主流程 ────────────────────────────────────────────────────────────────────

async def main(source: str | None, export_only: bool) -> None:
    print("=" * 60)
    print("工程師職缺爬蟲分析")
    print(f"關鍵字：{', '.join(settings.keyword_list)}")
    print(f"最大頁數：{settings.max_pages}")
    print("=" * 60)

    if export_only:
        jobs = load_latest_raw()
    else:
        # 透過非同步的方式去爬取多個網站
        jobs = await scrape(source)
        if not jobs:
            print("[錯誤] 未爬取到任何資料，請確認網路連線或調整設定。")
            return
        save_raw(jobs)

    df = process(jobs)
    analysis = run_all(df)

    # 印出摘要
    s = analysis["summary"]
    print("\n── 分析摘要 ──")
    print(f"  職缺總數：{s['total_jobs']:,}")
    print(f"  AI 技能需求：{s['ai_skill_required']:,} ({s['ai_skill_ratio']:.1%})")
    print(f"  遠端工作：{s['wfh_available']:,} ({s['wfh_ratio']:.1%})")

    lang_df = analysis["language_stats"].head(10)
    print("\n  程式語言 Top 10：")
    for _, row in lang_df.iterrows():
        print(f"    {row['programming_language']:<15} {row['count']:>5} 筆  ({row['ratio']:.1%})")

    output_path = export_excel(df, analysis)
    print(f"\n[完成] 報表：{output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="職缺爬蟲分析工具")
    parser.add_argument(
        "--source",
        choices=["104", "1111"],
        default=None,
        help="指定爬取來源（預設：全部）",
    )
    parser.add_argument(
        "--export-only",
        action="store_true",
        default=False,
        help="跳過爬蟲，使用最新快取資料直接分析匯出",
    )
    args = parser.parse_args()
    asyncio.run(main(source=args.source, export_only=args.export_only))
