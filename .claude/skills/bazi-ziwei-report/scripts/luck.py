"""固定原局，按每步运干、运支的新增作用计算变化。内部以十分之一分记账。"""
from period_patterns import direct_relief, special_rows, transition
from birth_time import lunar_at, periods as dated_periods
from defects import BLADE
from luck_structure import branch_evidence, special_reading, stem_evidence
from evidence import citations, source_text
from pillar_choices import CYCLE
from paipan import (GAN_HE, GAN_WX, HIDE, LIUCHONG, LIUHE, LIUPO, LIUHAI, POS,
                    SANHE, SANHUI, GAN, ZIXING, XING3, shishen)

PEERS, OUTPUT, WEALTH, OFFICERS, SEALS = GROUPS = (
    ("比肩","劫财"), ("食神","伤官"), ("正财","偏财"), ("正官","七杀"), ("正印","偏印"))
ALIASES = dict(zip(("比劫","食伤","财星","官杀","印星"), GROUPS))
# V2.0 中 16、24 各乘 0.3 的边际影响，取消原局向 60 靠拢的常数项。
STEM_LIMIT, BRANCH_LIMIT = 48, 72


def combined(base, change):
    return min(100, max(0, round(base + change, 1)))


def pattern_effect(base, role, shown):
    """运干与格局的明确配合、破坏及例外。返回方向、解释、原文行号。"""
    t, partner = base["theme"], base["partner"]
    seal = bool(shown.intersection(SEALS))
    wealth = bool(shown.intersection(WEALTH))
    food, kill, officer = (n in shown for n in ("食神","七杀","正官"))
    if t == "正官":
        if role in OUTPUT and kill:
            return None, "官带杀，食伤兼有制杀与制官两面，不单按伤官克官扣分", "z638"
        if role == "伤官":
            if seal:
                return None, "官遇伤官，明印有制伤作用，不扣常规全额", "z525"
            return -1, "伤官克正官，原局未透印星制伤", "z521"
        if role == "七杀" and officer:
            return -1, "正官已透，运再透七杀，按官杀混杂计", "z630"
        if "伤官" in shown and role in SEALS:
            return 1, "原局伤官透出，印可制伤护官，此处只计运印的新增作用", "z305"
        if role == "食神" and partner == "财星" and wealth and not seal:
            return -1, "正官以明财为辅，行食神运有制官之虑，未见明印", "z632"
    elif t in WEALTH:
        if role == "七杀":
            if food:
                return None, "财遇杀而原局食神已透，有食制与转生两种作用，不单按财生杀扣分", "z525"
            return -1, "财生杀而原局未透食神制杀", "z521"
        if role == "食神" and kill:
            return 1, "财格带杀，食神可制杀兼生财", "z305"
        if role == "伤官" and officer:
            return (None if seal else -1), "财生明官又逢伤官，"+("明印有制伤作用，不按无印扣分" if seal else "未见明印保护"), "z670"
    elif t in SEALS:
        if role in WEALTH and partner == "官杀" and kill and not officer:
            return -1, "印取明杀相生，财会损印并转生杀", "z718"
        if wealth and role == "劫财" and base["support"] <= 55:
            return 1, "印遇明财，劫财可制财以护印", "z722"
        if partner == "食伤" and role == "正官" and shown.intersection(OUTPUT):
            return -1, "印取明食伤疏导，再见官生印，疏导受阻", "z716"
    elif t == "食神":
        if kill and role in WEALTH:
            return None, "食带杀又见财，兼有食制和财生杀，本项不单取一方", "z760"
        if role == "偏印":
            if wealth or kill:
                return None, "枭印与食神相见，另有明财或七杀，不单按枭神夺食处罚", "z305"
            return -1, "偏印夺食，未见明财护食或明杀另取", "z301"
    elif t == "七杀":
        if partner == "食神" and food:
            if role in SEALS:
                return (None if wealth else -1), "食神制杀遇印制食"+("，明财又能制印，此项不扣" if wealth else "，未见明财制印"), "z794"
            if role == "正官":
                return -1, "七杀用明食制伏，再透正官有混杂之虑", "z794"
        if partner == "印星" and seal and role in WEALTH:
            return -1, "七杀取明印化杀，财运制印又助杀", "z796"
    elif t == "伤官" and partner == "印星" and seal:
        if role in WEALTH:
            if wealth:
                return None, "财印原已同透，运财重复出现，不再直接扣分", "z838"
            return -1, "伤官佩印，运财牵制所用的印", "z836"
        if role in OFFICERS:
            return (None if kill and role=="正官" else 1), ("官杀混透，生印与混杂并见，不计生印分" if kill and role=="正官" else "官杀生所佩之印"), "z836"
    elif t in PEERS:
        if BLADE.get(base["day"][0]) == base["pillars"][1][1]:
            if officer and kill:
                return None, "阳刃官杀并透，不单按官或杀一方计分", "z868"
            if officer and role in OUTPUT:
                return -1, "阳刃用明官，食伤会牵制制刃之官", "z864"
            if kill and role == "食神":
                return None, "阳刃用杀逢食制，制杀与制刃并见，本项不单取一方", "z866"
        elif officer and role == "伤官":
            return (None if seal else -1), "禄劫用官遇伤，"+("印已透，按有印护官免扣" if seal else "未见明印护官"), "z904"
        elif wealth and not officer and role in OUTPUT:
            return 1, "禄劫见明财，食伤可化劫生财", "z519"
    return None


