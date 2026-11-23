#!/usr/bin/env python3
"""从古籍原文库提取某一期视频要用的原文（带文件名和行号）。

用法：
  python3 lookup.py --gan 丙 --overview      # 第一层：日主十二月速查
  python3 lookup.py --gan 丙 --zhi 辰        # 第二层：日主 × 月令
  python3 lookup.py --rizhu 丙辰             # 第三层：日柱（坐支）
原文库在 ../../bazi-ziwei-report/references/，只读不改。
"""
import argparse, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, "..", "..", "bazi-ziwei-report", "references"))
GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
GAN_WX = dict(zip(GAN, "木木火火土土金金水水"))
ZHI_WX = dict(zip(ZHI, "水土木木土火火土金金土水"))
HIDE = {"子": "癸", "丑": "己癸辛", "寅": "甲丙戊", "卯": "乙", "辰": "戊乙癸", "巳": "丙庚戊",
        "午": "丁己", "未": "己丁乙", "申": "庚壬戊", "酉": "辛", "戌": "戊辛丁", "亥": "壬甲"}
MONTH = dict(zip("寅卯辰巳午未申酉戌亥子丑",
                 "正月 二月 三月 四月 五月 六月 七月 八月 九月 十月 十一月 十二月".split()))
JIEQI = dict(zip("寅卯辰巳午未申酉戌亥子丑",
                 "立春—惊蛰 惊蛰—清明 清明—立夏 立夏—芒种 芒种—小暑 小暑—立秋 "
                 "立秋—白露 白露—寒露 寒露—立冬 立冬—大雪 大雪—小寒 小寒—立春".split()))
SEASON = {z: s for s, zs in {"三春": "寅卯辰", "三夏": "巳午未", "三秋": "申酉戌", "三冬": "亥子丑"}.items() for z in zs}
LIUCHONG = ["子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥"]
LIUHE = {"子丑": "土", "寅亥": "木", "卯戌": "火", "辰酉": "金", "巳申": "水", "午未": "火"}
LIUHAI = ["子未", "丑午", "寅巳", "卯辰", "申亥", "酉戌"]
SANHE = {"申子辰": "水", "亥卯未": "木", "寅午戌": "火", "巳酉丑": "金"}
SANHUI = {"寅卯辰": "木", "巳午未": "火", "申酉戌": "金", "亥子丑": "水"}
XING = {"寅": "巳申", "巳": "寅申", "申": "寅巳", "丑": "戌未", "戌": "丑未", "未": "丑戌", "子": "卯", "卯": "子"}
ZIXING = "辰午酉亥"
SPECIAL = {  # 日柱特殊格，标题名用于在三命通会中定位
    "日德": "甲寅 丙辰 戊辰 庚辰 壬戌", "日贵": "丁酉 丁亥 癸巳 癸卯",
    "魁罡": "庚辰 壬辰 戊戌 庚戌", "日刃": "戊午 丙午 壬子"}


def shishen(dm, g):
    a, b = GAN.index(dm), GAN.index(g)
    wa, wb = "木火土金水".index(GAN_WX[dm]), "木火土金水".index(GAN_WX[g])
    rel = (wb - wa) % 5
    return [("比肩", "劫财"), ("食神", "伤官"), ("偏财", "正财"), ("七杀", "正官"), ("偏印", "正印")][rel][0 if a % 2 == b % 2 else 1]


def changsheng(g, z):
    names = "长生 沐浴 冠带 临官 帝旺 衰 病 死 墓 绝 胎 养".split()
    start = {"甲": "亥", "丙": "寅", "戊": "寅", "庚": "巳", "壬": "申",
             "乙": "午", "丁": "酉", "己": "酉", "辛": "子", "癸": "卯"}[g]
    s, i = ZHI.index(start), ZHI.index(z)
    return names[(i - s) % 12 if GAN.index(g) % 2 == 0 else (s - i) % 12]


def load(name):
    with open(os.path.join(REF, name), encoding="utf-8") as f:
        return f.read().split("\n")


def show(fname, lines, a, b, cut=None):
    """打印 [a, b) 行（0 起），带 1 起行号。"""
    for i in range(a, b):
        t = lines[i].rstrip()
        if not t or t.startswith(("{|", "|}")):
            continue
        if cut and len(t) > cut:
            t = t[:cut] + "……"
        print(f"  {fname}:{i + 1}  {t}")


CN_MONTH = "正 二 三 四 五 六 七 八 九 十 十一 十二".split()


