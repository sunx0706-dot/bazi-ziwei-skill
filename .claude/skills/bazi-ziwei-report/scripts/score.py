#!/usr/bin/env python3
"""原局结构评分。用整数记录每笔变化，页面和文本共用同一份结果。"""
import argparse
import json
from datetime import date, datetime, time
from evidence import natal_evidence, source_text
from transformation import review_transform
from defects import BLADE, problems

from birth_time import birth_chart, corrected_time, nearby_jie, probes, standard_times
from luck import luck_text, schedules
from month_rules import climate
from pillar_choices import month_pillars, hour_pillars
from paipan import (GAN, GAN_WX, HIDE, SANHE, SANHUI, POS, ZHI,
                    shishen)

VERSION = "2.3"
ELEMENTS = "木火土金水"
GROUPS = ("比劫", "食伤", "财星", "官杀", "印星")
DIMENSIONS = [
    ("格局与配合",35),("日主承载",25),("生克流通",20),("月令调候",10),("关键支撑",10)
]
# 月令十神 → 优先检查的配合。只取最有力的一条。
PARTNERS = {
    "正官": ("印星", "财星"), "七杀": ("印星", "食神"),
    "正印": ("官杀",), "偏印": ("官杀",),
    "正财": ("食伤", "正官"), "偏财": ("食伤", "正官"),
    "食神": ("财星",), "伤官": ("财星", "印星"),
    "比肩": ("食伤", "官杀"), "劫财": ("食伤", "官杀")
}
# 把专业词转成能由当事人核对的行为问题，不根据命盘替人下结论。
CHECKS = {
    "印星": "遇到新任务时，能否先找资料、请教熟手，再把经验整理成可复用的步骤？",
    "官杀": "多人协作时，明确谁负责、何时交付，能否减少反复协调？",
    "正官": "把目标写成验收标准后，返工次数会不会减少？",
    "财星": "做出作品后，能否找真实使用者试用，用反馈决定下一步投入？",
    "食伤": "学完一项技能，能否用一件小作品或一次讲解来检验掌握程度？",
    "食神": "遇到紧迫任务，先拆成几个能交付的小步骤，是否更容易推进？",

}
TALENTS = {
    "印星": "先理解再行动。面对陌生任务时，可能擅长查资料、找范例，再把复杂方法讲清楚。",
    "官杀": "把压力转成安排。多人协作时，可能擅长明确优先级和责任边界。",
    "正官": "把目标落到标准。接手一项任务时，可能擅长明确交付条件，减少返工。",
    "财星": "重视实际反馈。做项目时，可能擅长把想法转成别人愿意使用的成果。",
    "食伤": "善用表达和创作。学到新东西后，可能擅长通过讲解、写作或做样品来巩固。",
    "食神": "把难题拆成步骤。面对时间压力时，可能擅长先交付一小部分，再逐步改进。",
}
TRADEOFFS = {
    "印星": "若资料越查越多，容易推迟动手。给准备阶段设截止时间，观察交付是否更顺利。",
    "官杀": "分工清楚能省力，但计划太满时可能不易调整。下次试着预留一段机动时间。",
    "正官": "标准清楚有利于执行，但也可能忽略例外情况。试着提前约定什么时候可以调整标准。",
    "财星": "过早追求回报可能挤压长期积累。给暂时看不到回报的学习留一小块固定时间。",
    "食伤": "想法多时可能同时启动太多事情。不妨限定在手任务数，先收尾再开新项目。",
    "食神": "细分步骤能减轻压力，但也可能忽略方向。做完第一步就核对一次最终目标。",
}
GAPS = {
    "B3":"承担新任务前，先确认时间和人手是否足够，必要时缩小任务范围。",
    "B4":"准备可能多于交付。试着先交一个小版本，约定回看日期。",
    "D2":"连续忙碌后安排一次回顾，比较调整前后的完成质量。",
    "E2":"计划受变动影响时，提前留一份备选方案，观察能否减少返工。",
}
ROUTES = {
    "正官":(("财星","正官","生"),("正官","印星","生")),
    "正财":(("食伤","财星","生"),("财星","正官","生")),
    "正印":(("官杀","印星","生"),("印星","比劫","生")),
    "食神":(("比劫","食神","生"),("食神","财星","生")),
    "伤官":(("比劫","伤官","生"),("伤官","财星","生")),
    "比肩":(("比劫","食伤","生"),("食伤","财星","生"),("官杀","比劫","制")),
}
ROUTES.update(偏财=ROUTES["正财"],偏印=ROUTES["正印"],劫财=ROUTES["比肩"])


