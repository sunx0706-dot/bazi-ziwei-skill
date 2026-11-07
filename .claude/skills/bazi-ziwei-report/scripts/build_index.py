#!/usr/bin/env python3
"""从 references/ 下的古籍全文生成：
  references/topic_index.md  主题索引（篇章标题 → 主题）
  references/cases.json      古籍命例库（四柱 + 出处 + 上下文）
用法：python3 build_index.py   （在 skill 目录任意位置运行均可）
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "references")
GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"

BOOKS = [  # 文件, 书名, 是否参与命例抽取
    ("ziping_zhenquan.md", "子平真诠", True),
    ("ditiansui_chanwei.md", "滴天髓阐微", True),
    ("qiongtong_baojian.md", "穷通宝鉴", True),
    ("sanming_tonghui.md", "三命通会", True),
    ("yuanhai_ziping.md", "渊海子平", True),
    ("ziwei_quanshu_j1_j3.md", "紫微斗数全书卷一卷三", False),
    ("ziwei_palaces.md", "紫微斗数全书卷二", False),
]

TOPICS = {
    "格局用神": ["格", "用神", "相神", "成败", "救应", "纯杂", "顺逆", "真神", "假神", "清气", "浊气"],
    "旺衰中和": ["旺", "衰", "强弱", "中和", "得时", "失时", "生死", "长生", "根"],
    "调候寒暖": ["寒暖", "燥湿", "气候", "调候", "三春", "三夏", "三秋", "三冬", "月"],
    "月令司令": ["月令", "人元", "司事", "司令", "节气", "提纲", "杂气"],
    "刑冲合会": ["刑", "冲", "合", "会", "害", "破", "墓库", "通关", "化"],
    "十神": ["官", "杀", "煞", "印", "财", "食神", "伤官", "比", "劫", "刃", "禄"],
    "六亲婚姻": ["六亲", "妻", "夫", "子", "女命", "父母", "兄弟", "宫分"],
    "行运流年": ["运", "岁", "流年", "太岁", "小运", "限"],
    "神煞": ["神煞", "贵人", "驿马", "桃花", "咸池", "华盖", "空亡", "魁罡", "天德", "月德", "孤", "寡", "亡神", "劫煞", "星辰"],
    "性情疾病": ["性情", "疾病", "寿", "夭", "形象"],
    "纳音": ["纳音", "五行生成"],
    "外格从化": ["外格", "从", "化象", "化气", "专旺", "两神", "一行"],
    "紫微星曜": ["紫微", "天机", "太阳", "武曲", "天同", "廉贞", "天府", "太阴", "贪狼", "巨门", "天相", "天梁", "七杀", "破军", "昌", "曲", "辅", "弼", "羊", "陀", "火", "铃", "空", "劫", "化"],
    "紫微宫位格局": ["命", "身", "宫", "格", "富", "贵", "贫", "贱", "限"],
}


def headings(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            m = re.match(r"^(#{2,4})\s+(.+?)\s*$", line)
            if m and m.group(2) not in ("目录",):
                out.append((n, len(m.group(1)), m.group(2)))
    return out


def norm(s):
    return s.replace("已", "巳").replace("戍", "戌").replace("戊戌", "戊戌")


GZ_RE = re.compile(r"([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥已戍])")


def valid_gz(gz):
    return GAN.index(gz[0]) % 2 == ZHI.index(gz[1]) % 2


def jiazi(gz):
    g, z = GAN.index(gz[0]), ZHI.index(gz[1])
    return next(i for i in range(60) if i % 10 == g and i % 12 == z)


def find_cases(text):
    """找连续 4 个干支（以、，空格分隔）"""
    t = norm(text)
    g = "([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥])"
    sep = r"[、，,\s　]{0,3}"
    pat = re.compile(g + sep + g + sep + g + sep + g)
    res = []
    for m in pat.finditer(t):
        p = list(m.groups())
        if not all(x[0] in GAN and x[1] in ZHI and valid_gz(x) for x in p):
            continue
        idx = [jiazi(x) for x in p]
        d = [(idx[i + 1] - idx[i]) % 60 for i in range(3)]
        if all(x == 1 for x in d) or all(x == 59 for x in d):
            continue  # 连续甲子：大运行或甲子表，不是命造
        res.append((m.start(), m.end(), p))
    return res


def main():
    # 主题索引
    idx = ["# 主题索引（自动生成）", "",
           "说明：列出 references/ 中各书的篇章标题及其所属主题，括号内为行号。先在这里找到篇章，再到对应文件按行号或标题读取原文。主题按标题关键词自动归类，可能有遗漏，必要时直接全文检索。", ""]
    by_topic = {k: [] for k in TOPICS}
    for fn, book, _ in BOOKS:
        p = os.path.join(REF, fn)
        if not os.path.exists(p):
            continue
        hs = headings(p)
        for n, lv, h in hs:
            for tp, kws in TOPICS.items():
                if tp.startswith("紫微") != book.startswith("紫微"):
                    continue
                if any(k in h for k in kws):
                    by_topic[tp].append(f"{book}·{h}（{fn}:{n}）")
    for tp, items in by_topic.items():
        idx.append(f"## {tp}（{len(items)}）")
        idx.append("")
        idx += [f"- {x}" for x in items]
        idx.append("")
    idx.append("## 各书篇章总目")
    for fn, book, _ in BOOKS:
        p = os.path.join(REF, fn)
        if not os.path.exists(p):
            continue
        idx.append(f"\n### {book}（{fn}）\n")
        idx += [f"- {'  ' * (lv - 2)}{h}（{n}）" for n, lv, h in headings(p)]
    with open(os.path.join(REF, "topic_index.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(idx) + "\n")

    # 命例库
    cases = []
    for fn, book, use in BOOKS:
        if not use:
            continue
        p = os.path.join(REF, fn)
        if not os.path.exists(p):
            continue
        lines = open(p, encoding="utf-8").read().split("\n")
        sec = ""
        link = ""
        for n, line in enumerate(lines, 1):
            m = re.match(r"^#{2,4}\s+(.+)", line)
            if m:
                sec = m.group(1).strip()
                continue
            if line.startswith("链接：") or line.startswith("来源："):
                link = line.split("：", 1)[1].strip()
            for s, e, pil in find_cases(line):
                ctx_before = norm(line)[max(0, s - 60):s]
                after = norm(line)[e:e + 220]
                # 阐微体例：命造单独一行，下一行大运，再下一行论断
                if len(after.strip()) < 20:
                    nxt = [x for x in lines[n:n + 5] if x.strip()]
                    yun = ""
                    if nxt and len(GZ_RE.findall(nxt[0])) >= 4 and len(GZ_RE.findall(nxt[0])) * 2 >= 0.7 * len(re.sub(r"\s", "", nxt[0])):
                        yun = nxt.pop(0).strip()
                    after = (after + " ｜ " + " ｜ ".join(nxt))[:360]
                else:
                    yun = ""
                cases.append({
                    "book": book, "file": fn, "line": n, "section": sec, "link": link,
                    "pillars": pil, "day": pil[2], "day_gan": pil[2][0], "month_zhi": pil[1][1],
                    "before": ctx_before.strip(), "after": after.strip(), "dayun": yun,
                })
    # 去重（同书同四柱同行）
    seen = set(); uniq = []
    for c in cases:
        k = (c["book"], tuple(c["pillars"]), c["line"])
        if k not in seen:
            seen.add(k); uniq.append(c)
    with open(os.path.join(REF, "cases.json"), "w", encoding="utf-8") as f:
        json.dump(uniq, f, ensure_ascii=False, indent=0)
    from collections import Counter
    print("主题索引条目:", sum(len(v) for v in by_topic.values()))
    print("命例:", len(uniq), Counter(c["book"] for c in uniq))


if __name__ == "__main__":
    main()
