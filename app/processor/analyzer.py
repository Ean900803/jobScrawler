from collections import Counter, defaultdict

import pandas as pd


def _explode_list_col(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """將 list 欄位展開成多行（每個元素一行）。"""
    return (
        df[[col]]
        .explode(col)
        .dropna(subset=[col])
        .query(f"{col} != ''")
    )


# ── 核心分析 ─────────────────────────────────────────────────────────────────

def summary_stats(df: pd.DataFrame) -> dict:
    """回傳整體統計摘要。"""
    total = len(df)
    ai_count = int(df["if_need_ai_skill"].sum())
    wfh_count = int(df["if_wfh"].sum())

    return {
        "total_jobs": total,
        "ai_skill_required": ai_count,
        "ai_skill_ratio": round(ai_count / total, 4) if total else 0,
        "wfh_available": wfh_count,
        "wfh_ratio": round(wfh_count / total, 4) if total else 0,
        "sources": df["source"].value_counts().to_dict(),
        "date_range": {
            "earliest": f"{int(df['year'].min())}/{int(df['month'].min()):02d}" if total else "",
            "latest":   f"{int(df['year'].max())}/{int(df['month'].max()):02d}" if total else "",
        },
    }


def language_stats(df: pd.DataFrame) -> pd.DataFrame:
    """程式語言需求次數排名。"""
    lang_df = _explode_list_col(df, "programming_language")
    counts = lang_df["programming_language"].value_counts().reset_index()
    counts.columns = ["programming_language", "count"]
    counts["ratio"] = (counts["count"] / len(df)).round(4)
    return counts


def framework_stats(df: pd.DataFrame) -> pd.DataFrame:
    """框架需求次數排名。"""
    fw_df = _explode_list_col(df, "framework")
    counts = fw_df["framework"].value_counts().reset_index()
    counts.columns = ["framework", "count"]
    counts["ratio"] = (counts["count"] / len(df)).round(4)
    return counts


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    """每月職缺數量 + AI 需求比例趨勢。"""
    grouped = (
        df.groupby(["year", "month"])
        .agg(
            total_jobs=("job_id", "count"),
            ai_jobs=("if_need_ai_skill", "sum"),
            wfh_jobs=("if_wfh", "sum"),
        )
        .reset_index()
        .sort_values(["year", "month"])
    )
    grouped["ai_ratio"] = (grouped["ai_jobs"] / grouped["total_jobs"]).round(4)
    grouped["wfh_ratio"] = (grouped["wfh_jobs"] / grouped["total_jobs"]).round(4)
    grouped["year_month"] = grouped["year"].astype(str) + "/" + grouped["month"].apply(lambda m: f"{int(m):02d}")
    return grouped


def language_monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    """各程式語言每月職缺數量（展開後 groupby）。"""
    lang_df = _explode_list_col(df.assign(ym=df["year"].astype(str) + "/" + df["month"].apply(lambda m: f"{int(m):02d}")), "programming_language")
    lang_df = lang_df.join(df[["year", "month"]].rename(lambda x: x, axis=1), how="left")

    # 重新展開並加入 year/month
    expanded = df[["year", "month", "programming_language"]].copy()
    expanded = expanded.explode("programming_language").dropna(subset=["programming_language"])
    expanded = expanded[expanded["programming_language"] != ""]

    grouped = (
        expanded.groupby(["year", "month", "programming_language"])
        .size()
        .reset_index(name="count")
        .sort_values(["year", "month", "count"], ascending=[True, True, False])
    )
    grouped["year_month"] = grouped["year"].astype(str) + "/" + grouped["month"].apply(lambda m: f"{int(m):02d}")
    return grouped


def city_stats(df: pd.DataFrame) -> pd.DataFrame:
    """工作地點分布。"""
    def extract_city(addr: str) -> str:
        if not addr:
            return "未知"
        # 取前 3 字（通常是縣市名）
        return addr[:3] if len(addr) >= 3 else addr

    city_series = df["address"].apply(extract_city)
    counts = city_series.value_counts().reset_index()
    counts.columns = ["city", "count"]
    counts["ratio"] = (counts["count"] / len(df)).round(4)
    return counts


def industry_stats(df: pd.DataFrame) -> pd.DataFrame:
    """產業別分布。"""
    counts = df["industry"].fillna("未知").replace("", "未知").value_counts().reset_index()
    counts.columns = ["industry", "count"]
    counts["ratio"] = (counts["count"] / len(df)).round(4)
    return counts


def run_all(df: pd.DataFrame) -> dict:
    """執行所有分析，回傳結果字典。"""
    return {
        "summary":               summary_stats(df),
        "language_stats":        language_stats(df),
        "framework_stats":       framework_stats(df),
        "monthly_trend":         monthly_trend(df),
        "language_monthly":      language_monthly_trend(df),
        "city_stats":            city_stats(df),
        "industry_stats":        industry_stats(df),
    }