def month_tags(line, gan):
    """行首若是某月条目（如"三月丙火""五六月甲木""腊月壬水""六月之丁火"），返回其月名集合。"""
    m = re.match(rf"^(正|十一|十二|十|腊|[二三四五六七八九]{{1,2}})月之?{gan}{GAN_WX[gan]}", line)
    if not m:
        return set()
    k = m.group(1)
    if k == "腊":
        return {"十二月"}
    if k in CN_MONTH:
        return {k + "月"}
    return {c + "月" for c in k}  # 五六 → 五月、六月


def months_in(text):
    """句中提到的月份，"正二月""五六月"拆开算。"""
    out = set()
    for k in re.findall(r"([正二三四五六七八九十腊]+)月", text):
        if k == "腊":
            out.add("十二月")
        elif k in CN_MONTH:
            out.add(k + "月")
        elif k.endswith(("十一", "十二")) and k[:-2] in CN_MONTH:
            out |= {k[:-2] + "月", k[-2:] + "月"}
        else:
            out |= {c + "月" for c in k if c in CN_MONTH}
    return out


def qiongtong_section(gan, zhi):
    """返回 (原文行, 季节总论区间, 本月区间列表, 季节内提到本月的行)。"""
    L = load("qiongtong_baojian.md")
    wx = GAN_WX[gan]
    s_head = next(i for i, t in enumerate(L) if t.strip() == f"#### {SEASON[zhi]}{gan}{wx}")
    s_end = next((i for i in range(s_head + 1, len(L)) if L[i].startswith("#")), len(L))
    starts = [(i, month_tags(L[i], gan)) for i in range(s_head + 1, s_end) if month_tags(L[i], gan)]
    intro_end = starts[0][0] if starts else s_end
    want = MONTH[zhi]
    secs = []
    for k, (i, tags) in enumerate(starts):
        if want in tags:
            j = next((x for x, t in starts[k + 1:] if want not in t), s_end)
            if not secs or i >= secs[-1][1]:
                secs.append((i, j))
    mentions = [i for i in range(s_head + 1, s_end) if want in months_in(L[i]) and not any(a <= i < b for a, b in secs)]
    return L, (s_head, intro_end), secs, mentions


