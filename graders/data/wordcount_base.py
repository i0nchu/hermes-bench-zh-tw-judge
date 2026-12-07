"""字數計算工具（評分使用相同邏輯）。

規則：移除 Markdown 語法（標題符號、粗斜體符號、行內程式碼符號、引用符號、清單符號、
表格分隔線、連結網址）與所有空白後，剩下的每個字元算 1 字（中文字、英數字、標點皆算）。

用法：python wordcount.py client_email.md tech_postmortem.md
"""
import re
import sys
from pathlib import Path


def count_chars(text: str) -> int:
    text = re.sub(r"```.*?```", "", text, flags=re.S)                 # 程式碼區塊
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)            # 圖片
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)             # 連結只留文字
    text = re.sub(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$", "", text, flags=re.M)  # 表格分隔
    text = re.sub(r"^\s{0,3}#{1,6}\s*", "", text, flags=re.M)        # 標題
    text = re.sub(r"^\s*>\s?", "", text, flags=re.M)                  # 引用
    text = re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", text, flags=re.M)    # 清單
    text = re.sub(r"^\s*(-{3,}|\*{3,}|_{3,})\s*$", "", text, flags=re.M)  # 分隔線
    text = text.replace("|", "")
    text = re.sub(r"(\*\*|__|\*|`)", "", text)
    text = re.sub(r"\s+", "", text)
    return len(text)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        print(f"{name}\t{count_chars(Path(name).read_text(encoding='utf-8'))}")