def branch_contacts(zs, z):
    """记录所有落点。冲或新齐的三合三会暂停支分，普通合刑害破仅列线索。"""
    contacts, hold = [], False
    for i, other in enumerate(zs):
        pair = frozenset((z, other))
        kinds = [name for table,name in ((LIUCHONG,"六冲"),(LIUHE,"六合"),(LIUHAI,"六害"),(LIUPO,"六破"))
                 if pair in table]
        if pair == frozenset("子卯"):
            kinds.append("子卯刑")
        if z == other and z in ZIXING:
            kinds.append("自刑")
        if kinds:
            old = z in zs and (z != other or zs.count(z) > 1)
            contacts.append(f"运支{z}与{POS[i]}支{other}见{'、'.join(kinds)}"
                            + ("（原局已有该关系，不重复计分）" if old else ""))
        hold |= pair in LIUCHONG
    for table, name in ((SANHE,"三合"),(SANHUI,"三会"),(XING3,"三刑")):
        for tri in table:
            if z in tri and z not in zs and set(tri) <= set(zs+[z]):
                contacts.append(f"运支{z}补齐{tri}{name}")
                hold |= name != "三刑"
    return contacts, hold


def luck_score(base, gz):
    if gz not in CYCLE:
        raise ValueError("大运须为一个有效干支，如乙酉。")
    stems, zs = map(list, zip(*base["pillars"]))
    dm, theme, partner = stems[2], base["theme"], base["partner"]
    shown = {shishen(dm,g) for i,g in enumerate(stems) if i != 2}
    ratio, season = base["support"], base["season"]
    weak, strong = ratio < 28, ratio > 55
    seal_exposed = bool(shown.intersection(SEALS))
    seal_damaged = any(d["code"] == "P05" and d["points"] < 0 for d in base["defects"])
    contacts, hold_z = branch_contacts(zs,gz[1])
    rows = []
    notes = []
    if contacts:
        notes.append("。".join(contacts)+"。同一作用不重复计分")
    if "special" in base:
        return _finish(base,gz,special_rows(base,gz,(STEM_LIMIT,BRANCH_LIMIT)),notes)
    if base["warnings"]:
        notes.append("本步沿用原局的普通格取法")
    stem_role = shishen(dm,gz[0])
    stem_rule = pattern_effect(base,stem_role,shown)
    for branch, g, cap in ((False,gz[0],STEM_LIMIT),(True,HIDE[gz[1]][0],BRANCH_LIMIT)):
        role = shishen(dm,g)
        support = role in PEERS+SEALS
        reasons, refs, holds, factors = [], ["z517"], [], []
        roots = [("运" if i==4 else POS[i])+z+"藏"+h for i,z in enumerate(zs+[gz[1]])
                 for h in HIDE[z] if GAN_WX[h]==GAN_WX[g]]
        if branch:
            title = f"运支{gz[1]} · 本气{g}（{role}）"
            hidden = "、".join(h+shishen(dm,h) for h in HIDE[gz[1]])
            evidence = f"{gz[1]}藏{hidden}。本气用于查扶抑和配合，支与原局的作用单列，藏干不直接当成透干"
            refs += ["z561","z574"]
            if hold_z:
                holds.append("冲或新会局改变原有支撑，本气不另计，只计独立的结构作用")
                refs.extend(["z539","z546"])
            if contacts:
                refs.append("z273")
            if role in PEERS:
                if not any(GAN_WX[c]==GAN_WX[dm] for z in zs for c in HIDE[z]):
                    reasons.append(f"原局 B1 无同类根，{gz[1]}为日主新增同类根，原局 B1 保持原值")
                    refs.append("z264")
        else:
            title = f"运干{g}（{role}）"
            evidence = "同五行根见"+"、".join(roots) if roots else "原支与运支均无同五行根"
            refs.append("z574")
            matches = [POS[i]+"干"+v for i,v in enumerate(stems) if frozenset((g,v)) in GAN_HE]
            if matches:
                holds.append(f"{g}与{'、'.join(matches)}五合，按有合意处理，不单计该干常规分")
                refs.append("z523")
            if g in HIDE[zs[1]] and g not in stems[:2]+stems[3:]:
                reasons.append(f"月支{zs[1]}所藏{g}在运干透出，透出本身不作补格加分")
                refs.extend(["z548","z570"])
            if dm+zs[1]=="庚午" and g in "戊己" and "壬" in stems and not season["hold"]:
                holds.append("庚日午月壬已透，戊己兼有扶身和制水作用，不单取一方")
                refs.extend(["q1416","q1418"])

        # 格局、承载、调候分别列证。方向不一则暂停，同一字至多一笔。
        signals = []
        def consider(sign, detail, ref):
            refs.append(ref)
            if sign is None:
                holds.append(detail)
            else:
                signals.append(sign)
                reasons.append(("有利条件 · " if sign>0 else "不利条件 · ")+detail)

        special = None if branch else stem_rule
        if special:
            consider(*special)
        if weak and support:
            consider(1, f"印比 {ratio:g}% 低于 28%，{role}可扶助{base['day']}", "d1247")
        elif strong and support:
            consider(-1, f"印比 {ratio:g}% 高于 55%，{role}继续增加生扶", "d1247")
        elif strong and role in OUTPUT:
            consider(1, f"印比 {ratio:g}% 高于 55%，{role}可疏导", "d1247")
        elif weak and role in OFFICERS and not seal_exposed:
            consider(-1, f"印比 {ratio:g}% 低于 28%，原局无明印，{role}增加克制", "d1247")
        if role in ALIASES.get(partner,(partner,)) and not special:
            if base["partner_pending"] or (weak and not support):
                conflict = "原局 A2 取用有分歧" if base["partner_pending"] else f"印比 {ratio:g}% 低于 28%，日主承载偏低"
                consider(None, f"虽接应{theme}所取{partner}，但{conflict}", "z519")
            else:
                consider(1, f"接应 A2 中{theme}所取的{partner}", "z519")
        if g == season["primary"] and not season["hold"] and season["state"]=="未见":
            consider(1, f"补入 D1 原局未见的调候首查干{g}，计入调候接应", f"q{season['line']}")
        if len(set(signals))>1:
            holds.append("同一字兼有利弊，常规项按 0 分处理")
        elif len(signals)>1:
            reasons.append("多项同向，只记一次")
        if not signals and not holds:
            reasons.append(f"{role}未触发常规格局、扶抑或调候增减条件")
        sign = 0 if holds or not signals else signals[0]
        if sign > 0:
            for defect in base["defects"]:
                code = defect["code"]
                if not defect["points"]:
                    continue
                linked = ((code=="B3" and support) or (code=="B4" and role in OUTPUT)
                          or (code=="D2" and g==season["primary"])
                          or (not branch and (
                              (code=="P01" and theme=="正官" and role in SEALS)
                              or (code=="P04" and theme in WEALTH and role=="食神")
                              or (code=="P05" and theme in SEALS and role=="劫财")
                              or (code=="P15" and role in OUTPUT))))
                if linked:
                    reasons.append(f"可缓解原局 {code}「{defect['title']}」，实扣 {-defect['points']} 分保留，不另返分")
                    if code.startswith("P"):
                        refs.append("z305")
        checks, conflicts = [], []
        if branch:
            extra = branch_evidence(base, stems, zs, gz, role, seal_damaged, checks, rows[0]["points"], hold_z, conflicts)
            if conflicts:
                for code, _, explanation, keys in conflicts:
                    checks.append(code+" "+explanation+"（与其他结构作用冲突，未计入）")
                    refs.extend(keys)
                reasons.append("同一运支的结构作用方向相反，各项均不计分，独立本气按原规则处理")
            if role == "七杀" and theme == "正官" and "正官" in shown:
                checks.append("支藏七杀不直接套用运干官杀混杂")
                refs.append("z563")
        else:
            extra = stem_evidence(base, stems, role, shown, seal_damaged, bool(matches), bool(roots))
        if not extra and weak and role in OFFICERS and seal_exposed:
            checks.append("已见明印，未触发无明印增压条件。此处不再追加无印扣分")
        if not extra and not branch and theme=="正官" and role=="正官" and "正官" in shown:
            checks.append("正官再透，未同时满足承载偏低或唯一明印受制，不按重官扣分")
            refs.append("z630")
        units = sign*cap
        if sign and not branch and not roots:
            units //= 2
            factors.append("运干无同类根，减半")
        if branch and rows[0]["points"]*sign > 0 and GAN_WX[g] == GAN_WX[gz[0]]:
            units //= 2
            factors.append("与运干同五行同向，减半")
        # 有根运干明确破坏原取法时，运支的泛化生扶只能缓冲，直接制化仍照常计。
        if (branch and units>0 and stem_rule and stem_rule[0]==-1 and
                rows[0]["points"]==-STEM_LIMIT/10 and base["quality"]["ready"] and
                base["quality"]["state"]!="破格无救" and not direct_relief(stem_role,role)):
            units //= 2
            factors.append("Y9 运干直接破格，运支未制化该损伤，常规助力减半")
            refs.extend(["z517","z521","z525","z561"])
        ledger = []
        if units:
            ledger.append(dict(code="本气" if branch else "运干",points=units/10,
                               reason="、".join(factors) or "按本项幅度"))
        if extra:
            code, value, explanation, keys = extra
            refs.extend(keys)
            if units*value>0:
                if abs(units)>=abs(value):
                    checks.append(f"{code} {explanation}。同向已计，取较大一笔")
                    value=0
                else:
                    checks.append("与原增减条件同向，改取较大一笔")
                    ledger.clear()
            if value:
                ledger.append(dict(code=code,points=value/10,reason=explanation))
                if not signals and not holds:
                    reasons.clear()
                reasons.append(code+" "+explanation)
        points = round(sum(x["points"] for x in ledger),1)
        assert abs(points)<=cap/10
        unresolved = bool(holds or conflicts)
        partial = bool(unresolved and ledger)
        status = "加分" if points>0 else "扣分" if points<0 else "不计分" if unresolved else "相抵" if ledger else "未触发"
        calc = "条件受限，本项 0 分" if unresolved else "无明确增减，记 0"
        if ledger:
            calc = " ".join(f"{item['code']} {item['points']:+g}" for item in ledger)
            if len(ledger)>1:
                calc += f" = {points:+g}"
            if factors and ledger[0]["code"] in ("本气","运干"):
                calc += "（"+"、".join(factors)+"）"
            if partial:
                calc += "。仅计独立成立的作用，其余 0 分"
        rows.append(dict(title=title,points=points,evidence=evidence,reason="。".join(reasons+holds),
                         status=status,pending=unresolved and not ledger,partial=partial,ledger=ledger,
                         checks=checks,calculation=calc,refs=citations(*refs)))
    return _finish(base,gz,rows,notes,stem_rule)


