#!/usr/bin/env python3
"""八字 + 紫微斗数 排盘与结构扫描（供 bazi-ziwei-report skill 使用）

依赖: pip install lunar_python iztro-py
用法:
  python3 paipan.py --date 2005-11-27 --time 09:30 --gender 男 --lon 112.43 \
      [--now 2026] [--future 10] [--months 2029,2033] [--hour-index N]
输出: Markdown 表格（stdout）。所有结论性解读由 Claude 在报告中完成，本脚本只做计算与机械扫描。
"""
import argparse, datetime, math, itertools, sys

from lunar_python import Solar

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
GAN_WX = dict(zip(GAN, "木木火火土土金金水水"))
ZHI_WX = dict(zip(ZHI, "水土木木土火火土金金土水"))
POS = ["年", "月", "日", "时"]

# ---------- 真太阳时 ----------
def equation_of_time(d: datetime.date) -> float:
    """均时差（分钟），NOAA 近似公式，误差 <1 分钟"""
    n = d.timetuple().tm_yday
    g = 2 * math.pi / 365 * (n - 1)
    return 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                     - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))

def china_dst(dt: datetime.datetime) -> bool:
    """1986–1991 中国夏令时（近似：4月中旬第一个周日至9月中旬第一个周日）"""
    if not 1986 <= dt.year <= 1991:
        return False
    def first_sun_after(y, m, day):
        x = datetime.date(y, m, day)
        while x.weekday() != 6:
            x += datetime.timedelta(days=1)
        return x
    start = datetime.date(1986, 5, 4) if dt.year == 1986 else first_sun_after(dt.year, 4, 10)
    end = first_sun_after(dt.year, 9, 10)
    return start <= dt.date() < end

def hour_index(h, m):
    """紫微时辰序号: 0=早子 1=丑 ... 11=亥 12=晚子"""
    t = h * 60 + m
    if t >= 23 * 60:
        return 12
    if t < 60:
        return 0
    return (t + 60) // 120

# ---------- 八字表 ----------
# 藏干按"本气、中气、余气"顺序排列，下标即角色（0本气/1中气/2余气），根气表与五行打分都依赖这个顺序。
# 四库按《子平真诠·论杂气如何取用》"辰本藏戊，而又为水库，为乙余气"：库神作中气，上一季余气作余气。
#   辰=戊(本)癸(水库)乙(余)  戌=戊(本)丁(火库)辛(余)  丑=己(本)辛(金库)癸(余)  未=己(本)乙(木库)丁(余)
HIDE = {"子": "癸", "丑": "己辛癸", "寅": "甲丙戊", "卯": "乙", "辰": "戊癸乙", "巳": "丙庚戊",
        "午": "丁己", "未": "己乙丁", "申": "庚壬戊", "酉": "辛", "戌": "戊丁辛", "亥": "壬甲"}
HIDE_ROLE = ["本气", "中气", "余气"]
# 《三命通會·卷二·論人元司事》（维基文库本，已核）
SIMING = {"寅": [("戊", 5), ("丙", 5), ("甲", 20)], "卯": [("甲", 7), ("乙", 23)],
          "辰": [("乙", 7), ("壬", 5), ("戊", 18)], "巳": [("戊", 7), ("庚", 5), ("丙", 18)],
          "午": [("丙", 7), ("丁", 23)], "未": [("丁", 7), ("甲", 5), ("己", 18)],
          "申": [("戊", 5), ("壬", 5), ("庚", 20)], "酉": [("庚", 7), ("辛", 23)],
          "戌": [("辛", 7), ("丙", 5), ("戊", 18)], "亥": [("戊", 5), ("甲", 5), ("壬", 20)],
          "子": [("壬", 7), ("癸", 23)], "丑": [("癸", 7), ("庚", 5), ("己", 18)]}

def shishen(dm, g):
    a, b = GAN.index(dm), GAN.index(g)
    wa, wb = "木火土金水".index(GAN_WX[dm]), "木火土金水".index(GAN_WX[g])
    same = (a % 2) == (b % 2)
    rel = (wb - wa) % 5
    return [("比肩", "劫财"), ("食神", "伤官"), ("偏财", "正财"), ("七杀", "正官"), ("偏印", "正印")][rel][0 if same else 1]

