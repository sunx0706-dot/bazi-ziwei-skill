"""行运新增的结构证据。十分之一分为单位，所有分档均为项目试算。"""
from paipan import (GAN_HE, GAN_WX, HIDE, LIUCHONG, LIUHE, LIUHAI, LIUPO,
                    POS, SANHE, SANHUI, XING3, ZHI_WX, ZIXING, shishen)
from evidence import citations

ELEMENTS = "木火土金水"
GROUPS = dict(比劫=("比肩","劫财"), 食伤=("食神","伤官"), 财星=("正财","偏财"),
              官杀=("正官","七杀"), 印星=("正印","偏印"))


def relative(element, dm):
    """返回比劫、食伤、财、官杀、印的下标。"""
    return (ELEMENTS.index(element)-ELEMENTS.index(GAN_WX.get(dm,dm))) % 5


def stem_evidence(base, stems, role, shown, damage, combined, rooted):
    """只填补旧规则没有裁定的分支，重官和财印关系不重复扣原局。"""
    if base["theme"] != "正官":
        return None
    count = sum(shishen(stems[2],stems[i]) in GROUPS["印星"] for i in (0,1,3))
    compromised = damage and count == 1
    weak = base["support"] < 28
    if role == "正官" and "正官" in shown and (weak or compromised):
        amount, code = 48, "Y1"
        reason = "原局正官已透，运干再透正官，印比偏低或唯一明印受制，重官加重承载"
        refs = ["z630","z529"]
    elif role == "伤官" and "七杀" not in shown and compromised:
        amount, code = 24, "Y2"
        reason = "官遇伤官，唯一明印在原局 P05 已受制。保留部分制伤可能，按半档计新增牵制"
        refs = ["z525","z393","z621"]
    elif role in GROUPS["财星"] and base["partner"] == "印星" and compromised and weak:
        amount, code = 24, "Y3"
        reason = "正官取印，唯一明印已受财制，印比不足 28%。运财再透可生官也可损印，仅计新增压力"
        refs = ["z615","z634","z393"]
    else:
        return None
    factors = []
    if combined:
        factors.append("五合牵制")
    if not rooted:
        factors.append("运干无根")
    if factors:
        reason += "。"+"、".join(factors)+"，只减半一次"
        amount //= 2
    return code, -amount, reason, refs


def branch_targets(base, zs, dm):
    roots = [i for i,z in enumerate(zs) if any(GAN_WX[h]==GAN_WX[dm] for h in HIDE[z])]
    partner = GROUPS.get(base["partner"], (base["partner"],))
    seats = [i for i,z in enumerate(zs) if any(shishen(dm,h) in partner for h in HIDE[z])]
    a1,a2 = base["dims"][0]["rows"]
    # 月令有取格依据且已见所取配合，才按月令支点查损。单凭支名不扣。
    targets = {}
    if a1["points"] and a2["points"]:
        targets[1] = ["月令"]
    if len(roots)==1:
        targets.setdefault(roots[0],[]).append("日主唯一同类根")
    if len(seats)==1 and a2["points"] and not base["partner_pending"]:
        targets.setdefault(seats[0],[]).append(base["partner"]+"唯一支根")
    return targets


def meeting(base, stems, zs, gz, checks, stem_points):
    """三支齐全只算候选。透出、有单一方向且没有争合冲破时才定分。"""
    z = gz[1]
    new = [(tri,e) for table in (SANHE,SANHUI) for tri,e in table.items()
           if z in tri and z not in zs and set(tri)<=set(zs+[z])]
    if not new:
        return None
    tri, element = new[0]
    explanation = f"新齐{tri}，候选五行为{element}"
    if len(new)>1 or any(frozenset((v,w)) in LIUCHONG for v in tri for w in zs) or any(
            frozenset((v,w)) in LIUHE for v in tri for w in zs if w not in tri):
        checks.append(explanation+"，另见冲、争合或多局并见，暂不定成化")
        return None
    exposed = list(dict.fromkeys(g for g in (stems[0],stems[1],stems[3],gz[0]) if GAN_WX[g]==element))
    if not exposed:
        checks.append(explanation+"，年、月、时干及运干均未透该五行，暂不记成局分")
        return None
    dm = stems[2]
    rel = relative(element, dm)
    required = GROUPS.get(base["partner"],(base["partner"],))
    feeds = any(shishen(dm,g) in required for g in exposed) and not base["partner_pending"]
    weak, strong = base["support"]<28, base["support"]>55
    sign = 0
    if weak and rel in (0,4):
        sign,why = 1,"补印比"
    elif strong and rel in (0,4) and not feeds:
        sign,why = -1,"印比已重再增生扶"
    elif weak and rel==3 and not feeds and not any(shishen(dm,g) in GROUPS["印星"] for g in (stems[0],stems[1],stems[3])):
        sign,why = -1,"承载偏低又增官杀且无明印"
    elif feeds and not weak and not strong:
        sign,why = 1,"接应原局所取"+base["partner"]
    if not sign:
        checks.append(explanation+"，需复核是否变格及喜忌，暂不加扣")
        return None
    value = sign*36
    explanation += "，"+"、".join(exposed)+"透，"+why+"，只取半档，仍需核化"
    if value*stem_points>0 and GAN_WX[gz[0]]==element:
        value //= 2
        explanation += "。与运干同五行同向，再减半"
    return "Y7", value, explanation, ["z546","z552","z554","z572"]