def _finish(base,gz,rows,notes,pattern_signal=None):
    change_state = transition(base,gz,rows,pattern_signal)
    if rows[0]["points"]*rows[1]["points"] < 0:
        notes.append("运干与运支作用相反，按各自分值相抵，合看整步大运")
    items = [a["points"] for x in rows for a in x["ledger"]]
    added = round(sum(n for n in items if n>0),1)
    deducted = round(-sum(n for n in items if n<0),1)
    magnitude = ("本步无实扣" if not deducted else "轻扣" if deducted<=1.2 else
                 "中等扣分" if deducted<=3.6 else "较重扣分" if deducted<=6 else "重扣")
    change = round(added-deducted,1)
    alternate = special_reading(base,gz)
    if deducted and change >= 0:
        notes.append(f"本步实扣 {deducted:g} 分，实加 {added:g} 分，抵消后"+(f"仍加 {change:g} 分" if change else "净变动为 0"))
    if not deducted and any(row["pending"] or row["partial"] for row in rows):
        notes.append("本步有未采纳的作用，按已成立的项目实扣 0 分")
    start = base["score"]
    raw = round(start+change,1)
    total = combined(start,change)
    actual = round(total-start,1)
    formula = f"{start}"+"".join(f" {'+' if x['points']>=0 else '−'} {abs(x['points']):g}" for x in rows)+f" = {raw:g}"
    if raw != total:
        formula += f"，按百分制显示 {total:g}，实际变化 {actual:+g}"
    direction = f"比原局高 {actual:g} 分" if actual>0 else f"比原局低 {-actual:g} 分" if actual<0 else "与原局同分"
    breakdown = "，".join(x["title"]+(" "+point_label(x) if x["points"] else " "+x["status"]+"（0 分）") for x in rows)
    conclusion = f"{gz}运{direction}。{breakdown}。"
    if change<0 and change_state["event"] in ("救格","补格"):
        conclusion += "局部补救成立，其他拖累更重，净分仍下降。"
    if raw != total:
        conclusion += f"净变动 {change:+g} 分，显示分限于 0 至 100。"
    conclusion += (f"{change_state['event']}（{change_state['before']} → {change_state['after']}）。"
                   f"{change_state['reason']}。")
    return dict(gz=gz, structure=change_state, conclusion=conclusion, base=start, rows=rows, change=change, raw_total=raw, total=total, delta=actual,
                formula=formula, notes=notes, added=added, deducted=deducted, magnitude=magnitude, alternate=alternate,
                provisional=bool(base["warnings"]) or any(x["pending"] or x["partial"] for x in rows))


