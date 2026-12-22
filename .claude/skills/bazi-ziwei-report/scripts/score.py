#!/usr/bin/env python3
"""原局结构评分。用整数记录每笔变化，页面和文本共用同一份结果。"""
import argparse
import json
from datetime import date, datetime, time
from evidence import citations, natal_evidence, source_text
from flow import trace
from transformation import review_transform
from defects import BLADE, problems

from birth_time import birth_chart, corrected_time, nearby_jie, probes, standard_times
from luck import luck_text, schedules
from month_rules import climate
from pillar_choices import month_pillars, hour_pillars
from paipan import GAN, GAN_WX, HIDE, POS, ZHI, shishen

from patterns import describe, monthly_choices, ordinary_quality, ordinary_key
from special_patterns import special_candidates

VERSION = "3.1"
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


def tier(r):
    """层次综合既有证据，独立于百分制，不因命名再次奖惩。"""
    q = r["quality"]
    if not q["ready"] or q["state"]=="破格无救":
        return "条件不全或主线破损"
    if q["effect"]<=1 or q["state"]=="破格有救" or q.get("cap",20)<=10:
        return "有势但发挥受限"
    if q["state"]=="成中有败":
        return "成局带忌"
    if "special" not in r and not r["dims"][1]["rows"][0]["points"]:
        return "配合成立，日主无根"
    if q.get("cap",20)==20 and q["effect"]==3 and q["focus"]>=(20 if "special" in r else 2):
        return "有情有力"
    return "有配合，力量有限"


def evaluate(pillars):
    validate(pillars)
    choices = []
    for pivot, origin in monthly_choices(pillars).items():
        first = _ordinary(pillars, pivot, origin)
        choices.append(first)
        for name in first["options"]:
            if name != first["partner"]:
                choices.append(_ordinary(pillars, pivot, origin, name))
    choices.sort(key=ordinary_key, reverse=True)
    best = choices[0]
    special, rejected = special_candidates(best)
    result = special[0] if special else best
    candidates = []
    for r in special + choices:
        item = describe(r)
        item["deductions"] = [dict(code=d["code"],title=d["title"],points=d["points"],
                                   relief=d["relief"],severity=d["severity"]) for d in r["defects"]]
        item["selected"] = r is result
        if r is result:
            item["decision"] = "采用"
        elif special:
            item["decision"] = "专格优先，其他取法不叠计"
        else:
            labels = ("透干或成局依据","主路有效性","月令依据","配合有无","有效接应","受制程度","格局损伤","配合等级",
                      "本格取用条件","生克路径","同证据固定次序","月藏次序","同局透干次序")
            diff = next(label for label,x,y in zip(labels,ordinary_key(best),ordinary_key(r)) if x!=y)
            item["decision"] = diff+"比较居后"
        candidates.append(item)
    result["candidates"] = candidates + rejected
    result["quality"]["tier"] = tier(result)
    q = result["quality"]
    result["selection"] = ("专格符合独立条件，单独计分。" if special else
                           "先区分有透干或成局依据的候选，同组优先取有效主路，再比较月令、受制与发挥。")
    result["conclusion"] = (f"{result['pattern']}，判为{q['state']}（{q['tier']}）。{q['reason']}。"
                            +result["basis"]+"。"+result["conclusion"])
    result["band"] = band(result["score"])
    return result