def sanming_month(gan, zhi):
    """《三命通会·论十二月支得日干吉凶》中本日干那一段。"""
    L = load("sanming_tonghui.md")
    top = next(i for i, t in enumerate(L) if t.startswith("### 论十二月支得日干吉凶"))
    h = next(i for i in range(top, len(L)) if L[i].strip() == f"#### {zhi}月")
    end = next(i for i in range(h + 1, len(L)) if L[i].startswith("#"))
    pair = GAN[GAN.index(gan) // 2 * 2: GAN.index(gan) // 2 * 2 + 2]
    head = re.compile(rf"^[{GAN}]{{1,2}}日")
    a = next((i for i in range(h, end) if L[i].startswith(pair + "日") or
              (L[i].startswith(gan) and head.match(L[i]))), None)
    if a is None:
        return L, None
    b = next((i for i in range(a + 1, end) if head.match(L[i])), end)
    return L, (a, b)


def do_overview(gan):
    print(f"# {gan}{GAN_WX[gan]}日主 · 十二月速查原文\n")
    print("月令按节气，不按农历月。下面每月取《穷通宝鉴》本月首段（全文用 --zhi 查）。\n")
    done = set()
    for zhi in "寅卯辰巳午未申酉戌亥子丑":
        L, intro, secs, mentions = qiongtong_section(gan, zhi)
        if SEASON[zhi] not in done:
            done.add(SEASON[zhi])
            print(f"## {SEASON[zhi]}总论")
            show("qiongtong_baojian.md", L, intro[0] + 1, intro[1], cut=160)
            print()
        print(f"### {zhi}月（{MONTH[zhi]}，{JIEQI[zhi]}）")
        if secs:
            show("qiongtong_baojian.md", L, secs[0][0], secs[0][0] + 1)
        elif mentions:
            print("  （本月无单独条目，季节内提到本月的句子：）")
            for i in mentions:
                show("qiongtong_baojian.md", L, i, i + 1, cut=160)
        else:
            print("  （本月无单独条目，以季节总论为准）")
        print()


def do_month(gan, zhi):
    print(f"# {gan}{GAN_WX[gan]}日主 · {zhi}月（{MONTH[zhi]}，节气 {JIEQI[zhi]}）\n")
    L, intro, secs, mentions = qiongtong_section(gan, zhi)
    print("## 《穷通宝鉴》季节总论")
    show("qiongtong_baojian.md", L, intro[0] + 1, intro[1])
    print("\n## 《穷通宝鉴》本月原文（含古例表，A 级照录用）")
    for a, b in secs:
        show("qiongtong_baojian.md", L, a, b)
    if not secs:
        print("  （本月无单独条目。只能用季节总论，以及下面季节内提到本月的句子，口播要说明这一点）")
    if mentions:
        print("\n## 季节内其他提到本月的句子")
        for i in mentions:
            show("qiongtong_baojian.md", L, i, i + 1)
    S, s2 = sanming_month(gan, zhi)
    print("\n## 《三命通会·论十二月支得日干吉凶》（补充）")
    if s2:
        show("sanming_tonghui.md", S, *s2)
    else:
        print("  （未找到对应段落）")
    print("\n## 月令藏干对日主的十神")
    print("  " + "、".join(f"{h}={shishen(gan, h)}" for h in HIDE[zhi]) + f"（本气 {HIDE[zhi][0]}）")


def rel_of(zhi):
    out = []
    for z in ZHI:
        tags = []
        if "".join(sorted(zhi + z, key=ZHI.index)) in ["".join(sorted(p, key=ZHI.index)) for p in LIUCHONG]:
            tags.append("冲")
        for p, w in LIUHE.items():
            if set(p) == {zhi, z}:
                tags.append(f"六合({w})")
        for p in LIUHAI:
            if set(p) == {zhi, z}:
                tags.append("害")
        if z in XING.get(zhi, ""):
            tags.append("刑")
        if z == zhi and zhi in ZIXING:
            tags.append("自刑")
        for p, w in SANHE.items():
            if zhi in p and z in p and z != zhi:
                tags.append(f"半合{p}{w}局")
        for p, w in SANHUI.items():
            if zhi in p and z in p and z != zhi:
                tags.append(f"会{p}{w}方")
        if tags:
            out.append((z, tags))
    return out


def do_rizhu(rz):
    gan, zhi = rz[0], rz[1]
    print(f"# {rz}日 · 日柱资料\n")
    print("## 基础事实（计算所得，口播可直接用）")
    print(f"  日主 {gan}{GAN_WX[gan]}，坐 {zhi}{ZHI_WX[zhi]}；十二长生：{gan}在{zhi}为【{changsheng(gan, zhi)}】")
    print("  坐支藏干：" + "、".join(f"{h}={shishen(gan, h)}" for h in HIDE[zhi]) + f"（本气 {HIDE[zhi][0]}）")
    S = load("sanming_tonghui.md")
    for name, days in SPECIAL.items():
        if rz in days.split():
            if name == "日刃":
                h = next(i for i, t in enumerate(S) if "日刃止有三日" in t)
            else:
                h = next(i for i, t in enumerate(S) if t.strip() == f"### {name}")
            print(f"  特殊日柱：【{name}】（{days}），原文 sanming_tonghui.md:{h + 1} 起")
    print("\n## 坐支与其他地支的关系（'各种情况'候选，只挑最常见三种讲）")
    for z, tags in rel_of(zhi):
        hs = HIDE[z][0]
        print(f"  见{z}（本气{hs}={shishen(gan, hs)}）：{'、'.join(tags)}")
    print(f"\n## 《三命通会》卷八、九：{rz}日 × 十二时原文")
    pat = re.compile(rf"^{rz}日")
    hits = [i for i, t in enumerate(S) if pat.match(t)]
    for i in hits:
        j = i + 1
        verse = re.compile(r"^[^，。；]{7}[，；。]")
        while j < len(S) and j < i + 8 and S[j].strip() and not re.match(rf"^[{GAN}][{ZHI}]日", S[j]) \
                and not S[j].startswith("#") and not verse.match(S[j]):
            j += 1
        show("sanming_tonghui.md", S, i, j)
    if not hits:
        print("  （未找到）")
    other = [i for i, t in enumerate(S) if rz + "日" in t and not pat.match(t)]
    if other:
        print(f"\n## 其他提到 {rz}日 的位置")
        for i in other[:15]:
            show("sanming_tonghui.md", S, i, i + 1, cut=80)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gan")
    ap.add_argument("--zhi")
    ap.add_argument("--overview", action="store_true")
    ap.add_argument("--rizhu")
    a = ap.parse_args()
    if a.rizhu:
        if len(a.rizhu) != 2 or a.rizhu[0] not in GAN or a.rizhu[1] not in ZHI or \
                GAN.index(a.rizhu[0]) % 2 != ZHI.index(a.rizhu[1]) % 2:
            sys.exit("日柱不合法（阳干配阳支、阴干配阴支）")
        do_rizhu(a.rizhu)
    elif a.gan and a.overview:
        do_overview(a.gan)
    elif a.gan and a.zhi:
        do_month(a.gan, a.zhi)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
