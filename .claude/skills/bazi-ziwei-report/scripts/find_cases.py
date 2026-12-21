#!/usr/bin/env python3
"""古籍命例对照：给一张四柱，从 references/cases.json 中找最相近的古籍命例。

用法：
  python3 find_cases.py --pillars 乙酉 丁亥 乙卯 辛巳 [--top 12] [--book 子平真诠]
相似度（满分约 20）：
  同日干 +3；同日柱 +2；同月支 +3（否则同季 +1）；
  月令本气十神相同+2；天干透出十神重合度 ×4；
  地支冲合结构相同（按十神关系） 每项 +1；同位干支相同 每柱 +1。
输出：Markdown 表，含出处、链接、上下文，以及相同点、不同点。
"""
import argparse, itertools, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from score import validate
from paipan import HIDE, shishen, LIUCHONG, LIUHE, SANHE  # noqa: E402

SEASON = {z: s for s, zs in {"春": "寅卯辰", "夏": "巳午未", "秋": "申酉戌", "冬": "亥子丑"}.items() for z in zs}


def feats(p):
    dm = p[2][0]
    tou = {shishen(dm, x[0]) for i, x in enumerate(p) if i != 2}
    ge = shishen(dm, HIDE[p[1][1]][0])
    rel = set()
    for (i, a), (j, b) in itertools.combinations(enumerate(p), 2):
        pz = frozenset((a[1], b[1]))
        ta, tb = shishen(dm, HIDE[a[1]][0]), shishen(dm, HIDE[b[1]][0])
        key = "-".join(sorted((ta, tb)))
        if pz in LIUCHONG: rel.add("冲:" + key)
        if pz in LIUHE: rel.add("合:" + key)
        for k in SANHE:
            if len(pz) == 2 and pz <= set(k): rel.add("三合中两支:" + key)
    return dm, ge, tou, rel


def score(q, c):
    qd, qg, qt, qr = feats(q)
    cd, cg, ct, cr = feats(c)
    s = 0.0; same = []; diff = []
    if qd == cd: s += 3; same.append(f"同为{qd}日")
    else: diff.append(f"日主{cd}")
    if q[2] == c[2]: s += 2; same.append(f"同日柱{q[2]}")
    if q[1][1] == c[1][1]: s += 3; same.append(f"同生{q[1][1]}月")
    elif SEASON[q[1][1]] == SEASON[c[1][1]]: s += 1; same.append(f"同生{SEASON[q[1][1]]}季")
    else: diff.append(f"生{c[1][1]}月")
    if qg == cg: s += 2; same.append(f"月令同为{qg}")
    j = len(qt & ct) / max(1, len(qt | ct)); s += 4 * j
    if qt & ct: same.append("同透" + "、".join(sorted(qt & ct)))
    if ct - qt: diff.append("另透" + "、".join(sorted(ct - qt)))
    if qt - ct: diff.append("缺" + "、".join(sorted(qt - ct)))
    shared = qr & cr; s += len(shared)
    if shared: same.append("同结构" + "、".join(sorted(shared)))
    pos = sum(1 for a, b in zip(q, c) if a == b); s += pos
    return round(s, 1), same, diff


def group_cases(cases):
    groups = {}
    rejected = []
    for c in cases:
        key = tuple(c["pillars"])
        try:
            validate(key)
        except ValueError as exc:
            rejected.append((c, str(exc)))
        else:
            groups.setdefault(key, []).append(c)
    return groups, rejected


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pillars", nargs=4)
    ap.add_argument("--top", type=int, default=12)
    ap.add_argument("--book", default="")
    ap.add_argument("--rejected", action="store_true", help="单列配对待核记录及出处，不参与相似度排序")
    a = ap.parse_args()
    with open(os.path.join(HERE, "..", "references", "cases.json"), encoding="utf-8") as src:
        cases = json.load(src)
    if a.book:
        cases = [c for c in cases if c["book"] == a.book]
    groups, rejected = group_cases(cases)
    if a.rejected:
        print("# 自动抽取待核记录（不参与排序）")
        for c, why in rejected:
            print(f"- {' '.join(c['pillars'])} · [{c['file']} 第{c['line']}行]({c['link']}) · {why}")
        return
    if not a.pillars or a.top < 1:
        ap.error("请用 --pillars 填入四柱，--top 须为正数。")
    try:
        validate(a.pillars)
    except ValueError as exc:
        ap.error(str(exc))
    res = [(*score(a.pillars, p), records) for p, records in groups.items()]
    res.sort(key=lambda x: -x[0])
    print(f"# 古籍命例对照 · {' '.join(a.pillars)}（共 {len(cases)} 条，暂排除 {len(rejected)} 条，去重后 {len(groups)} 组）\n")
    print("> 自动抽取仅供定位。通过配对仍可能是举例、干支列表或异文。请读完整篇章后引用。相似度只用于检索。\n")
    print("| # | 相似度 | 四柱 | 出处 | 相同 | 不同 |\n|---|---|---|---|---|---|")
    for n, (sc, same, diff, records) in enumerate(res[:a.top], 1):
        sources = "、".join(f"{c['file']} 第{c['line']}行" for c in records)
        print(f"| {n} | {sc} | {' '.join(records[0]['pillars'])} | {sources} | {'；'.join(same)} | {'；'.join(diff) or '—'} |")
    print("\n## 上下文\n")
    for n, (_, _, _, records) in enumerate(res[:a.top], 1):
        print(f"**{n}. {' '.join(records[0]['pillars'])}**")
        for c in records:
            print(f"\n[《{c['book']}·{c['section']}》第{c['line']}行]({c['link']})")
            if c.get("dayun"):
                print(f"- 大运候选　{c['dayun']}")
            print(f"- 前文　……{c['before']}")
            print(f"- 后文　{c['after']}……\n")


if __name__ == "__main__":
    main()
