"""《穷通宝鉴》原文件行号及优先核对的干。条件复杂或仅有季节总论时只索引。"""
from functools import lru_cache
from pathlib import Path

MONTHS = "寅卯辰巳午未申酉戌亥子丑"
# 按寅至丑排列。首字为本表先查项，其余只作辅助核对。* 表示不直接计分。
INDEX = {
    "甲": "47丙癸 59庚* 61庚壬 77癸丁 85癸丁庚 85丁庚 119丁庚 121丁丙庚 135丁壬癸 157庚丁丙 165丁庚丙 173庚丁",
    "乙": "185丙癸 191丙癸 201癸丙 219癸丙 225癸丙* 231丙癸* 253己丙* 261癸丙* 275癸 283丙戊 287丙 295丙*",
    "丙": "327壬庚 374壬 399壬甲 413壬 441壬庚 467壬庚 496壬 513壬 539甲壬 570庚戊壬* 588壬戊 614壬甲",
    "丁": "653庚 678庚甲 702甲庚 712庚甲 731壬庚* 769甲壬 822甲庚 795甲丙庚 795甲庚 883甲庚* 881戊* 883甲庚*",
    "戊": "933丙甲癸 933丙甲癸 933甲丙癸 977甲丙癸 998壬甲 1008癸丙甲 1037丙癸甲 1057丙癸 1065甲癸* 1104甲丙 1126丙甲 1126丙甲",
    "己": "1157丙 1165甲癸 1188丙癸甲 1215癸丙* 1215癸丙* 1215癸丙* 1251癸丙 1251癸丙 1263甲癸丙* 1282丙甲* 1282丙甲* 1282丙甲*",
    "庚": "1325丙甲 1350丁甲 1383甲丁 1406壬戊丙 1416壬癸 1422丁甲 1450丁甲 1458丁甲丙 1484甲壬 1511丁丙甲 1528丁甲丙 1552丙丁甲",
    "辛": "1580己壬 1590壬甲 1628壬甲 1638壬 1650己壬* 1662壬庚 1684壬 1692壬 1724壬甲 1757壬丙 1763壬丙* 1771丙壬",
    "壬": "1817庚 1833戊辛* 1843甲庚 1858壬辛 1884癸庚 1901辛癸甲* 1913戊丁 1939甲庚 1966甲丙 1982戊 1999戊丙 2020丙甲",
    "癸": "2040辛庚丙 2044庚辛 2064丙辛甲* 2094辛庚 2098庚辛* 2104庚辛* 2120丁甲 2140辛丙 2155辛 2173庚辛* 2190丙 2200丙",
}
NOTES = {
    "乙午":"上下半月有别，另看金水多寡", "乙酉":"秋分前后取法不同",
    "乙申":"另读第255行，癸透丙藏庚少可不用己", "乙丑":"本底本缺明确十二月专条",
    "丁午":"须辨火局、水透和丁壬合", "丁子":"须先辨从杀条件，兼看第883行",
    "丙亥":"木、水、火旺分别有不同取法", "癸辰":"清明、谷雨分段", "癸未":"上下半月另论",
    "庚午":"壬优先，癸次之，另查戊己制水和火局", "庚未":"支会土局时另查第1424行",
    "甲午":"另读第91行，木盛、庚盛先后有别", "甲未":"另读第91行，木盛、庚盛先后有别",
    "庚巳":"另读第1410至1412行，支成金局另论", "丁巳":"另查癸水伤丁与壬水制丙",
}


@lru_cache(maxsize=1)
def book():
    path = Path(__file__).resolve().parents[1] / "references/qiongtong_baojian.md"
    return path.read_text(encoding="utf-8").splitlines()


def lookup(dm, month):
    item = INDEX[dm].split()[MONTHS.index(month)]
    line = int("".join(c for c in item if c.isdecimal()))
    targets = item[len(str(line)):].rstrip("*")
    return line, targets, item.endswith("*"), book()[line-1]


def climate(dm, month, stems, branches, hide, elements):
    line, targets, hold, _ = lookup(dm, month)
    primary = targets[0]
    visible = stems[:2] + stems[3:]
    hidden = "".join(hide[z] for z in branches)
    root = any(elements[g] == elements[primary] for g in hidden)
    state = "透且有同类根" if primary in visible and root else (
        "透而无根" if primary in visible else "支藏" if primary in hidden else "未见")
    notes = NOTES.get(dm+month, "")
    # 不把存在替代方案、制约条件或明确的条件分歧当作缺用。
    substitute = any(g in hidden or g in visible for g in targets[1:])
    if dm+month == "庚午" and (set(visible) & set("戊己") or set("寅午戌") <= set(branches) or set("巳午未") <= set(branches)):
        hold = True
    if dm+month == "庚未":
        if {"丁","癸"} <= set(visible):
            hold, notes = True, "丁癸并透，须辨第1422行所说的癸伤丁"
        if set("辰戌丑未") <= set(branches):
            hold, notes = True, "四库齐见，须核第1424行土局甲先丁后是否适用"
    if dm+month == "庚巳" and set("巳酉丑") <= set(branches):
        hold = True
    if dm+month == "丁巳" and "癸" in visible:
        hold = True
    if dm+month in ("甲午", "甲未") and (
            sum(g in "甲乙" for g in hidden+''.join(visible)) >= 3 or visible.count("庚") >= 2):
        hold = True
    if hold:
        change = 0
        detail = (notes or "季节合论、并用或另有前提") + "，本项留待复核"
    else:
        change = {"透且有同类根":10, "透而无根":7, "支藏":4, "未见":0}[state]
        detail = f"先查{primary}，{state}"
        if targets[1:]:
            detail += "，另查" + "、".join(g + ("透" if g in visible else "藏" if g in hidden else "未见") for g in targets[1:])
        if notes:
            detail += "。" + notes
    return dict(line=line, targets=targets, hold=hold, primary=primary, state=state,
                points=change, detail=detail, missing=not hold and state=="未见" and not substitute)