def validate(pillars):
    if len(pillars) != 4:
        raise ValueError("请按年、月、日、时输入四柱，每柱一干一支。")
    for pos, p in zip(POS, pillars):
        if (len(p) != 2 or p[0] not in GAN or p[1] not in ZHI
                or (GAN.index(p[0]) - ZHI.index(p[1])) % 2):
            raise ValueError(f"{pos}柱不是有效的六十甲子组合，请检查。")
    year, month, day, hour = pillars
    expected = month_pillars(year[0])[(ZHI.index(month[1])-2)%12]
    if month != expected:
        raise ValueError(f"年干与月干不符，按五虎遁应为{expected}月，请核对节气。")
    if hour not in hour_pillars(day[0]):
        raise ValueError("日干与时干不符，请按五鼠遁核对时柱。")


def band(n):
    for floor,label in [(85,"多项配合"),(70,"主线清楚"),(55,"有支撑也有牵制"),
                        (40,"局部受限"),(0,"证据有限")]:
        if n>=floor:
            return label


def evaluate(pillars):
    validate(pillars)
    stems, branches = map(list, zip(*pillars))
    dm, month = stems[2], branches[1]
    wx = GAN_WX[dm]
    shown = [(POS[i] + "干" + g, g) for i, g in enumerate(stems) if i != 2]
    hidden = [(POS[i] + z + "藏" + g, g, i, k) for i, z in enumerate(branches)
              for k, g in enumerate(HIDE[z])]
    weights = dict.fromkeys(ELEMENTS, 0)
    for _, g in shown:
        weights[GAN_WX[g]] += 10
    for _, g, i, k in hidden:
        weights[GAN_WX[g]] += (15, 5, 3)[k] * (2 if i == 1 else 1)
    total = sum(weights.values())
    support = weights[wx] + weights[ELEMENTS[ELEMENTS.index(wx)-1]]
    ratio = 100 * support / total

    def matches(g, name):
        rel = (ELEMENTS.index(GAN_WX[g]) - ELEMENTS.index(wx)) % 5
        return name in (GROUPS[rel], shishen(dm, g), GAN_WX[g], g)

    def power(name):
        visible = [(label, g) for label, g in shown if matches(g, name)]
        main = [label for label, g, _, k in hidden if not k and matches(g, name)]
        minor = [label for label, g, _, k in hidden if k and matches(g, name)]
        if visible:
            label, g = visible[0]
            roots = [p for p, h, _, _ in hidden if GAN_WX[h] == GAN_WX[g]]
            if roots:
                return 3, f"{label}透出，{roots[0]}为同五行根"
            return 2, f"{label}透出，地支无同五行根"
        if main:
            return 2, main[0] + "为本气"
        if minor:
            return 1, minor[0] + "，只见中余气"
        return 0, "干支未见"

    dims = [dict(name=name, base=0, limit=limit, score=0, rows=[])
            for name, limit in DIMENSIONS]

    def add(i, code, points, title, evidence, meaning):
        dims[i]["score"] += points
        dims[i]["rows"].append(dict(code=code, points=points, title=title,
                                    evidence=evidence, meaning=meaning))

    main = HIDE[month][0]
    main_theme = shishen(dm, main)
    warnings = []
    exposed = [g for g in HIDE[month] if g in [v for _, v in shown]]
    pivot = exposed[0] if exposed else main
    theme = shishen(dm, pivot)
    if len(exposed) > 1:
        warnings.append(f"月支多干并透（{'、'.join(exposed)}），暂按{pivot}试算，需核兼格与先后。")
    for triple, element in SANHE.items():
        if month in triple and set(triple) <= set(branches) and element != GAN_WX[pivot]:
            warnings.append(f"月支参与{triple}三合，须复核主线是否变化。")
    for tri, element in SANHUI.items():
        if month in tri and set(tri)<=set(branches) and element!=GAN_WX[pivot]:
            warnings.append(f"月支参与{tri}三会，须复核主线是否变化。")
    where = "、".join(p for p,g in shown if g == pivot)
    if main in exposed:
        clarity, title = 15,"月令本气透干"
    elif exposed:
        clarity, title = 12,"月令中余气透干"
    elif len(HIDE[month])==1:
        clarity, title = 9,"月支专气"
    elif any(pivot in HIDE[z] for i,z in enumerate(branches) if i!=1):
        clarity, title = 7,"月令本气另有支藏"
    else:
        clarity, title = 0,"月令候选缺少旁证"
    add(0,"A1",clarity,title,f"{month}月藏{HIDE[month]}，取{pivot}，"+(where or "未透"),
        f"以{theme}为候选，需继续检查配合、破损和救应。")

    options = PARTNERS[theme]
    blade = BLADE.get(dm)==month and theme in ("比肩","劫财")
    why = ""
    if blade:
        options,why = ("官杀",),"阳刃先查官杀制刃"
    elif theme == "七杀":
        if ratio < 28:
            options, why = ("印星",), "印比少，先核印化杀"
        elif ratio >= 40:
            options, why = ("食神",), "印比不轻，先核食神制杀"
        else:
            why = "印化与食制均须核对"
    elif theme in ("正印","偏印") and ratio>55:
        options, why = ("食伤",),"印比偏多，先看泄秀"
    elif theme=="伤官":
        options = ("印星",) if ratio<28 else ("财星",) if ratio>55 else options
        why = "结合承载再看佩印或生财"
    partner = max(options,key=lambda name:power(name)[0])
    level, evidence = power(partner)
    points = (0,7,14,20)[level]
    undecided = theme=="七杀" and (28<=ratio<40 or (partner=="食神" and
                    any(matches(g,n) for _,g in shown for n in ("印星","财星"))))
    if theme=="七杀" and 28<=ratio<40:
        points=min(points,10)
    if theme in ("正财","偏财","食神") and ratio<28:
        points=min(points,10)
        why="印比少，食财路径需核承载"
    add(0,"A2",points,f"{theme}取{partner}",evidence+("。"+why if why else ""),
        f"{partner}有接应{theme}的条件，另查是否受制。" if points else f"未见所查{partner}，不预给配合分。")

    roots = [(p,i,k) for p,g,i,k in hidden if GAN_WX[g]==wx]
    root_level = 2 if any(k==0 for _,_,k in roots) else int(bool(roots))
    add(1,"B1",(0,7,12)[root_level],("日主无同类根","日主有中余气根","日主有本气根")[root_level],
        f"日主{dm}{wx}，"+("、".join(p for p,_,_ in roots) or "四支未藏同类"),
        "按最强一处根计分。")
    outlet=max(power(n)[0] for n in ("食伤","财星","官杀"))
    imprint=power("印星")[0]
    if ratio<28:
        side,b="印比偏少，查印星接应",(0,3,7,10)[imprint]
    elif ratio>55:
        side,b="印比偏多，查克泄耗",(0,3,7,10)[outlet]
    else:
        side="印比居中，查承载与疏导"
        b=13 if roots and outlet>=2 else 7 if outlet>=2 and imprint>=2 else 0
    add(1,"B2",b,side,f"印比 {support/10:g}/{total/10:g}（{ratio:.2f}%），印星 {imprint} 级，克泄耗最高 {outlet} 级",
        "结合根气、印星和疏导判断承载条件。")

    # A2 只测存在与根气，C 检查有位置依据的实际生克方向。每种关系至多一次。
    active=[(i,POS[i]+"干"+stems[i],stems[i]) for i in (0,1,3)]
    active += [(i,POS[i]+"支"+z+"藏"+HIDE[z][0],HIDE[z][0]) for i,z in enumerate(branches)]
    if pivot!=main:
        active.append((1,"月支"+month+"藏"+pivot,pivot))
    routes=ROUTES.get(theme,())
    if theme=="七杀":
        routes=(("七杀","印星","生"),("印星","比劫","生")) if partner=="印星" else (
            ("食神","七杀","制"),("比劫","食神","生"))
    elif theme=="伤官" and partner=="印星":
        routes=(("印星","伤官","制"),("官杀","印星","生"))
    elif theme in ("正印","偏印") and partner=="食伤":
        routes=(("比劫","食伤","生"),("食伤","财星","生"))
    elif blade:
        routes=(("官杀","劫财","制"),("财星","官杀","生"))
    links,far=[],[]
    for left,right,verb in routes:
        pairs=[(abs(i-j),a,b) for i,a,g in active if matches(g,left)
               for j,b,h in active if matches(h,right) and a!=b]
        if pairs:
            distance,a,target=min(pairs)
            if distance<=1:
                links.append(a+" "+verb+" "+target)
            else:
                far.append(a+"与"+target+"隔柱")
    add(2,"C1",10*min(2,len(links)),"生克路径",
        "、".join(links[:2]+far) or "未见符合本路径的紧邻组合",
        "只取同柱或邻柱的有效生克方向，同一路径不因重复出现加分。")

    season=climate(dm,month,stems,branches,HIDE,GAN_WX)
    add(3,"D1",season["points"],f"{dm}日{month}月调候",
        f"《穷通宝鉴》第{season['line']}行，"+season["detail"],
        "条件未定，暂缓计分。" if season["hold"] else f"先查{season['primary']}，盘中{season['state']}。另核制约与变例。")
    supports=[]
    for role in (theme,partner):
        positions=sorted({i for _,g,i,_ in hidden if matches(g,role)})
        supports.append((role,positions))
    add(4,"E1",sum(5 for _,indices in supports if len(indices)>=2),"关键十神多支承托",
        "，".join(role+"见"+("、".join(POS[i]+branches[i] for i in indices) or "零处支藏") for role,indices in supports),
        "分别看月令候选和所取配合能否在不同地支找到支点。")
    defects=problems(stems,branches,pivot,partner,ratio,season,matches,power)

    raw_partner = (0,7,14,20)[level]
    rank = "、".join(f"{n} {power(n)[0]} 级" for n in options)
    cap = f"，因承载或路径待核，{raw_partner} 分封顶为 {points} 分" if points < raw_partner else ""
    root_locations = "、".join(p for p,g,i,_ in hidden if i != 1 and g == pivot)
    paths = "、".join(a+v+b for a,b,v in routes)
    if ratio < 28 or ratio > 55:
        side_rule = ("低于 28%，按印星" if ratio < 28 else "高于 55%，按克泄耗最高") + "等级 0–3 依次取 0、3、7、10"
    else:
        side_rule = "28%–55% 内，有根且克泄耗至少二级取 13，次查印与克泄耗均达二级取 7，余 0"
    natal_evidence(dims, defects, season, {
        "A1": ("旁证为"+root_locations+"。" if root_locations else "") +
              f"本气透 15，中余气透 12，未透专气 9，另支同藏 7，余 0。本局取 {clarity}",
        "A2": f"比较{rank}，同级取先列者。按 0–3 级取 0、7、14、20，本局 {level} 级{cap}",
        "B1": f"本气根 12，仅中余气根 7，无根 0。本局取 {(0,7,12)[root_level]}",
        "B2": f"{side_rule}。本局取 {b}",
        "C1": f"查{paths}。同柱或邻柱共 {len(links)} 种，最多两种，{min(2,len(links))} × 10 = {10*min(2,len(links))}",
        "D1": ("原文有分段或变例，暂记 0" if season["hold"] else
               f"透且有根 10，透无根 7，支藏 4，未见 0。本局取 {season['points']}"),
        "E1": "每项至少两支才得 5 分。" + "，".join(
            f"{name} {len(indices)} 支得 {5 if len(indices)>=2 else 0}" for name,indices in supports)
    })
    if ratio < 12 or ratio > 80 or max(weights.values()) * 100 >= total * 65:
        warnings.append("力量高度集中，需先复核从格、专旺或偏枯。")
    transform = review_transform(pillars, defects)
    if transform:
        warnings.append(transform["summary"])
    for d in dims:
        assert d["base"]==0 and 0<=d["score"]<=d["limit"]
    plus=sum(d["score"] for d in dims)
    minus=sum(x["points"] for x in defects)
    raw=plus+minus
    score=max(0,raw)
    assert 0<=score<=100
    gain=(TALENTS[partner] if points else "配合路径尚未明确，先核实可用的资源和实际条件。")
    worst=min(defects,key=lambda x:x["points"],default=None)
    if worst and worst["points"]<0:
        gap_text=GAPS.get(worst["code"],"若关键条件突然变化，可以先列一份替代方案，再观察实际效果。")
    else:
        gap_text="优势也有使用条件。"+TRADEOFFS[partner]
    question=CHECKS[partner]
    if warnings or score==0:
        gain=gap_text=question=None
    return dict(version=VERSION, gain=gain, gap=gap_text, pillars=list(pillars), day=dm+wx,
                theme=theme, main_theme=main_theme, partner=partner, season=season,
                partner_pending=undecided, elements={k:v/10 for k,v in weights.items()}, support=round(ratio,2),
                dims=dims, base=0, bonus=plus, defects=defects, penalty=minus, raw_score=raw,
                score=score, transform=transform, warnings=warnings, band="待复核" if warnings else band(score),question=question)


