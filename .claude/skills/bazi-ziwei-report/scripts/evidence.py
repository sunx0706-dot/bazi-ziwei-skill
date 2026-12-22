"""报告引用指向仓库底本行号。行号给出取法的上下文，分值由项目规定。"""
import re

BOOKS = {"z":"子平真诠", "d":"滴天髓阐微", "q":"穷通宝鉴", "s":"三命通会"}


def citations(*keys):
    return [dict(book=k[0], line=int(k[1:]), label=f"《{BOOKS[k[0]]}》{k[1:]} 行")
            for k in dict.fromkeys(keys)]


def source_text(row):
    return "、".join(ref["label"] for ref in row["refs"])


def natal_evidence(dims, defects, season, calculations):
    q = f"q{season['line']}"
    refs = {"A1":("z288","z312"), "A2":("z290","z387"), "B1":("z264",),
            "B2":("d1249","d1251"), "C1":("z290","z448"), "D1":(q,"q91") if q=="q85" else (q,),
            "E1":("z264","z574")}
    for dim in dims:
        for row in dim["rows"]:
            if row["code"] in ("E5", "E6"):
                continue  # 分档与引文由 ordinary_quality 生成。
            row["calculation"] = calculations[row["code"]]
            row["refs"] = citations(*refs[row["code"]])
    for row in defects:
        # 保留原有的段落范围。对项目自定冲表不补造古籍引文。
        keys = []
        for book, numbers in re.findall(r"《([^》]+)》([^《]+)", row["source"]):
            key = next(k for k,v in BOOKS.items() if v == book)
            for start in re.findall(r"(?:^|、)\s*(\d+)", numbers):
                keys.append(key+start)
        if "刑" in row["title"]:
            keys = ["s2279" if "自刑" in row["title"] else "s2235", "s2289", "z273"]
        if row["code"].startswith("P"):
            keys.extend(("z301","z305"))
        row["refs"] = citations(*keys)
        row["calculation"] = f"原扣 {row['gross']} − 救应 {row['relief']} = 实扣 {-row['points']}"
