"""Compare local page segmentation modes without filling in missing textbook facts."""

import re
import subprocess
import unicodedata


def numbers(text):
    normalized = unicodedata.normalize("NFKC", text).replace("−", "-")
    return re.findall(r"[+-]?\d+(?:[.,/]\d+)*", normalized)


def recognize(pixels, lang):
    def scan(mode):
        job = subprocess.run(
            ["tesseract", "stdin", "stdout", "-l", lang, "--psm", str(mode)],
            input=pixels,
            check=False,
            capture_output=True,
            timeout=90,
        )
        if job.returncode:
            raise ValueError("本機 OCR 失敗，核對語言包。" + job.stderr.decode(errors="replace")[:300])
        return job.stdout.decode().strip()

    text = scan(3)
    if len(text) >= 24 and not re.search(r"[\d=＝+−±≥≤√∑]|\ufffd", text):
        return text, None
    alternate = scan(6)
    if alternate == text:
        return text, None
    first, second = numbers(text), numbers(alternate)
    return text, {
        "alternate": alternate,
        "numbers": first,
        "alternate_numbers": second,
        "numbers_differ": first != second,
    }


def warning(review):
    if review["numbers_differ"]:
        return "兩次 OCR 的數值或順序不同。逐一比對原圖，不可自動補值。"
    return "兩次 OCR 文字不同。核對原圖的符號、單位與閱讀順序。"