def analyse(*, pillars="", date_str="", time_str="", lon=None, confirmed=False, gender="", luck=""):
    notes, reports = [], []
    if pillars:
        if date_str or time_str or lon is not None:
            raise ValueError("四柱和公历资料请任选一种。")
        values = "".join(pillars.split())
        if len(values) != 8:
            raise ValueError("请按年、月、日、时输入八个干支字。")
        result = evaluate([values[i:i+2] for i in range(0, 8, 2)])
        result["label"] = "指定四柱"
        notes.append("按提供的四柱计算，未反查出生日期。")
        if gender or luck:
            result["luck"] = schedules(result, None, gender, luck)
        if gender:
            notes.append("四柱可排八步大运。起运年龄和交运日期需用公历出生日期与具体时刻估算。")
        reports.append(result)
    else:
        try:
            day = date.fromisoformat(date_str)
            if not 1901 <= day.year <= 2099:
                raise ValueError
        except ValueError:
            raise ValueError("请填写 1901 至 2099 年间的有效公历日期。") from None
        if lon is not None and not (73 <= lon <= 136):
            raise ValueError("经度请填 73 至 136 之间的东经度数，海外出生请用已核对的四柱。")
        if not time_str:
            # 日期不足以确定时柱。仅列钟表日期的参考三柱，交节日可能有两个年月。
            partial = []
            for tm in (time.min, time(23, 59, 59)):
                dt = datetime.combine(day, tm)
                pil, _ = next(birth_chart(standard_times(dt)[0], dt))
                partial.append(" ".join(pil[:3]))
            notes.append("按钟表日期、零点换日参考三柱为 " + " 或 ".join(dict.fromkeys(partial))
                         + "。缺出生时间，无法确认时柱及跨日校正，暂不打分。")
        else:
            try:
                tm = datetime.strptime(time_str, "%H:%M").time()
            except ValueError:
                raise ValueError("时间请用 24 小时制，例如 14:30。") from None
            clock = datetime.combine(day, tm)
            standards = standard_times(clock)
            if len(standards) > 1:
                notes.append("处于夏令时回拨重复小时，按回拨前、回拨后分别核算。")
            elif standards[0] != clock:
                notes.append("按中国大陆夏令时规则减一小时。")
            if lon is None:
                notes.append("未填经度，按北京时间标准时排盘，未作真太阳时校正。")
            seen = set()
            for index, standard in enumerate(standards):
                prefix = ("回拨前" if index == 0 else "回拨后") if len(standards)>1 else ""
                solar = corrected_time(standard, lon)
                if lon is not None:
                    notes.append(f"{prefix}按东经 {lon:g}° 校正，真太阳时 {solar:%Y-%m-%d %H:%M:%S}。")
                if solar.hour in (0,23):
                    notes.append("子时按 0 点及 23 点换日核对。相同四柱在同一时制内合并。")
                for name, when in nearby_jie(standard):
                    notes.append(f"邻近{name}交节（北京时间标准时 {when:%Y-%m-%d %H:%M:%S}），交界附近请核实出生记录和历表精度。")
                for sample in probes(standard,lon,confirmed):
                    adjusted = corrected_time(sample,lon)
                    for pil, sect in birth_chart(sample,adjusted):
                        key = index, tuple(pil)
                        if key in seen:
                            continue
                        seen.add(key)
                        result = evaluate(pil)
                        label = "按输入时间" if sample == standard else "边界参照"
                        if prefix or sample != standard:
                            label = f"{prefix}{label} · 标准时 {sample:%m-%d %H:%M:%S}"
                        if adjusted.hour == 23:
                            label += " · " + ("23 点换日" if sect == 1 else "0 点换日")
                        result["label"] = label
                        result["standard_time"] = sample.isoformat()
                        result["chart_time"] = adjusted.isoformat()
                        result["reference"] = sample != standard
                        if gender or luck:
                            result["luck"] = schedules(result, sample, gender, luck)
                        reports.append(result)
            notes = list(dict.fromkeys(notes))
            if confirmed:
                notes.append("按已确认时间计算，未扩大到前后 15 分钟。")
            if len(reports) > 1:
                scores = [r["score"] for r in reports]
                notes.append(f"各候选原局试算 {min(scores)}–{max(scores)} 分，不取平均。")
                if gender:
                    notes.append("边界参照使用示例时刻估算交运日，请先核准实际时刻。")
                changed = [d["name"] for i, d in enumerate(reports[0]["dims"])
                           if len({r["dims"][i]["score"] for r in reports}) > 1]
                if len({r["penalty"] for r in reports})>1:
                    changed.append("瑕疵扣分")
                notes.append("分数变化项为" + "、".join(changed) + "。" if changed else "各项分数相同，时间依据不同。")
    if not reports and (gender or luck):
        notes.append("原局未定，暂不合成大运分。")
    return dict(version=VERSION, notes=notes, reports=reports)