def _ordinary(pillars, pivot, origin, chosen=None):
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
    theme = shishen(dm, pivot)
    grouped = "齐见透" in origin
    where = "、".join(p for p,g in shown if g == pivot)
    if grouped:
        clarity, title = 15,origin
    elif pivot==main and pivot in exposed:
        clarity, title = 15,"月令本气透干"
    elif pivot in exposed:
        clarity, title = 12,"月令中余气透干"
    elif month in "子午卯酉":
        clarity, title = 9,"四正月取本气"
    elif any(pivot in HIDE[z] for i,z in enumerate(branches) if i!=1):
        clarity, title = 7,"月令本气另有支藏"
    elif any(GAN_WX[g]==GAN_WX[pivot] for _,g in shown):
        clarity, title = 5,"月令本气有同五行透出"
    else:
        clarity, title = 0,"月令候选缺少旁证"
    add(0,"A1",clarity,title,f"{month}月藏{HIDE[month]}，取{pivot}，"+(where or "未透"),
        f"月令按{theme}取格，本项得 {clarity} 分。")

    options = PARTNERS[theme]
    blade = BLADE.get(dm)==month and theme in ("比肩","劫财")
    why = ""
    if blade:
        options,why = ("官杀",),"阳刃取官杀制刃"
    elif theme == "七杀":
        why = "同查印化和食制，印比少时偏印化，印比多时偏食制"
    elif theme in ("正印","偏印") and ratio>55:
        options, why = ("食伤",),"印比偏多，取食伤泄秀"
    elif theme=="伤官":
        why = "按承载和财印力量选取配合"
    partner = chosen or options[0]
    level, evidence = power(partner)
    add(0,"A2",0,f"{theme}取{partner}",evidence+("。"+why if why else ""),"")
    interference = [name for name in ("印星", "财星") if any(matches(g, name) for _, g in shown)]
    undecided = theme=="七杀" and partner=="食神" and bool(interference)
    if undecided:
        warnings.append("七杀取食神，另见" + "、".join(interference) + "透干，行运只据制化关系计分。")
    roots = [(p,i,k) for p,g,i,k in hidden if GAN_WX[g]==wx]
    root_level = 2 if any(k==0 for _,_,k in roots) else int(bool(roots))
    add(1,"B1",(0,7,12)[root_level],("日主无同类根","日主有中余气根","日主有本气根")[root_level],
        f"日主{dm}{wx}，"+("、".join(p for p,_,_ in roots) or "四支未藏同类"),
        "按最强一处根计分。")
    outlet=max(power(n)[0] for n in ("食伤","财星","官杀"))
    imprint=power("印星")[0]
    middle = 13 if roots and outlet>=2 else 7 if outlet>=2 and imprint>=2 else 0
    if ratio<28:
        side,b="印比偏少，按印星补身计分",(0,3,7,10)[imprint]
    elif ratio>55:
        side,b="印比偏多，按克泄耗计分",(0,3,7,10)[outlet]
    else:
        side="印比居中"
        b=middle
    # 边界两侧按五个百分点过渡，防止微小权重变化导致承载跳档。
    if 23<ratio<33 or 50<ratio<60:
        low = ratio<33
        side = "偏弱至居中过渡" if low else "居中至偏强过渡"
        fraction = (ratio-23)/10 if low else (60-ratio)/10
        outside = (0,3,7,10)[imprint if low else outlet]
        b = round(outside*(1-fraction)+middle*fraction)
    add(1,"B2",b,side,f"印比 {support/10:g}/{total/10:g}（{ratio:.2f}%），印星 {imprint} 级，克泄耗最高 {outlet} 级",
        "本项按根气、印星与克泄耗的组合计分。")

    # 先定位主路，再依据作用与受制程度结算 A2。
    active=[(i,POS[i]+"干"+stems[i],stems[i]) for i in (0,1,3)]
    active += [(i,POS[i]+"支"+z+"藏"+HIDE[z][0],HIDE[z][0]) for i,z in enumerate(branches)]
    if pivot!=main and pivot in HIDE[month]:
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
    flow=trace(theme,partner,blade,routes,active,matches,pivot,branches,dm)
    links,far,relations=flow["links"],flow["far"],flow["relations"]
    add(2,"C1",flow["points"],"主路与辅助路径",
        "、".join(links+far) or "未见符合本路径的紧邻组合",
        "主路直接接通 12，同柱余气接应或日干泄秀 8。辅助路径共用落点 8，经日干 6，独立旁路 4。每类仅计一次。")

    season=climate(dm,month,stems,branches,HIDE,GAN_WX)
    if season["hold"]:
        warnings.append("调候存在多种取法，本局不计调候分，也不按缺失扣分。")
    add(3,"D1",season["points"],f"{dm}日{month}月调候",
        f"《穷通宝鉴》第{season['line']}行，"+season["detail"],
        "调候不加分，也不按缺失处罚。" if season["hold"] else "本项只计第一取用，其他藏透不叠加。")
    supports=[]
    for role in (theme,partner):
        positions=sorted({i for _,g,i,_ in hidden if matches(g,role)})
        supports.append((role,positions))
    add(4,"E1",sum(2 for _,indices in supports if len(indices)>=2),"关键十神多支承托",
        "，".join(role+"见"+("、".join(POS[i]+branches[i] for i in indices) or "零处支藏") for role,indices in supports),
        "每项至少两支才计 2 分。")
    defects=problems(stems,branches,pivot,partner,ratio,season,matches,power)

    quality = ordinary_quality(partner,level,dims,defects,supports,weights,pivot,branches,flow)
    rank = "、".join(f"{n} {power(n)[0]} 级" for n in sorted(options))
    foundation = (0,3,6,8)[level]
    application = (0,3,8,12)[quality["effect"]]
    limit, limit_reason = 20, ""
    if ratio<33 and (theme in ("正财","偏财","食神") or
                     (theme,partner) in (("七杀","食神"),("伤官","财星"))):
        limit, limit_reason = max(10,round(ratio-13)), "印比少，承载受限"
    elif (theme,partner) in (("七杀","印星"),("伤官","印星")) and ratio>40:
        limit, limit_reason = max(10,round(20-(ratio-40)*2/3)), "印比已足，继续取印效力递减"
    points=min(limit,foundation+application)
    cap = f"，{limit_reason}，限 {limit} 分" if foundation+application>limit else ""
    quality.update(foundation=foundation,application=application,cap=limit,
                   credited=points,flow=flow)
    aid=dims[0]["rows"][1]
    aid["points"]=points
    aid["meaning"]=(f"{partner}存在与根气 {foundation}/8，实际接应 {application}/12{cap}。"
                    "未接通、配合局部以上受损或破格无救时发挥最多一级，配合破坏为零级。"
                    "月令缺旁证、破格有救或主路仅得 8 分时最多二级。")
    dims[0]["score"]+=points
    root_locations = "、".join(p for p,g,i,_ in hidden if i != 1 and g == pivot)
    if 23<ratio<33 or 50<ratio<60:
        side_rule = f"边界插值，外侧 {outside} 分，居中 {middle} 分，居中占 {fraction:.2%}，按未舍入权重计算后取整"
    elif ratio < 28 or ratio > 55:
        side_rule = ("低于 28%，按印星" if ratio < 28 else "高于 55%，按克泄耗最高") + "等级 0–3 依次取 0、3、7、10"
    else:
        side_rule = "28%–55% 内，有根且克泄耗至少二级取 13，次查印与克泄耗均达二级取 7，余 0"
    natal_evidence(dims, defects, season, {
        "A1": ("旁证为"+root_locations+"。" if root_locations else "") +
              f"完整方局透干或本气透 15，中余气透 12，子午卯酉未透 9，另支同藏 7，同五行异干透出 5，余 0。本局取 {clarity}",
        "A2": f"比较{rank}。基础按 0–3 级取 0、3、6、8，接应按发挥 0–3 级取 0、3、8、12。{foundation} + {application}{cap}，计 {points}",
        "B1": f"本气根 12，仅中余气根 7，无根 0。本局取 {(0,7,12)[root_level]}",
        "B2": f"{side_rule}。本局取 {b}",
        "C1": flow["calculation"],
        "D1": ("原文有分段或变例，计 0" if season["hold"] else
               f"透且有根 10，透无根 7，支藏 4，未见 0。本局取 {season['points']}"),
        "E1": "每项至少两支才得 2 分。" + "，".join(
            f"{name} {len(indices)} 支得 {2 if len(indices)>=2 else 0}" for name,indices in supports)
    })
    advantage = flow["core"]+flow["status"]
    if flow["extra_points"]:
        advantage += "，另见"+relations[-1]
    if quality["damage"]>=2:
        advantage += "，受"+quality["harm"]+"牵制"
    basis = (f"{advantage}。{pivot}{GAN_WX[pivot]}一类占 {quality['concentration']:g}%，{quality['strength']}，"
             f"主线得 {quality['focus']}/3。{partner}基础 {level} 级，发挥 {quality['effect']} 级，{quality['use']}。成格层次 {quality['integrity']}/3")
    aid["refs"] += citations("z338","z393")
    dims[2]["rows"][0]["refs"] += citations("z344","z775")
    if ratio < 12 or ratio > 80 or max(weights.values()) * 100 >= total * 65:
        warnings.append("力量高度集中。普通格计分，不另按从格或专旺加扣。")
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
    # 结论取自已入账的本盘事实，不能反向改变分数。
    pattern = f"{theme}取{partner}" if points else f"{theme}缺少{partner}配合"
    if theme=="伤官" and points:
        pattern = "伤官生财" if partner=="财星" else "伤官佩印"
    finding = f"{month}月取{pivot}为{theme}，按{pattern}计分。" if points else f"{month}月取{pivot}为{theme}，{pattern}。"
    if points:
        finding += f"{evidence}，基础 {foundation} 分，接应 {application} 分{cap}，配合实得 {points} 分。"
    finding += flow["calculation"]+"。"
    if far:
        finding += "、".join(far)+"，不算直接流通。"
    charged = sorted((d for d in defects if d["points"]<0), key=lambda d:d["points"])
    costs = "、".join(f"{d['title']}扣 {-d['points']} 分" for d in charged[:2])
    if len(charged)>2:
        costs += f"，另外 {len(charged)-2} 项扣 {-sum(d['points'] for d in charged[2:])} 分"
    finding += (costs or "本盘没有实扣项")+"。"
    if charged and charged[0]["code"]=="P01":
        finding += charged[0]["evidence"]+"。"
    if not charged and defects:
        finding += "已列出的牵制均获减免或适用例外。"

    if season["hold"]:
        finding += "调候有分支条件，计 0 分。"
    elif season["points"]:
        finding += f"调候取{season['primary']}，{season['state']}，得 {season['points']} 分。"
    if raw<0:
        finding += "扣后低于零，显示 0 分。"
    return dict(pattern=pattern,pivot=pivot,kind="普通格",quality=quality,origin=origin+"取"+pivot,
                basis=basis,paths=links,options=sorted(options),pattern_refs=citations("z312","z340","z305","z348"),
                version=VERSION, conclusion=finding, gain=None, gap=None, pillars=list(pillars), day=dm+wx,
                theme=theme, main_theme=main_theme, partner=partner, season=season,
                partner_pending=undecided, elements={k:v/10 for k,v in weights.items()}, support=round(ratio,2),
                dims=dims, base=0, bonus=plus, defects=defects, penalty=minus, raw_score=raw,
                score=score, transform=transform, warnings=warnings, band=band(score),question=None)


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
                    notes.append("边界参照使用示例时刻估算交运日，实际运期以出生记录为准。")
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
                      f"{r['day']}日主，月令本气为{r['main_theme']}。"])
        if r["warnings"]:
            lines.extend(r["warnings"])
        lines.extend([f"**{'试算 ' if r['warnings'] else ''}{r['score']} / 100 · {r['band']}**",
                      f"原局 0 + {r['bonus']} − {-r['penalty']} = {r['raw_score']} 分。"+("低于 0 分按 0 分显示。" if r['raw_score']<0 else ""), ""])
        lines.extend(["### 本盘结论", "", r["conclusion"], ""])
        lines.extend(["### 取格比较", "", r["selection"], ""])
        for c in r["candidates"]:
            value = f" · {c['score']} 分" if c['score'] is not None else ""
            if not c["selected"] and c.get("deductions"):
                value += " · 实扣 " + str(-sum(x["points"] for x in c["deductions"]))
            lines.append(f"- **{c['name']} · {c['state']}{value}**　{c['decision']}。{c['evidence']}。参照{source_text(c)}。")
        lines.append("")
        if r["transform"]:
            lines.extend(["### "+r["transform"]["title"]+"取舍（不另计分）", ""])
            for row in r["transform"]["rows"]:
                lines.append(f"- **{row['label']}**　{row['text']}。参照{source_text(row)}。")
            lines.append("")
        pros, cons = highlights(r)
        for title, group in [("优势", pros), ("不足", cons)]:
            lines.extend([f"### {title}", ""])
            for x in group[:2]:
                lines.append(f"- {x['title']}（{x['points']:+d}）。{x['evidence']}。{x['meaning']}")
            if not group:
                lines.append("本局按已列规则没有实扣项。" if title == "不足" else "没有触发加分项。")
            lines.append("")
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
                lines.append(f"| {x['code']} {x['title']} （{x['severity_before']} → {x['severity']}） | {x['gross']} | {x['relief']} | {-x['points']} | {x['evidence']}。{x['meaning']} {x['calculation']}。{x['source']} |")
        else:
            lines.append("本局未触发瑕疵规则，实扣 0 分。")
        lines.extend(["", "五行权重　" + "　".join(f"{k} {v:g}" for k,v in r["elements"].items())])
        lines.extend(luck_text(r))
        if "special" in r:
            lines.extend(["", "专格按所列原文和项目阈值独立计分，普通格调候、承载与扣分不叠加。"])
            continue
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
