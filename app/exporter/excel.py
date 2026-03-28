import re
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

# openpyxl 不允許的字元（控制字元 0x00–0x1F，排除 \t \n \r）
_ILLEGAL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def _sanitize(value: Any) -> Any:
    """移除 openpyxl 不允許的控制字元。"""
    if isinstance(value, str):
        return _ILLEGAL_CHARS_RE.sub("", value)
    return value
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

_OUTPUT_DIR = Path(__file__).parent.parent.parent / "data" / "output"

# 欄位順序（輸出到原始資料 sheet）
_RAW_COLUMNS = [
    "source",
    "job_title",
    "company_name",
    "salary_range",
    "address",
    "industry",
    "experience_required",
    "year",
    "month",
    "programming_language",
    "framework",
    "if_need_ai_skill",
    "if_wfh",
    "raw_description",
    "scraped_at",
]

_HEADER_FILL = PatternFill("solid", fgColor="2F5496")
_HEADER_FONT = Font(color="FFFFFF", bold=True)
_ALT_FILL    = PatternFill("solid", fgColor="DCE6F1")


def _style_sheet(ws: Any, freeze_row: int = 1) -> None:
    """套用表頭樣式、凍結列、自動欄寬。"""
    # 表頭樣式
    for cell in ws[1]:
        cell.fill = _HEADER_FILL
        cell.font = _HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # 交替列底色
    for i, row in enumerate(ws.iter_rows(min_row=2), start=2):
        if i % 2 == 0:
            for cell in row:
                cell.fill = _ALT_FILL

    # 凍結表頭
    ws.freeze_panes = ws.cell(row=freeze_row + 1, column=1)

    # 自動欄寬（最多 60）
    for col in ws.columns:
        max_len = max(
            (len(str(cell.value or "")) for cell in col),
            default=10,
        )
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(max_len + 4, 60)


def _df_to_export(df: pd.DataFrame) -> pd.DataFrame:
    """將 list 欄位轉成逗號字串，方便 Excel 顯示。"""
    out = df.copy()
    for col in ["programming_language", "framework"]:
        if col in out.columns:
            out[col] = out[col].apply(
                lambda v: ", ".join(v) if isinstance(v, list) else (v or "")
            )
    # 只保留定義的欄位（若存在）
    cols = [c for c in _RAW_COLUMNS if c in out.columns]
    out = out[cols]
    # 移除 openpyxl 不允許的控制字元
    return out.map(_sanitize)


def export_excel(df: pd.DataFrame, analysis: dict) -> Path:
    """
    匯出 Excel 報表，包含：
    - 原始資料
    - 統計摘要
    - 程式語言排行
    - 框架排行
    - 月趨勢
    - 語言月趨勢
    - 城市分布
    - 產業分布
    """
    _OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"job_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    output_path = _OUTPUT_DIR / filename

    # 預先準備資料（避免在 ExcelWriter context 內拋錯導致空白 workbook）
    raw_df = _df_to_export(df)

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        # Sheet 1：原始資料
        raw_df.to_excel(writer, sheet_name="原始資料", index=False)

        # Sheet 2：統計摘要
        summary = analysis["summary"]
        summary_rows = [
            ("指標", "數值"),
            ("職缺總數", summary["total_jobs"]),
            ("需要 AI 技能職缺數", summary["ai_skill_required"]),
            ("AI 技能需求比例", f"{summary['ai_skill_ratio']:.1%}"),
            ("支援遠端工作職缺數", summary["wfh_available"]),
            ("遠端工作比例", f"{summary['wfh_ratio']:.1%}"),
        ]
        for source, count in summary.get("sources", {}).items():
            summary_rows.append((f"來源：{source}", count))
        summary_rows += [
            ("最早職缺日期", summary["date_range"]["earliest"]),
            ("最新職缺日期", summary["date_range"]["latest"]),
        ]
        pd.DataFrame(summary_rows, columns=["指標", "數值"]).to_excel(
            writer, sheet_name="統計摘要", index=False
        )

        # Sheet 3：程式語言排行
        analysis["language_stats"].to_excel(writer, sheet_name="程式語言排行", index=False)

        # Sheet 4：框架排行
        analysis["framework_stats"].to_excel(writer, sheet_name="框架排行", index=False)

        # Sheet 5：月趨勢
        analysis["monthly_trend"].to_excel(writer, sheet_name="月趨勢", index=False)

        # Sheet 6：語言月趨勢
        analysis["language_monthly"].to_excel(writer, sheet_name="語言月趨勢", index=False)

        # Sheet 7：城市分布
        analysis["city_stats"].to_excel(writer, sheet_name="城市分布", index=False)

        # Sheet 8：產業分布
        analysis["industry_stats"].to_excel(writer, sheet_name="產業分布", index=False)

    # 套用樣式（openpyxl post-process）
    wb = load_workbook(output_path)
    for ws in wb.worksheets:
        _style_sheet(ws)
    wb.save(output_path)

    print(f"[匯出] 報表儲存至：{output_path}")
    return output_path