def series_summary(periods):
    charged = sum(p["deducted"] > 0 for p in periods)
    lower = sum(p["delta"] < 0 for p in periods)
    offset = sum(p["deducted"] > 0 and p["change"] >= 0 for p in periods)
    text = f"{len(periods)} 步中有 {charged} 步实扣，{lower} 步低于原局"
    if offset:
        text += f"，{offset} 步的扣分被加分抵消"
    if any(p["delta"] != p["change"] for p in periods):
        text += "。有分数触及上下限，低于原局的步数按显示分统计"
    return text+"。"


def schedules(base, standard, gender="", manual=""):
    if gender not in ("","男","女","双向"):
        raise ValueError("请选择男、女或双向排运。")
    if manual:
        if gender:
            raise ValueError("请在指定大运和自动排运中任选其一。")
        return [dict(label="指定干支试算，不推定实际运期", periods=[luck_score(base,manual)])]
    if not gender:
        return []
    ec = lunar_at(standard).getEightChar() if standard is not None else None
    result = []
    for sex in (("男","女") if gender=="双向" else (gender,)):
        periods = []
        if ec is None:
            # 《三命通会》论大运。由月柱移一位起第一步，时辰范围不足以确定交运日。
            year, month = base["pillars"][:2]
            yang = GAN.index(year[0]) % 2 == 0
            forward = yang == (sex == "男")
            index = CYCLE.index(month)
            step = 1 if forward else -1
            for order in range(1, 9):
                gz = CYCLE[(index + step * order) % len(CYCLE)]
                periods.append(dict(luck_score(base, gz), order=order))
            timing = f"{year[0]}为{'阳' if yang else '阴'}干，从{month}月排运"
        else:
            yun = ec.getYun(int(sex=="男"),2)
            forward = yun.isForward()
            timing = f"约{yun.getStartSolar().toYmd()}起运"
            for dy, start, end in dated_periods(yun):
                periods.append(dict(luck_score(base, dy.getGanZhi()), start=start, end=end))
        label = f"{sex} · {'顺排' if forward else '逆排'} · {timing}"
        result.append(dict(label=label,periods=periods,summary=series_summary(periods)))
    return result