def changsheng(g, z):
    names = "长生 沐浴 冠带 临官 帝旺 衰 病 死 墓 绝 胎 养".split()
    start = {"甲": "亥", "丙": "寅", "戊": "寅", "庚": "巳", "壬": "申",
             "乙": "午", "丁": "酉", "己": "酉", "辛": "子", "癸": "卯"}[g]
    s, i = ZHI.index(start), ZHI.index(z)
    k = (i - s) % 12 if GAN.index(g) % 2 == 0 else (s - i) % 12
    return names[k]

def changsheng_same(g, z):
    """阴阳同生同死：阴干用对应阳干"""
    return changsheng(GAN[GAN.index(g) // 2 * 2], z)

# ---------- 结构表 ----------
GAN_HE = {frozenset("甲己"): "土", frozenset("乙庚"): "金", frozenset("丙辛"): "水",
          frozenset("丁壬"): "木", frozenset("戊癸"): "火"}
GAN_CHONG = [frozenset(x) for x in ("甲庚", "乙辛", "丙壬", "丁癸")]
LIUHE = {frozenset("子丑"): "土", frozenset("寅亥"): "木", frozenset("卯戌"): "火",
         frozenset("辰酉"): "金", frozenset("巳申"): "水", frozenset("午未"): "火/土"}
LIUCHONG = [frozenset(x) for x in ("子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥")]
LIUHAI = [frozenset(x) for x in ("子未", "丑午", "寅巳", "卯辰", "申亥", "酉戌")]
LIUPO = [frozenset(x) for x in ("子酉", "卯午", "辰丑", "未戌", "寅亥", "巳申")]
ANHE = [frozenset(x) for x in ("卯申", "午亥", "寅丑")]
SANHE = {"申子辰": "水", "亥卯未": "木", "寅午戌": "火", "巳酉丑": "金"}
SANHUI = {"寅卯辰": "木", "巳午未": "火", "申酉戌": "金", "亥子丑": "水"}
XING3 = ["寅巳申", "丑戌未"]
ZIXING = "辰午酉亥"

def dist(i, j):
    if i >= 4 or j >= 4:
        return "运/岁引动"
    return {1: "紧贴", 2: "隔一位", 3: "遥隔"}[abs(i - j)]

def scan(items):
    """items: list of (label, gan, zhi, idx)  idx 0-3 原局, >=4 运/年"""
    out = []
    for (la, ga, za, ia), (lb, gb, zb, ib) in itertools.combinations(items, 2):
        d = dist(ia, ib)
        pair_g = frozenset((ga, gb))
        if pair_g in GAN_HE and ga != gb:
            out.append(("天干五合", f"{la}{ga}—{lb}{gb}", f"合{GAN_HE[pair_g]}（化否需另判）", d))
        if pair_g in GAN_CHONG:
            out.append(("天干相冲", f"{la}{ga}—{lb}{gb}", "", d))
        pz = frozenset((za, zb))
        if za == zb and za in ZIXING:
            out.append(("自刑", f"{la}{za}—{lb}{zb}", "", d))
        if len(pz) == 2:
            if pz in LIUHE: out.append(("六合", f"{la}{za}—{lb}{zb}", f"合{LIUHE[pz]}", d))
            if pz in LIUCHONG: out.append(("六冲", f"{la}{za}—{lb}{zb}", "", d))
            if pz in LIUHAI: out.append(("六害", f"{la}{za}—{lb}{zb}", "", d))
            if pz in LIUPO: out.append(("六破", f"{la}{za}—{lb}{zb}", "", d))
            if pz in ANHE: out.append(("暗合", f"{la}{za}—{lb}{zb}", "", d))
            if pz == frozenset("子卯"): out.append(("子卯刑", f"{la}{za}—{lb}{zb}", "无礼之刑", d))
            for k, v in SANHE.items():
                if pz <= set(k):
                    kind = "半合" if k[1] in pz else "拱合(缺中神)"
                    out.append(("三合" + kind, f"{la}{za}—{lb}{zb}", f"{k}{v}局缺{''.join(set(k) - pz)}", d))
    zs = {z for _, _, z, _ in items}
    for k, v in SANHE.items():
        if set(k) <= zs: out.append(("三合全局", k, f"{v}局（有无冲破需另判）", "全局"))
    for k, v in SANHUI.items():
        if set(k) <= zs: out.append(("三会全局", k, f"{v}方", "全局"))
    for k in XING3:
        if set(k) <= zs: out.append(("三刑全", k, "", "全局"))
        elif len(set(k) & zs) == 2: out.append(("三刑(二见)", "".join(sorted(set(k) & zs, key=k.index)), f"缺{''.join(set(k)-zs)}", ""))
    return out

# ---------- 紫微表 ----------
STAR = {"ziweiMaj": "紫微", "tianjiMaj": "天机", "taiyangMaj": "太阳", "wuquMaj": "武曲", "tiantongMaj": "天同",
        "lianzhenMaj": "廉贞", "tianfuMaj": "天府", "taiyinMaj": "太阴", "tanlangMaj": "贪狼", "jumenMaj": "巨门",
        "tianxiangMaj": "天相", "tianliangMaj": "天梁", "qishaMaj": "七杀", "pojunMaj": "破军",
        "zuofuMin": "左辅", "youbiMin": "右弼", "wenchangMin": "文昌", "wenquMin": "文曲", "tiankuiMin": "天魁",
        "tianyueMin": "天钺", "lucunMin": "禄存", "tianmaMin": "天马", "qingyangMin": "擎羊", "tuoluoMin": "陀罗",
        "huoxingMin": "火星", "lingxingMin": "铃星", "dikongMin": "地空", "dijieMin": "地劫"}
PALACE = {"soulPalace": "命宫", "siblingsPalace": "兄弟", "spousePalace": "夫妻", "childrenPalace": "子女",
          "wealthPalace": "财帛", "healthPalace": "疾厄", "surfacePalace": "迁移", "friendsPalace": "交友",
          "careerPalace": "官禄", "propertyPalace": "田宅", "spiritPalace": "福德", "parentsPalace": "父母"}
GZ_EN = {f"{p}Heavenly": c for p, c in zip("jia yi bing ding wu ji geng xin ren gui".split(), GAN)}
GZ_EN.update({f"{p}Earthly": c for p, c in zip("zi chou yin mao chen si wu wei shen you xu hai".split(), ZHI)})
SIHUA = {"甲": "廉贞 破军 武曲 太阳", "乙": "天机 天梁 紫微 太阴", "丙": "天同 天机 文昌 廉贞",
         "丁": "太阴 天同 天机 巨门", "戊": "贪狼 太阴 右弼 天机", "己": "武曲 贪狼 天梁 文曲",
         "庚": "太阳 武曲 太阴 天同", "辛": "巨门 太阳 文曲 文昌", "壬": "天梁 紫微 左辅 武曲",
         "癸": "破军 巨门 太阴 贪狼"}
SIHUA_VARIANT = {"庚": "另有：庚 太阳禄 武曲权 天府科 天同忌 / 太阳禄 武曲权 天同科 天相忌",
                 "壬": "另有：壬 天府科（代左辅）", "戊": "另有：戊 太阳科（代右弼，少数派）"}

ADJ = dict(hongluan="红鸾", tianxi="天喜", xianchi="咸池", tianyao="天姚", tianxing="天刑", guchen="孤辰",
           guasu="寡宿", huagai="华盖", tiankong="天空", xunkong="旬空", jieshen="解神", tianguan="天官",
           tianfuAdj="天福", tianchu="天厨", tiande="天德", yuede="月德", jielu="截路", kongwang="空亡",
           santai="三台", bazuo="八座", enguang="恩光", tiangui="天贵", longchi="龙池", fengge="凤阁",
           tiancai="天才", tianshou="天寿", tianku="天哭", tianxu="天虚", tianwu="天巫", tianyue="天月",
           yinsha="阴煞", taifu="台辅", fenggao="封诰", posui="破碎", feilian="蜚廉", tianshang="天伤",
           tianshi="天使", nianjie="年解", dahao="大耗", longde="龙德", jiekong="截空", xunzhong="旬中")

def tr(x):
    return STAR.get(x, PALACE.get(x, GZ_EN.get(x, ADJ.get(x, x))))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True); ap.add_argument("--time", required=True)
    ap.add_argument("--gender", required=True, choices=["男", "女"])
    ap.add_argument("--lon", type=float, default=120.0, help="出生地经度，缺省120（不校正）")
    ap.add_argument("--now", type=int, default=datetime.date.today().year)
    ap.add_argument("--past", type=int, default=0); ap.add_argument("--future", type=int, default=10)
    ap.add_argument("--months", default="", help="逗号分隔年份，输出八字+紫微流月")
    ap.add_argument("--hour-index", type=int, default=None, help="强制紫微时辰序号(并列盘用)")
    ap.add_argument("--no-solar", action="store_true", help="不做真太阳时校正")
    a = ap.parse_args()

    y, mo, d = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
    clock = datetime.datetime(y, mo, d, hh, mm)
    P = print
    P(f"# 排盘数据（{a.date} {a.time} {a.gender}，经度 {a.lon}）\n")
    dst = china_dst(clock)
    std = clock - datetime.timedelta(hours=1) if dst else clock
    lon_corr = (a.lon - 120) * 4
    eot = equation_of_time(std.date())
    true = std if a.no_solar else std + datetime.timedelta(minutes=lon_corr + eot)
    P("## 一、时间校正")
    P(f"| 项 | 值 |\n|---|---|\n| 钟表时间 | {clock:%Y-%m-%d %H:%M} |\n| 夏令时 | {'是，已减1小时' if dst else '否'} |"
      f"\n| 经度时差 | {lon_corr:+.1f} 分 |\n| 均时差 | {eot:+.1f} 分 |\n| 真太阳时 | {true:%Y-%m-%d %H:%M} |")
    tmin = true.hour * 60 + true.minute
    edge = min((tmin - (2 * k + 1) * 60) % 1440 for k in range(12))
    edge = min(edge, min(((2 * k + 1) * 60 - tmin) % 1440 for k in range(12)))
    P(f"| 距时辰边界 | {edge} 分{'  ⚠ ≤15分钟，必须并列相邻时辰盘' if edge <= 15 else ''} |")
    if true.hour == 23 or true.hour == 0:
        P("| 子时 | ⚠ 涉及早晚子时 / 子初换日，需并列两说 |")
    P("")

    s = Solar.fromYmdHms(true.year, true.month, true.day, true.hour, true.minute, 0)
    lu = s.getLunar(); ec = lu.getEightChar()
    pil = [ec.getYear(), ec.getMonth(), ec.getDay(), ec.getTime()]
    dm = pil[2][0]
    P("## 二、四柱")
    P(f"农历：{lu.getYearInGanZhi()}年 {lu.getMonthInChinese()}月{lu.getDayInChinese()}（{'闰月' if lu.getMonth() < 0 else '非闰月'}）\n")
    P("| | 年 | 月 | 日 | 时 |\n|---|---|---|---|---|")
    P("| 干 | " + " | ".join(p[0] + ("（日主）" if i == 2 else f"（{shishen(dm, p[0])}）") for i, p in enumerate(pil)) + " |")
    P("| 支 | " + " | ".join(p[1] for p in pil) + " |")
    P("| 藏干 | " + " | ".join("、".join(f"{h}{shishen(dm, h)}" for h in HIDE[p[1]]) for p in pil) + " |")
    P("| 长生(阳顺阴逆) | " + " | ".join(changsheng(dm, p[1]) for p in pil) + " |")
    P("| 长生(阴阳同生死) | " + " | ".join(changsheng_same(dm, p[1]) for p in pil) + " |")
    P("| 纳音 | " + " | ".join([ec.getYearNaYin(), ec.getMonthNaYin(), ec.getDayNaYin(), ec.getTimeNaYin()]) + " |")
    P(f"\n命宫 {ec.getMingGong()}，身宫 {ec.getShenGong()}，胎元 {ec.getTaiYuan()}\n")

    # 人元司令
    jie = lu.getPrevJie(); jd = jie.getSolar()
    jdt = datetime.datetime(jd.getYear(), jd.getMonth(), jd.getDay(), jd.getHour(), jd.getMinute())
    days = (true - jdt).total_seconds() / 86400
    mz = pil[1][1]; acc = 0; cur = None
    for g, n in SIMING[mz]:
        acc += n
        if days < acc and cur is None: cur = g
    cur = cur or SIMING[mz][-1][0]
    P("## 三、人元司令（《三命通會·論人元司事》）")
    P(f"前一节：{jie.getName()} {jdt:%Y-%m-%d %H:%M}；出生距节 {days:.1f} 天；月支 {mz} 分日：" +
      "、".join(f"{g}{n}日" for g, n in SIMING[mz]) + f" → **{cur}（{shishen(dm, cur)}）司令**；"
      f"司令藏干{'透出' if cur in ''.join(p[0] for p in pil) else '未透'}。各版本天数有出入，报告中需并列说明。\n")
    if cur not in HIDE[mz]:
        real = next((h for h in HIDE[mz] if GAN_WX[h] == GAN_WX[cur]), None)
        same = [POS[i] + p[0] for i, p in enumerate(pil) if GAN_WX[p[0]] == GAN_WX[cur]]
        P(f"> ⚠ 分日表的\"{cur}\"只代表{GAN_WX[cur]}气当值，{mz}中实际藏干是**{real}**，不藏{cur}，不要写成\"{mz}中藏{cur}\"。"
          f"同五行天干透出：{'、'.join(same) or '无'}（含日干时请注明是日主本身）。\n")

    # 根气表
    P("## 四、根气表（天干在地支中的根）")
    P("| 天干 | 位 | 十神 | 根（支/藏干/本中余气/与本干柱距） |\n|---|---|---|---|")
    for i, p in enumerate(pil):
        g = p[0]; roots = []
        for j, q in enumerate(pil):
            for k, h in enumerate(HIDE[q[1]]):
                if GAN_WX[h] == GAN_WX[g]:
                    roots.append(f"{POS[j]}{q[1]}中{h}（{HIDE_ROLE[k]}，距{abs(i-j)}）")
        P(f"| {g} | {POS[i]} | {'日主' if i == 2 else shishen(dm, g)} | {'；'.join(roots) or '无根（虚透）'} |")
    P("")

    # 五行粗分
    score = {w: 0.0 for w in "木火土金水"}
    for i, p in enumerate(pil):
        if i != 2: score[GAN_WX[p[0]]] += 1
        for k, h in enumerate(HIDE[p[1]]):
            score[GAN_WX[h]] += [1.5, 0.5, 0.3][k] * (2 if i == 1 else 1)
    tot = sum(score.values())
    P("## 五、五行粗分（天干1；地支本气1.5/中气0.5/余气0.3；月令×2；日干不计）")
    P("| 五行 | 分 | 占比 |\n|---|---|---|")
    for w, v in score.items(): P(f"| {w} | {v:.1f} | {v/tot:.0%} |")
    P("\n> 规则为脚本自定，非古法；报告中必须结合冲合、调候另判。\n")

    # 原局结构
    items = [(POS[i], p[0], p[1], i) for i, p in enumerate(pil)]
    P("## 六、原局结构机械扫描")
    P("| 类型 | 位置 | 说明 | 距离 |\n|---|---|---|---|")
    for r in scan(items): P("| " + " | ".join(r) + " |")
    P("")

    # 大运
    yun = ec.getYun(1 if a.gender == "男" else 0)
    P("## 七、大运")
    P(f"起运：{yun.getStartYear()}年{yun.getStartMonth()}月{yun.getStartDay()}天后，交运日 {yun.getStartSolar().toYmd()}；"
      f"{'顺' if yun.isForward() else '逆'}排\n")
    P("| 大运 | 起止公历 | 虚岁 | 干十神 | 支主气十神 | 与原局结构 |\n|---|---|---|---|---|---|")
    dys = [x for x in yun.getDaYun() if x.getGanZhi()][:8]
    for x in dys:
        gz = x.getGanZhi()
        st = scan(items + [("运", gz[0], gz[1], 4)])
        st = [r for r in st if "运" in r[1] or r[3] == "全局"]
        P(f"| {gz} | {x.getStartYear()}–{x.getEndYear()} | {x.getStartAge()}–{x.getEndAge()} | {shishen(dm, gz[0])} | "
          f"{shishen(dm, HIDE[gz[1]][0])} | {'；'.join(r[0]+':'+r[1]+r[2] for r in st) or '—'} |")
    P("")

    def dayun_of(year):
        for x in dys:
            if x.getStartYear() <= year <= x.getEndYear(): return x.getGanZhi()
        return ""

    # 紫微
    try:
        from iztro_py import astro
    except ImportError:
        astro = None
    hi = a.hour_index if a.hour_index is not None else hour_index(true.hour, true.minute)
    zw = None
    if astro:
        zw = astro.by_solar(f"{true.year}-{true.month:02d}-{true.day:02d}", hi, a.gender, True, "zh-CN")
    # 流年
    P(f"## 八、流年（{a.now} 起未来 {a.future} 年）" if a.past == 0 else f"## 八、流年（过去{a.past}年 + 未来{a.future}年，以 {a.now} 为当前年）")
    P("| 年 | 干支 | 大运 | 干十神 | 与原局+大运的结构 | 紫微流年命宫 | 流年四化 |\n|---|---|---|---|---|---|---|")
    br2pal = {}
    if zw:
        for p in zw.palaces: br2pal[tr(p.earthly_branch)] = p
    for yr in range(a.now - a.past, a.now + a.future + 1):
        gz = Solar.fromYmd(yr, 7, 1).getLunar().getYearInGanZhiByLiChun()
        dy = dayun_of(yr)
        its = items + ([("运", dy[0], dy[1], 4)] if dy else []) + [("岁", gz[0], gz[1], 5)]
        st = [r for r in scan(its) if "岁" in r[1] or r[3] == "全局"]
        flags = []
        if dy and gz == dy: flags.append("岁运并临")
        if frozenset((gz[0], dm)) in GAN_CHONG and frozenset((gz[1], pil[2][1])) in LIUCHONG: flags.append("天克地冲日柱")
        if gz == pil[2]: flags.append("伏吟日柱")
        lp = br2pal.get(gz[1])
        sh = SIHUA[gz[0]].split()
        P(f"| {yr} | {gz} | {dy} | {shishen(dm, gz[0])} | {'；'.join(flags + [r[0]+':'+r[1]+r[2] for r in st]) or '—'} | "
          f"{tr(lp.name) if lp else ''} | 禄{sh[0]} 权{sh[1]} 科{sh[2]} 忌{sh[3]} |")
    P("")

    if zw:
        P(f"## 九、紫微斗数（时辰序号 {hi}；{zw.five_elements_class}；命主 {tr(zw.soul)}，身主 {tr(zw.body)}）")
        sh = SIHUA[pil[0][0]].split()
        P(f"生年四化（{pil[0][0]}）：禄{sh[0]} 权{sh[1]} 科{sh[2]} 忌{sh[3]}\n")
        P("| 宫 | 干支 | 主星(亮度,四化) | 辅煞 | 杂曜 | 大限 | 身宫 |\n|---|---|---|---|---|---|---|")
        loc = {}
        for p in zw.palaces:
            for st_ in list(p.major_stars) + list(p.minor_stars): loc[tr(st_.name)] = p
        for p in zw.palaces:
            maj = "、".join(f"{tr(x.name)}({x.brightness or '-'}{','+x.mutagen if x.mutagen else ''})" for x in p.major_stars) or "空宫"
            mnr = "、".join(f"{tr(x.name)}{'('+x.brightness+')' if x.brightness else ''}" for x in p.minor_stars)
            adj = "、".join(tr(x.name) for x in p.adjective_stars)
            P(f"| {tr(p.name)} | {tr(p.heavenly_stem)}{tr(p.earthly_branch)} | {maj} | {mnr} | {adj} | "
              f"{p.decadal.range[0]}–{p.decadal.range[1]} | {'身' if p.is_body_palace else ''} |")
        P("\n### 宫干飞化（本表四化用上方 SIHUA；有争议天干另列）")
        P("| 宫(干) | 化禄→ | 化权→ | 化科→ | 化忌→ |\n|---|---|---|---|---|")
        for p in zw.palaces:
            g = tr(p.heavenly_stem); row = []
            for star in SIHUA[g].split():
                q = loc.get(star); tgt = tr(q.name) if q else "?"
                row.append(f"{star}→{tgt}{'(自化)' if q is p else ''}")
            P(f"| {tr(p.name)}({g}) | " + " | ".join(row) + " |")
        for k, v in SIHUA_VARIANT.items(): P(f"- {v}")
        P("")
        if a.months:
            P("## 十、关键年流月")
            P("> 八字流月按**节气**换月（下表起始日＝该月节气交接日）；紫微流月按**农历月**（起始日＝初一）。两者不同步，不可混用。")
            P(f"> 紫微流月命宫用斗君：从流年太岁宫起正月，逆数到生月（农历{abs(lu.getMonth())}月），再起子时顺数到生时（序号{hi % 12}）；流月四化用该农历月的月干（五虎遁）。")
            for yr in [int(x) for x in a.months.split(",") if x]:
                gz_y = Solar.fromYmd(yr, 7, 1).getLunar().getYearInGanZhiByLiChun(); dy = dayun_of(yr)
                # 八字：按节气
                P(f"\n### {yr}（{gz_y}）八字流月\n| 月柱 | 起（交节日） | 止 | 与原局/运/岁结构 |\n|---|---|---|---|")
                rows = []; prev = None; dd = datetime.date(yr, 1, 25)
                while dd <= datetime.date(yr + 1, 2, 10):
                    mg = Solar.fromYmd(dd.year, dd.month, dd.day).getLunar().getMonthInGanZhiExact()
                    if mg != prev: rows.append([mg, dd]); prev = mg
                    dd += datetime.timedelta(days=1)
                i0 = next(i for i, r in enumerate(rows) if r[0][1] == "寅")
                rows = rows[i0:i0 + 13]
                for i, (mgz, st_d) in enumerate(rows[:12]):
                    end = rows[i + 1][1] - datetime.timedelta(days=1) if i + 1 < len(rows) else ""
                    its = items + ([("运", dy[0], dy[1], 4)] if dy else []) + [("岁", gz_y[0], gz_y[1], 5), ("流月", mgz[0], mgz[1], 6)]
                    st = [r for r in scan(its) if "流月" in r[1]]
                    P(f"| {mgz} | {st_d} | {end} | {'；'.join(r[0]+':'+r[1]+r[2] for r in st) or '—'} |")
                # 紫微：按农历月 + 斗君
                if zw:
                    P(f"\n### {yr} 紫微流月（农历）\n| 农历月 | 初一 | 月干支 | 流月命宫（斗君） | 流月四化（禄 权 科 忌） |\n|---|---|---|---|---|")
                    ystem = gz_y[0]; ybr = gz_y[1]
                    base = ZHI.index(ybr) - (abs(lu.getMonth()) - 1) + hi % 12
                    first = {"甲": "丙", "己": "丙", "乙": "戊", "庚": "戊", "丙": "庚", "辛": "庚", "丁": "壬", "壬": "壬", "戊": "甲", "癸": "甲"}[ystem]
                    dd = datetime.date(yr, 1, 15)
                    while dd <= datetime.date(yr + 1, 2, 28):
                        L = Solar.fromYmd(dd.year, dd.month, dd.day).getLunar()
                        if L.getYear() == yr and L.getDay() == 1:
                            n = abs(L.getMonth())
                            br = ZHI[(base + n - 1) % 12]; pm = br2pal.get(br)
                            mst = GAN[(GAN.index(first) + n - 1) % 10]; mbr = ZHI[(2 + n - 1) % 12]
                            P(f"| {'闰' if L.getMonth() < 0 else ''}{n} | {dd} | {mst}{mbr} | {tr(pm.name) if pm else ''}({br}) | {SIHUA[mst]} |")
                        dd += datetime.timedelta(days=1)
    else:
        P("## 九、紫微斗数：未安装 iztro-py，无法排盘（pip install iztro-py）")

if __name__ == "__main__":
    main()