DISCLAIMER = "本表按传统命理规则描述原局与行运配合。分数由项目自定，未经科学验证，不能衡量人的价值或预测现实成就。"


def highlights(r):
    rows = [row for d in r["dims"] for row in d["rows"]]
    pros = sorted((x for x in rows if x["points"] > 0), key=lambda x: -x["points"])
    cons = sorted((x for x in r["defects"] if x["points"] < 0), key=lambda x: x["points"])
    return pros, cons


def markdown(data):
    lines = [f"# 八字原局评分 · V{VERSION}", "", *data["notes"]]
    for r in data["reports"]:
        lines.extend(["", f"## {r['label']} · {' '.join(r['pillars'])}", "",
                      f"{r['day']}日主，月令本气为{r['main_theme']}，评分候选为{r['theme']}。"])
        if r["warnings"]:
            lines.extend([*r["warnings"], "普通规则暂不定级，下列试算不作正式结论。"])
        lines.extend([f"**{'试算 ' if r['warnings'] else ''}{r['score']} / 100 · {r['band']}**",
                      f"原局 0 + {r['bonus']} − {-r['penalty']} = {r['raw_score']} 分。"+("低于 0 分按 0 分显示。" if r['raw_score']<0 else ""), ""])
        if r["transform"]:
            lines.extend(["### "+r["transform"]["title"]+"复核（不另计分）", ""])
            for row in r["transform"]["rows"]:
                lines.append(f"- **{row['label']}**　{row['text']}。参照{source_text(row)}。")
            lines.append("")
        pros, cons = highlights(r)
        for title, group in [("优势", pros), ("不足", cons)]:
            lines.extend([f"### {title}", ""])
            for x in group[:2]:
                lines.append(f"- {x['title']}（{x['points']:+d}）。{x['evidence']}。{x['meaning']}")
            if not group:
                lines.append("未触发直接扣分，仍需复核取格和调候。" if title == "不足" else "没有触发加分项。")
            lines.append("")
        if r["question"]:
            lines.extend(["### 与当事人核对的假设", "", r["gain"], "", r["gap"], "",
                          "**可以这样问**　"+r["question"], ""])
        lines.extend([
                      "### 五项得分（扣分前）", "", "| 项目 | 起点 → 得分 / 满分 | 规则 | 加扣 | 依据 |",
                      "|---|---|---|---:|---|"])
        for d in r["dims"]:
            for i, x in enumerate(d["rows"]):
                name = d["name"] if not i else ""
                value = f"{d['base']} → {d['score']} / {d['limit']}" if not i else ""
                lines.append(f"| {name} | {value} | {x['code']} {x['title']} | {x['points']:+d} | {x['evidence']}。{x['meaning']} {x['calculation']}。取法参照{source_text(x)} |")
        lines.extend(["","### 瑕疵与救应",""])
        if r["defects"]:
            lines.extend(["| 规则 | 原扣 | 减免 | 实扣 | 依据 |","|---|---:|---:|---:|---|"])
            for x in r["defects"]:
                lines.append(f"| {x['code']} {x['title']} | {x['gross']} | {x['relief']} | {-x['points']} | {x['evidence']}。{x['meaning']} {x['calculation']}。{x['source']} |")
        else:
            lines.append("已查规则未发现明确瑕疵，仍需复核变格与取用。")
        lines.extend(["", "五行权重　" + "　".join(f"{k} {v:g}" for k,v in r["elements"].items())])
        lines.extend(luck_text(r))
        lines.extend(["", f"取用参照《子平真诠》第七至十二章，调候参照《穷通宝鉴》第{r['season']['line']}行及同节上下文。分值均为项目推导。"])
    return "\n".join(lines + ["", DISCLAIMER, ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--pillars", nargs="+")
    mode.add_argument("--date", dest="date_str", default="")
    parser.add_argument("--time", dest="time_str", default="")
    parser.add_argument("--lon", type=float)
    parser.add_argument("--confirmed", action="store_true")
    period = parser.add_mutually_exclusive_group()
    period.add_argument("--gender", choices=("男","女","双向"), default="", help="按四柱或公历生时自动排八步大运，公历生时可估算交运日")
    period.add_argument("--luck", default="", help="指定一个大运干支")
    parser.add_argument("--json", action="store_true")
    args = vars(parser.parse_args())
    as_json = args.pop("json")
    args["pillars"] = "".join(args["pillars"] or [])
    try:
        data = analyse(**args)
    except ValueError as e:
        parser.error(str(e))
    print(json.dumps(data, ensure_ascii=False, indent=2) if as_json else markdown(data), end="\n" if as_json else "")


if __name__ == "__main__":
    main()