def luck_context(r):
    stems = [p[0] for p in r["pillars"]]
    shown = "、".join(POS[i]+"干"+g+"为"+shishen(stems[2],g) for i,g in enumerate(stems) if i != 2)
    extra = ""
    if "special" in r:
        return f"原局 {r['score']} 分。{r['pattern']}取{r['partner']}，按专格喜忌分别计运干、运支。"
    if r.get("transform"):
        extra = "下表按普通格加扣。"+r["transform"]["title"]+"的取法仅供对照。"
    return f"原局 {r['score']} 分。{r['day']}日主，{r['theme']}取{r['partner']}，印比 {r['support']:g}%。{shown}。"+extra


def point_label(row):
    """零分也保留来源，摘要与展开后的判定一致。"""
    return f"{row['points']:+g}" if row["points"] else row["status"]


def luck_text(r):
    if not r.get("luck"):
        return []
    lines = ["","### 大运入局后的整盘分", "", luck_context(r),
             "整盘分 = 固定原局分 + 运干变化 + 运支变化。每步重新从原局起算，结果限 0–100 分。"
             "运干最多 ±4.8，运支最多 ±7.2，均为项目设定。参照《滴天髓阐微》4698 行原注、4702 行任注。"]
    lines.append("条件冲突的部分计 0，独立成立的作用另列。轻重只描述实扣总数，特殊格假设不计入普通格分数。")
    if "start" in r["luck"][0]["periods"][0]:
        lines.append("起止日期为估算，不含流年。")
    if r["warnings"]:
        lines.append("原局按所列取法试算，大运沿用同一基准。")
    for series in r["luck"]:
        lines.extend(["", "#### "+series["label"], "", *([series["summary"], ""] if series.get("summary") else []),
                      "| 时段 | 大运 | 原局 | 运干 | 运支 | 实加 | 实扣 | 净加减 | 整盘分 |",
                      "|---|---|---:|---:|---:|---:|---:|---:|---:|"])
        details = []
        for p in series["periods"]:
            if "start" in p:
                when = p["start"]+" 至 "+p["end"]
            elif "order" in p:
                when = f"第 {p['order']} 步"
            else:
                when = "指定干支"
            label = p["gz"]+("（试算）" if p["provisional"] else "")
            stem, branch = p["rows"]
            net = f"{p['change']:+g}" if p["change"] else "0"
            lines.append(f"| {when} | {label} | {p['base']} | {point_label(stem)} | {point_label(branch)} | {p['added']:g} | {p['deducted']:g} | {net} | **{p['total']:.1f}** |")
            details.extend(["",p["conclusion"]+"参照"+source_text(p["structure"])+"。","",f"**{label}　{p['formula']}**　合计加 {p['added']:g}，扣 {p['deducted']:g}（{p['magnitude']}）。",""])
            for row in p["rows"]:
                details.append(f"- {row['title']} · {row['status']}。{row['evidence']}。{row['reason']}。{row['calculation']}。参照{source_text(row)}。")
                details.extend("  - 判定依据　"+c+"。" for c in row["checks"])
            details.extend("- "+n+"。" for n in p["notes"])
            for view in p["alternate"]:
                details.append(f"- **{view['title']}（不计分）**　{view['evidence']}。{view['note']}。参照{source_text(view)}。")
        lines.extend(details)
    return lines
