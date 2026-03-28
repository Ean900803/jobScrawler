from pathlib import Path
import jieba

_DICT_PATH = Path(__file__).parent.parent.parent / "dicts" / "tech_terms.txt"
_initialized = False


def init_jieba() -> None:
    """載入自定義技術詞典，確保技術名詞不被切錯。只初始化一次。"""
    global _initialized
    if _initialized:
        return

    jieba.setLogLevel("ERROR")  # 關閉 jieba 預設的 log 輸出

    if _DICT_PATH.exists():
        jieba.load_userdict(str(_DICT_PATH))
    else:
        raise FileNotFoundError(f"找不到技術詞典：{_DICT_PATH}")

    _initialized = True