def relief(base, zs, z):
    """只核新增的一对一六合，避开原有救应、争合和新会局。"""
    if z in zs or any(frozenset((z,w)) in LIUCHONG for w in zs):
        return None
    if any(z in tri and set(tri)<=set(zs+[z]) for tri in (*SANHE,*SANHUI,*XING3)):
        return None
    for item in base["defects"]:
        if item["code"]!="E2" or item["relief"] or item["points"]>=0:
            continue
        a,b = item["branches"]
        if zs.count(a)!=1 or zs.count(b)!=1:
            continue
        if any(set(tri)<=set(zs) and set((a,b)).intersection(tri) for tri in (*SANHE,*SANHUI)):
            continue
        if any(frozenset((w,v)) in LIUHE for w in (a,b) for v in zs):
            continue
        for w in (a,b):
            if frozenset((w,z)) in LIUHE:
                value = min(24, -item["points"]*5)
                reason = f"运支{z}合{w}，或可缓解 E2 {a}{b}冲。按原实扣的一半、最多 2.4 分试算，原局不返分"
                return "Y8", value, reason, ["z273","z277","z539"]
    return None


def branch_evidence(base, stems, zs, gz, role, damage, checks, stem_points, hold_z):
    z, dm = gz[1], stems[2]
    targets = branch_targets(base,zs,dm)
    candidates = []
    projected = meeting(base,stems,zs,gz,checks,stem_points)
    if projected:
        candidates.append(projected)
    rescue = relief(base,zs,z)
    if rescue:
        candidates.append(rescue)
    for i, roles in targets.items():
        other = zs[i]
        pair = frozenset((z,other))
        prefix = f"运支{z}与{POS[i]}支{other}"
        target = "、".join(roles)
        if z in zs and z != other:
            # 旧有字对只提示重复出现，不把原局刑冲重新登记。
            if pair in LIUCHONG or pair in LIUHAI or pair in LIUPO or pair==frozenset("子卯"):
                checks.append(prefix+"的关系在原局已存在，不再按新增关系计分")
            continue
        if pair in LIUCHONG:
            if any(frozenset((v,w)) in LIUHE for v in pair for w in zs if w not in pair) or any(
                    set(tri)<=set(zs+[z]) and pair.intersection(tri) for tri in (*SANHE,*SANHUI)):
                checks.append(prefix+"相冲，另见六合或完整会局，可能解冲，暂不实扣")
                continue
            cost = 48 if "月令" in roles or "日主唯一同类根" in roles else 24
            reason = prefix+"六冲，牵动"+target
            if len(roles)>1:
                cost = min(72,cost+12)
                reason += "，多项共用一支，只提高一档"
            if zs.count(other)>1:
                reason += "，同支多见只计一次，另核冲力"
            mitigations = []
            if pair <= set("辰戌丑未"):
                mitigations.append("四库土冲")
            if base["support"] < 28 and role in GROUPS["比劫"]+GROUPS["印星"]:
                mitigations.append("本气兼有扶身条件")
            if mitigations:
                reason += "。"+"、".join(mitigations)+"，损伤减半一次"
                cost //= 2
            candidates.append(("Y5",-cost,reason+"，未认定失根或破格",["z535","z537","z539","z541","d450"]))
        elif pair not in LIUHE:
            kind = ("自刑" if z==other and z in ZIXING and zs.count(z)==1 else
                    "子卯刑" if pair==frozenset("子卯") else
                    "六害" if pair in LIUHAI else "六破" if pair in LIUPO else "")
            if kind:
                candidates.append(("Y6",-12,prefix+kind+"，涉及"+target+"，限计轻度牵制",["z613","s2289","z273"]))
    for tri in XING3:
        if z not in zs and z in tri and set(tri)<=set(zs+[z]) and any(zs[i] in tri for i in targets):
            candidates.append(("Y6",-24,"新增"+tri+"三刑齐全，涉及关键支，仍须查制化",["s2235","s2289"]))
    if not hold_z and damage and base["support"]<28 and role in GROUPS["官杀"] and sum(
            shishen(dm,stems[i]) in GROUPS["印星"] for i in (0,1,3))==1:
        candidates.append(("Y4",-36,"印比偏低，唯一明印已有 P05 实扣。运支本气增加官杀压力，印力保留一半缓冲，不按透干混杂扣分",["z393","z563","d1247"]))
    if not candidates:
        return None
    if min(x[1] for x in candidates)<0<max(x[1] for x in candidates):
        checks.append("会局与关键支牵制方向相反，两项均留待复核")
        return None
    selected = max(candidates,key=lambda x:abs(x[1]))
    if len(candidates)>1:
        checks.append("同一运支多项同向，只计最强一项。其余线索为"+"。".join(x[2] for x in candidates if x is not selected))
    return selected


