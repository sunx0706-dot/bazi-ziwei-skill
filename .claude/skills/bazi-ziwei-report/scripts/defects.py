"""原局瑕疵逐条记账。分值、距离与减免均为本项目的离散近似。"""
from itertools import combinations

from paipan import (GAN_CHONG, GAN_HE, GAN_WX, HIDE, LIUCHONG, LIUHAI, LIUHE, LIUPO,
                    POS, SANHE, SANHUI, XING3, ZIXING, shishen)

BLADE = dict(zip("甲丙戊庚壬", "卯午午酉子"))
PATTERN = "《子平真诠》299–305 行"
BRANCH = "《子平真诠》271–281、613 行及《三命通会》2187–2312 行"
STEM = "《子平真诠》241–255、303–305 行"


def problems(stems, zs, pivot, partner, ratio, season, matches, power):
    dm, month = stems[2], zs[1]
    theme = shishen(dm, pivot)
    blade = BLADE.get(dm) == month and theme in ("劫财","比肩")
    shown = (0,1,3)
    entries = []
    used_pairs = set()

    def visible(name):
        return [i for i in shown if matches(stems[i],name)]

    def label(i):
        return POS[i]+"干"+stems[i]

    def names(indices):
        return "、".join(label(i) for i in indices)

    def roots(element):
        return [i for i,z in enumerate(zs) if any(GAN_WX[g]==element for g in HIDE[z])]

    def record(code, title, cost, evidence, meaning, source=PATTERN, relief=0, reason=""):
        assert 0 <= relief <= cost
        if reason:
            evidence += "。"+reason
        entries.append(dict(code=code, title=title, points=relief-cost, gross=cost,
                            relief=relief, evidence=evidence, meaning=meaning, source=source))

    def combined(i):
        links = [j for j in shown if abs(j-i)==1 and frozenset((stems[i],stems[j])) in GAN_HE]
        if not links:
            return False
        j = links[0]
        # 隔位的同干不自动定争合。日干紧贴争合时留待复核。
        return not any(k not in (i,j) and (
            abs(k-i)==1 and stems[k]==stems[j] or abs(k-j)==1 and stems[k]==stems[i])
            for k in range(4))

    def hit(code, title, cost, attacker, target, meaning, remedies=(), source=PATTERN,
            defer=""):
        # 同类攻击只按最近一对计，其他同类透干同时列明。只采最有力的一种救应。
        attackers = visible(attacker)
        targets = visible(target)
        if not attackers:
            return
        anchors = targets or [1]
        distance, a, t = min((abs(i-j),i,j) for i in attackers for j in anchors)
        pairs={frozenset((i,j)) for i in attackers for j in targets}
        if pairs and pairs<=used_pairs:
            record(code,title,0,names(attackers)+"与"+names(targets),meaning,source,
                   reason="同一组干支作用已记入前项，不再扣分")
            return
        used_pairs.update(pairs)
        detail = names(attackers)+"见"+(names(targets) or f"月令{month}中{pivot}")
        if distance>1:
            detail += f"，隔柱，{cost} 减半向上取整为 {(cost+1)//2}"
            cost = (cost+1)//2
            if code=="P05" and targets:
                defer="财印隔柱，不按直接克印扣分"
        if defer:
            record(code,title,0,detail,meaning,source,reason=defer)
            return
        help_options = [(0,"未满足直接减免条件")]
        if code=="P01" and theme=="伤官" and not targets:
            # 官透伤藏与官伤并透分开。月令仍有作用，支会成伤时不能按静藏减免。
            formed = [tri for tri,wx in {**SANHE,**SANHUI}.items()
                      if month in tri and set(tri)<=set(zs) and wx==GAN_WX[pivot]]
            if formed:
                detail += "。"+"、".join(formed)+"齐见，伤官虽藏，支已会成同气，不按静藏减免"
            elif distance<=1:
                help_options.append((cost//2, f"正官透、伤官只藏，月支未会齐食伤局，按静藏减 {cost//2} 分"))
            else:
                detail += "。伤官只藏，已按隔柱折减，不再叠减"
        if len(attackers)==1 and combined(a):
            j=next(j for j in shown if abs(a-j)==1 and frozenset((stems[a],stems[j])) in GAN_HE)
            # 合到唯一所用之干，不能径作合去忌神。
            if j not in targets or len(targets)>1:
                used_pairs.add(frozenset((a,j)))
                help_options.append((cost,label(a)+"与"+label(j)+"相合，本项按合去干扰减免，不认定合化"))
        for rescue in remedies:
            for i in visible(rescue):
                if i==a or i in targets or abs(i-a)>1 or combined(i):
                    continue
                rooted = bool(roots(GAN_WX[stems[i]]))
                amount = (cost+1)//2 if rooted else cost//3
                help_options.append((amount, label(i)+rescue+("有根，按一半向上取整" if rooted else "无根，按三分之一向下取整")+f"，减 {amount}"))
        amount,reason = max(help_options)
        if code=="P01":
            evidence = []
            for role in remedies:
                found = visible(role)
                hidden = [POS[i]+"支"+z+"藏"+g for i,z in enumerate(zs) for g in HIDE[z] if matches(g,role)]
                if found:
                    where = names(found)+"透"+role
                    if all(abs(i-a)>1 for i in found):
                        where += "，与"+label(a)+"隔柱，不作直接救应"
                    elif all(combined(i) for i in found):
                        where += "，被合住，不作直接救应"
                elif hidden:
                    where = "、".join(hidden)+"。"+role+"未透，不作明干救应"
                else:
                    where = role+"未见"
                evidence.append(where)
            meaning = "。".join(evidence)+"。"+("冲突已获全额减免。" if amount==cost else
                       "有缓解，仍保留部分扣分。" if amount else "本项按原扣计入。")
        record(code,title,cost,detail,meaning,source,amount,reason)
        if amount and "静藏" in reason:
            entries[-1]["mitigation"] = "静藏折减"

    officer = theme=="正官"
    wealth = theme in ("正财","偏财")
    seal = theme in ("正印","偏印")
    peer = theme in ("比肩","劫财")
    metal_winter = GAN_WX[dm]=="金" and month in "亥子丑"
    # 各格取用不同。仅考察取格核心和本次选用的配合，不将所有相克视作病。
    if officer or (not blade and partner in ("正官","官杀") and visible("正官")):
        hit("P01","伤官克官",10 if officer else 6,"伤官","正官",
            "伤官牵制所取正官。",("印星","财星"))
    if officer and max(power("财星")[0],power("印星")[0])<2:
        record("P17","孤官少辅",6,f"{month}中{pivot}，财印均不足二级","正官缺少财生或印护。",
               "《子平真诠》613–621 行")
    if theme=="伤官":
        exception = metal_winter and not visible("伤官") and (visible("财星") or visible("印星"))
        hit("P01","伤官见官",9,"正官","伤官","官伤相见。",
            ("印星","财星"),"《子平真诠》301、561–565、811、823–827 行",
            defer="冬金伤藏官透且见财印，采用调候例外，实扣 0 分" if exception else "")
    if officer or theme=="七杀" or (partner in ("正官","官杀") and visible("正官") and visible("七杀")):
        other = "正官" if theme=="七杀" else "七杀"
        hit("P02","官杀混杂",7,other,"七杀" if theme=="七杀" else "正官",
            "官杀同见，取用不专，合去干扰时按减免结算。",source="《子平真诠》305、619 行")

    if wealth or (partner=="财星" and visible("财星")):
        # 比劫力弱而财有多根时不作财轻比重。
        financial = roots("木火土金水"[("木火土金水".index(GAN_WX[dm])+2)%5])
        if len(financial)<=1 or len(visible("比劫"))>=2 or ratio>55:
            hit("P03","比劫争财",7,"比劫","财星","财的支点偏少或比劫较重，争财影响财星配合。",
                ("食伤","正官"))
    if wealth or (theme in ("食神","伤官") and visible("财星")):
        hit("P04","财生七杀",9,"七杀","财星","财转生杀，牵制财或食伤生财的路径。",("食神","印星"))
    if (seal and ratio<=55) or (partner=="印星" and visible("印星")):
        hit("P05","财星制印",8,"财星","印星","财星制印，削弱印星的生扶作用。",("比劫","官杀"))
    elif officer and ratio<40 and visible("印星"):
        hit("P05","财制辅助印星",4,"财星","印星","正官取财仍需印星生扶。印非主配合，按辅助受制计。",("比劫","官杀"))
    if seal and ratio>55 and power("印星")[0]>=2:
        hit("P06","印重又见杀生",6,"七杀","印星","印比偏重，杀再生印，增加日主一方的力量。",("食神",))
    if theme=="食神":
        hit("P07","枭神夺食",9,"偏印","食神","偏印克制月令食神，削弱食神的作用。",("财星",))
    if theme=="七杀":
        if partner=="食神" and visible("食神"):
            for code, attack, title, remedy in (("P08","印星","印制食神而护杀",("财星",)),
                                                ("P09","财星", "财转食而生杀",())):
                prior = visible(attack) and max(visible(attack))<min(visible("食神"))
                hit(code,title,8,attack,"食神","本项按财印与食神的先后计入制杀作用。",
                    remedy,"《子平真诠》771–777 行",defer="财印在食之前，采用先后例外，不扣分" if prior else "")
        elif max(power("食神")[0],power("印星")[0])<2:
            if visible("财星"):
                hit("P10","杀逢财生而少制化",11,"财星","七杀","财再生杀，食制与印化均弱。")
            else:
                record("P10","七杀少制化",8,f"{month}中{pivot}，食神和印星都不足二级","缺少可见的制杀或化杀条件。")
    if theme=="伤官" and ratio>55 and visible("印星") and not visible("伤官") and not visible("财星"):
        record("P11","伤轻而印比偏重",6,f"伤官未透，印比占 {ratio:.2f}%","再用印制伤，容易压低所需的疏导。")
    if blade:
        if power("官杀")[0]<2:
            alt = power("财星")[0]==3 and visible("食伤")
            record("P12","阳刃少制",10,f"{dm}日{month}月，官杀不足二级","本局官杀制刃不足，财透有根且见食伤时按生财减免。",
                   "《子平真诠》849–859 行", 7 if alt else 0, "财透有根并见食伤，可另循生财路径" if alt else "")
        elif visible("官杀"):
            hit("P13","制刃的官杀受食伤牵制",7,"食伤","官杀","食伤牵制制刃的官杀。",("印星",))
    elif peer:
        if not visible("财星") and not visible("正官") and visible("七杀") and visible("印星"):
            hit("P14","禄劫透杀印而无明财官",8,"七杀","印星","禄劫透杀印，食神制杀可减轻牵制。",("食神",))
        elif visible("财星") and max(power("食伤")[0],power("正官")[0])<2:
            record("P15","禄劫用财缺少通关",6,names(visible("财星"))+"透财，食伤、正官不足二级",
                   "财遇月令比劫，缺少化劫或制劫的配合。")
        elif visible("七杀") and max(power("食神")[0],power("印星")[0])<2:
            hit("P16","禄劫见杀少制",7,"七杀",theme,"用杀时缺少制伏或化解。")

        elif max(power(n)[0] for n in ("食伤","财星","官杀"))<2:
            record("P18","禄劫缺少外用",6,f"{month}中{pivot}，食伤、财、官杀均不足二级",
                   "月令比劫缺少有力的财官食伤配合。","《子平真诠》294、873 行")

    body_roots = roots(GAN_WX[dm])
    if ratio<28 and not body_roots and any(visible(n) for n in ("财星","官杀","食伤")):
        cost = 7 if ratio<18 else 5
        rescue = power("印星")[0]
        record("B3","无根又见克泄耗",cost,f"日主{dm}无同类根，印比 {ratio:.2f}%，财官杀或食伤透出",
               "按普通格计，日主承载偏紧。","《子平真诠》264、338–348 行",
               (0,1,2,4)[rescue], f"印比低于 18% 扣 7，否则扣 5。印星力量 {rescue} 级，按 0–3 级依次减 0、1、2、4")
    elif ratio>68 and not any(x["code"]=="P18" for x in entries) and max(power(x)[0] for x in ("食伤","财星","官杀"))<2:
        record("B4","印比集中又少疏导",6,f"印比 {ratio:.2f}%，食伤财官杀均不足二级",
               "按普通格计，疏导不足。","《滴天髓阐微》1249 行及下文")

    source = f"《穷通宝鉴》{season['line']} 行及下文"
    if season["missing"]:
        record("D2","调候所查诸干均缺",3,season["detail"],"首查和可替代线索都未出现。",source)
    if dm+month=="庚未" and visible("丁") and visible("癸"):
        hit("D3","癸水伤丁",4,"癸","丁","庚日未月所查丁火受制。",("戊",),source)
    if dm+month=="庚午" and visible("壬") and not any(set(s)<=set(zs) for s in ("巳午未","寅午戌")):
        earth = "戊" if visible("戊") else "己"
        hit("D4","戊己制水",4,earth,"壬","庚日午月所查壬水受土牵制。",("甲",),source)

    # 明透的关键干受冲、受合。同一对若已在格局或调候条目中核过，不作第二次扣分。
    important = {i for i in shown if stems[i]==pivot or matches(stems[i],partner)}
    handled = {frozenset(stems[k] for k in pair) for pair in used_pairs}
    stem_hits = {}
    for i,j in combinations(shown,2):
        pair = frozenset((stems[i],stems[j]))
        if pair in handled or not important.intersection((i,j)):
            continue
        desc = label(i)+"与"+label(j)
        if pair in GAN_CHONG:
            stem_hits.setdefault(pair,[]).append((4 if j-i==1 else 2,desc+"相冲"))
        elif pair in GAN_HE:
            blocked = j-i>1 or not combined(i)
            stem_hits.setdefault(pair,[]).append((0 if blocked else 3,
                desc+"五合"+("，隔柱或争合，不按独合扣分" if blocked else "，紧邻")))
    for pair, hits in stem_hits.items():
        detail = "。".join(desc for _,desc in hits)
        if len(hits)>1:
            detail+="。同种同干只取最重一次"
        cost=max(hits)[0]
        if pair in GAN_CHONG:
            record("G1","关键透干相冲",cost,detail,
                   "涉及月令所透或所取配合，本项按距离计冲力。","项目天干冲表")
        else:
            record("G2","关键透干遇合",cost,detail,
                   "本项只计紧邻独合的牵制，不按破格处理。",STEM)

    # 月令、日主根、配合根与调候首查根是当前结构的落点。
    key = {1:["月令"]}
    def mark(indices,role):
        for index in indices:
            key.setdefault(index,[]).append(role)
    mark(body_roots,"日主根")
    mark([i for i,z in enumerate(zs) if any(matches(g,partner) for g in HIDE[z])],partner+"根")
    if not season["hold"]:
        mark([i for i,z in enumerate(zs) if season["primary"] in HIDE[z]],"调候根")
    groups = {}
    full = [s for s in XING3 if set(s)<=set(zs)]
    for i,j in combinations(range(4),2):
        a,b = zs[i],zs[j]
        pair = frozenset((a,b))
        desc = f"{POS[i]}{a}与{POS[j]}{b}"
        roles = list(dict.fromkeys(key.get(i,[])+key.get(j,[])))
        if not roles:
            continue
        if pair in LIUCHONG:
            kind,cost="六冲",6
        elif pair==frozenset("子卯"):
            kind,cost="子卯刑",3
        elif a==b and a in ZIXING:
            kind,cost="自刑",2
        elif pair in LIUHAI:
            kind,cost="六害",2
        elif pair in LIUPO:
            kind,cost="六破",2
        else:
            continue
        factors = [f"{kind}起扣 {cost}"]
        if 1 not in (i,j) and not (len(body_roots)==1 and "日主根" in roles):
            cost = (cost+1)//2
            factors.append(f"未及月令或唯一日主根，减半取整为 {cost}")
        if j-i>1:
            cost = (cost+1)//2
            factors.append(f"隔柱，减半向上取整为 {cost}")
        contexts=[]
        if pair in LIUHE:
            contexts.append("同支既合又破，合优先")
        if pair in LIUCHONG and pair<=set("辰戌丑未"):
            contexts.append("四库土冲，不按所有藏干受损处理")
        if any(frozenset((zs[k],z)) in LIUHE for k in range(4) if k not in (i,j) for z in pair):
            contexts.append("另见六合")
        if any(set(tri)<=set(zs) and pair.intersection(tri) for tri in (*SANHE,*SANHUI)):
            contexts.append("另见三合或三会")
        relief = cost if pair in LIUHE else cost//2 if contexts else 0
        groups.setdefault((kind,pair),[]).append((cost-relief,cost,desc+"涉及"+"、".join(roles)+"，"+"，".join(factors),contexts))
    for (kind,pair),hits in groups.items():
        net,cost,_,contexts=max(hits)
        detail="。".join(h[2] for h in hits)
        if len(hits)>1:
            detail+="。同种同支只取最重一次"
        record("E2" if kind=="六冲" else "E3","关键支"+kind,cost,detail,
               "按受影响的支点和距离计分，同一支对只计一次。",BRANCH,cost-net,
               "、".join(contexts)+("，本项全免" if net==0 else "，减半向下取整" if contexts else ""))
        entries[-1]["branches"] = sorted(pair)
    for tri in full:
        if any(i in key and z in tri for i,z in enumerate(zs)):
            record("E4","三刑齐见",4,tri+"齐见并涉及关键支","三支合看，不能只凭刑名断事。",BRANCH)
    return entries
