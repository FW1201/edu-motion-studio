"""Optional, versioned classroom extensions. Film exports keep their original clock."""

import json
import re
from fractions import Fraction
from pathlib import Path

import image_reference

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"


def arguments(cli):
    image_reference.arguments(cli)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--practice", action="store_true", help="啟用本課的互動停靠題")
    group.add_argument("--questions", type=Path, help="自訂題庫 JSON，依階段停下來作答")


def default(data):
    topic = data["topic"]
    if topic == "contours":
        start = data["value"]
        target = 300 if start < 300 else 150
        return {
            "step": 3,
            "target": target,
            "prompt": f"把等高距從 {start:g} m 改成 {target} m。同一坡面的實際坡度怎麼變？",
            "choices": ["變陡", "保持不變", "變緩"],
            "answer": 1,
            "hints": ["比較同一對地點的高差。", "", "線的數量改了。山頂高度有變嗎？"],
            "why": "高差與水平距離都沒變。等高距與比例尺相同時，才可直接用線的疏密比較坡度。",
        }
    if topic in ("ellipse", "sequence", "derivative"):
        hint = {
            "ellipse": "比一比長半軸和整條長軸。",
            "sequence": "配對後有兩份數列。",
            "derivative": "展開差商，讓 h 趨近零。",
        }[topic]
        row = next(r for r in data["rows"] if r["n"] == data["initial"])
        return {
            "step": 3,
            "prompt": row["question"],
            "answer": row["answer"],
            "hint": hint,
            "why": row["formulas"][-1],
        }
    if topic in ("quadratic", "pyramid"):
        row = next(r for r in data["rows"] if r["n"] == data["initial"])
        # Choose distractors with distinct display values, in parameter order.
        values = list(dict.fromkeys(r["display"] for r in data["rows"]))
        index = values.index(row["display"])
        start = min(max(0, index - 1), len(values) - 3)
        return {
            "step": 3,
            "prompt": row["question"],
            "choices": values[start : start + 3],
            "answer": index - start,
            "why": row["formulas"][-1],
            "hint": row["notes"][2],
        }
    prompt, options, answer, why, hint = {
        "lungs": (
            "平靜吸氣時，橫膈往哪裡移動？",
            ["上升", "下降"],
            1,
            "橫膈收縮下降，胸腔容積變大。",
            "看胸腔下緣。",
        ),
        "magnet": (
            "同一赤道面上，距離加倍，場強變成原來的幾倍？",
            None,
            "1/8",
            "場強與距離的三次方成反比。",
            "比較 2 的三次方。",
        ),
        "quake": (
            "同一測站先收到哪一種體波？",
            ["P 波", "S 波"],
            0,
            "相同路程，P 波傳得較快。",
            "比較兩種波速。",
        ),
        "reaction": (
            "每一組反應中，生成幾個 HI 分子？",
            None,
            "2",
            "兩個 H 和兩個 I 各自配對。",
            "數一數同一組的氫原子。",
        ),
    }[topic]
    return {"step": 3, "prompt": prompt, "choices": options, "answer": answer, "why": why, "hint": hint}


def configure(args, data):
    image_reference.select(args, data)
    if not (args.practice or args.questions):
        return
    bank = [default(data)] if args.practice else json.loads(args.questions.read_text(encoding="utf-8-sig"))
    if not isinstance(bank, list) or not 1 <= len(bank) <= 4:
        raise ValueError("題庫需有 1–4 題")
    frames = (
        [x["frame"] for x in data["cues"]] + [data["frames"]]
        if "cues" in data
        else [i * data["duration"] * data["fps"] // 4 for i in range(5)]
    )
    checked = []
    for q in bank:
        if not isinstance(q, dict) or set(q) - {
            "step",
            "prompt",
            "why",
            "hint",
            "choices",
            "answer",
            "hints",
            "target",
            "lowest",
        }:
            raise ValueError("題庫欄位不符")
        step = q.get("step")
        if type(step) != int or not 1 <= step <= 4 or (checked and step <= checked[-1]["step"]):
            raise ValueError("題目 step 須為 1–4，依序每階段最多一題")
        if not all(isinstance(q.get(k), str) and q[k].strip() for k in ("prompt", "why")):
            raise ValueError("請填寫題目 prompt 和解釋 why")
        if not isinstance(q.get("hint", ""), str) or type(q.get("lowest", False)) != bool:
            raise ValueError("hint 或 lowest 格式錯誤")
        if "target" in q and (
            data["topic"] != "contours"
            or type(q["target"]) not in (int, float)
            or q["target"] not in range(100, 301, 50)
            or q["target"] == data["value"]
        ):
            raise ValueError("target 限等高線課，需改為另一個有效等高距")
        options, answer = q.get("choices"), q.get("answer")
        if options is not None:
            if (
                not isinstance(options, list)
                or not 2 <= len(options) <= 6
                or not all(isinstance(x, str) and x.strip() for x in options)
                or len(set(options)) != len(options)
                or type(answer) != int
                or not 0 <= answer < len(options)
            ):
                raise ValueError("choices 或正解索引無效")
            hints = q.get("hints", [""] * len(options))
            if (
                not isinstance(hints, list)
                or len(hints) != len(options)
                or not all(isinstance(x, str) for x in hints)
            ):
                raise ValueError("hints 要與 choices 一一對應")
        else:
            if not isinstance(answer, str) or not re.fullmatch(
                r"-?\d{1,18}(?:/\d{1,18}|\.\d{1,18})?", answer
            ):
                raise ValueError("數值答案請用整數、小數或分數字串")
            if "/" in answer and not int(answer.split("/")[1]):
                raise ValueError("分母為零")
            exact = Fraction(answer)
            q["ratio"] = [str(exact.numerator), str(exact.denominator)]
        checked.append(dict(q, frame=(frames[step - 1] + frames[step] - 1) // 2))
    data["questions"] = checked


def assets(data):
    return (TEMPLATES / "practice.js").read_text(encoding="utf-8") if data.get("questions") else ""