def special_reading(base, gz):
    """特殊格仅列独立条件和取向，未确认时不可暗中改写普通格分数。"""
    if not base["warnings"]:
        return []
    stems,zs = map(list,zip(*base["pillars"]))
    dm = stems[2]
    result = []
    def record(title, evidence, note, *keys):
        result.append(dict(title=title, evidence=evidence, note=note,refs=citations(*keys)))
    def influence(element):
        labels = ("与"+element+"同气", "泄"+element+"气", "受"+element+"克制", "克"+element, "生"+element)
        return "，".join(name+g+labels[relative(GAN_WX[g],element)] for name,g in (
            ("运干",gz[0]),("支本气",HIDE[gz[1]][0])))
    roots = [POS[i]+"支"+z for i,z in enumerate(zs) if any(GAN_WX[h]==GAN_WX[dm] for h in HIDE[z])]
    seen = set()
    for i in (1,3):
        element = GAN_HE.get(frozenset((dm,stems[i])))
        if element != ZHI_WX[zs[1]] or element in seen:
            continue
        seen.add(element)
        keys = ["d3261","d3265","d3351"]
        proof = f"{dm}与{POS[i]}干{stems[i]}相合，月支{zs[1]}同化神{element}气。"
        proof += "、".join(roots)+"仍藏日主同类，需辨假化" if roots else "未见日主同类根，仍查印比和争合"
        if stems.count(stems[i])>1 or stems.count(dm)>1:
            proof += "，原局另有同干参与"
        note = f"若化{element}成立，"+influence(element)+"。化神有余查泄，偏弱查生扶"
        if dm=="乙" and zs[1]=="申" and stems[3]=="庚" and zs[3]=="辰":
            keys.append("q257")
            if gz[0] in "丙丁":
                note += "。《穷通宝鉴》此节另忌丙丁破化，须先证实化金"
            elif gz[0]=="戊":
                note += "。本节另取戊为用，需辨是否过旺"
        record("化"+element+"候选",proof,note,*keys)
        break
    if base["support"]<12:
        elem = max(base["elements"],key=base["elements"].get)
        check = "仍有根或印比，不直接认从" if roots or base["support"] else "未见生扶，需辨所从之神是否专一"
        record("从势候选",f"原局印比 {base['support']}%，{elem}权重最高。"+check,
               "若从"+elem+"，"+influence(elem)+"。须先辨从财、从官杀或多势并见","d3176","d3182","d3304")
    if base["support"]>80 or base["elements"][GAN_WX[dm]]>=sum(base["elements"].values())*.65:
        elem=GAN_WX[dm]
        full = [t for t,e in {**SANHE,**SANHUI,"辰戌丑未":"土"}.items() if e==elem and set(t)<=set(zs)]
        detail = "、".join(full)+"齐见" if full else "未见同气方局齐全"
        hostile = ELEMENTS[(ELEMENTS.index(elem)+3)%5]
        detail += "，仍见官杀五行" if base["elements"][hostile] else "，未见官杀五行"
        record("专旺候选",detail+"，须核是否得令成势",
               f"若{elem}专旺，"+influence(elem)+"。查泄秀及逆势克制，有无通关须另核","d834","d838","d840")
    return result
