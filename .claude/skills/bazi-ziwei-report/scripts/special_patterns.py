"""专格单独立账。强度阈值、优先序、分值均为项目规则。"""
from itertools import combinations
from evidence import citations, source_text
from patterns import classify
from paipan import (GAN_WX, HIDE, LIUCHONG, LIUHE, LIUHAI, LIUPO, POS, SANHE,
                    SANHUI, XING3, ZIXING, ZHI_WX, shishen)

CYCLE = "木火土金水"
NAMES = dict(zip(CYCLE, ("曲直","炎上","稼穑","从革","润下")))


def shift(element, delta):
    return CYCLE[(CYCLE.index(element)+delta)%5]


def special_candidates(base):
    stems,zs = map(list,zip(*base["pillars"]))
    dm = stems[2]
    body = GAN_WX[dm]
    output,wealth,control,seal = (shift(body,i) for i in range(1,5))
    month = ZHI_WX[zs[1]]
    shown = [g for i,g in enumerate(stems) if i!=2]
    visible = [GAN_WX[g] for g in shown]
    seats = [ZHI_WX[z] for z in zs]
    active = seats+visible
    weights = base["elements"]
    def percent(e):
        return round(100*weights[e]/sum(weights.values()),6)
    def full(e):
        return next((tri for tri,w in {**SANHE,**SANHUI,"辰戌丑未":"土"}.items()
                     if e==w and set(tri)<=set(zs)), "")
    def rooted(e):
        return [POS[i]+z for i,z in enumerate(zs) if any(GAN_WX[g]==e for g in HIDE[z])]
    eligible, excluded = [], []

    def check(kind,name,target,conditions,refs):
        failed = [reason for passed,reason in conditions if not passed]
        fact = f"{zs[1]}月本气{month}，{target}占 {percent(target):.1f}%，印比占 {base['support']:g}%"
        if kind=="化气":
            fact += f"，{dm}与相邻{other}合，取化{target}须排除原根与逆势"
        if failed:
            excluded.append(dict(name=name,kind=kind,state="条件不足",score=None,selected=False,
                decision="不取",evidence=fact+"。"+"，".join(failed),refs=citations(*refs)))
            return
        # 以所从五行为中心。专旺重泄秀，从儿重财，化气与财杀按有余、不足分流。
        high = percent(target)>=60
        outlet = kind in ("专旺","从儿") or high
        use = shift(target,1 if outlet else -1)
        if kind=="从杀":
            use = wealth  # 印会生身，不能当作一般的泄秀。
        forbidden = {"专旺":[control], "从儿":[seal,control], "从财":[body,seal],
                     "从杀":[body,seal,output],"化气":[shift(target,3)]}[kind]
        refs = citations(*refs)
        tri = full(target)
        roots = rooted(target)
        route = "顺泄" if use==shift(target,1) else "生助"
        places = rooted(use)
        level = 3 if places and use in visible else 2 if use in active else int(bool(places))
        damage = []
        def deduct(code,title,cost,relief,detail,keys):
            item = dict(code=code,title=title,gross=cost,relief=relief,points=relief-cost,
                        evidence=detail,refs=citations(*keys),meaning="只扣本格受影响的部分。",
                        calculation=f"原扣 {cost} − 救应 {relief} = 实扣 {cost-relief}")
            item["source"] = source_text(item)
            damage.append(item)
        seen = set()
        for i,j in combinations(range(4),2):
            pair = frozenset((zs[i],zs[j]))
            if pair in seen:
                continue
            if 1 not in (i,j) and not any(seats[k] in (target,use) for k in (i,j)):
                continue
            seen.add(pair)
            if pair not in LIUCHONG:
                kind_of_hit = ("自刑" if zs[i]==zs[j] and zs[i] in ZIXING else
                               "子卯刑" if pair==frozenset("子卯") else
                               "六害" if pair in LIUHAI else "六破" if pair in LIUPO else "")
                if kind_of_hit:
                    cost = 2 if 1 in (i,j) else 1
                    deduct("S4","专格关键支"+kind_of_hit,cost,cost if pair in LIUHE else 0,
                           POS[i]+zs[i]+"与"+POS[j]+zs[j]+("，合优先" if pair in LIUHE else "，同对只计一次"),
                           ("s2289","z273"))
                continue
            mitigated = pair<=set("辰戌丑未") or any(frozenset((z,w)) in LIUHE for z in pair for w in zs if w not in pair)
            cost = 6 if 1 in (i,j) else 3
            deduct("S1","关键支受冲",cost,cost//2 if mitigated else 0,
                   POS[i]+zs[i]+"冲"+POS[j]+zs[j]+("，四库冲或另合，减半" if mitigated else "，未见合解"),("z273","d450"))
        for group in XING3:
            if set(group)<=set(zs) and any(z in group and (i==1 or seats[i] in (target,use)) for i,z in enumerate(zs)):
                deduct("S5","专格关键支三刑",4,0,group+"三刑齐见",("s2235","s2289"))
        hidden = [e for e in forbidden if e not in active and weights[e]]
        if hidden:
            deduct("S2","逆势余气",2,0,"、".join(hidden)+"只藏中余气，未透干且无本气",("d838","d3304","d3351","d3394"))
        effect = min(level,1 if any(d["points"]<=-5 for d in damage) else 3)
        state,reason = classify(damage,True)
        concentration = percent(target)
        power = 25 if concentration>=60 else 20 if concentration>=50 else 15 if concentration>=40 else 10
        def row(code,title,n,limit,evidence,rule):
            return dict(name=title,base=0,score=n,limit=limit,rows=[
                dict(code=code,title=title,points=n,evidence=evidence,meaning=rule+"。",
                     calculation=f"本项 {n} / {limit}",refs=refs)])
        dims = [
            row("T1","得令与成局", (20 if month==target else 12)+(15 if tri else 0),35,
                fact+"，"+(tri+"齐见" if tri else "未成完整方局"),"本气当令 20，借局得势 12，完整方局或四库另计 15"),
            row("T2","力量集中",power,25,f"{target}占 {concentration:.1f}%","不足 40%、40%、50%、60% 起依次计 10、15、20、25"),
            row("T3","用神发挥",(0,5,12,20)[effect],20,f"取{use}{route}，"+("透干" if use in visible else "未透干")+"，支根"+("、".join(places) or "未见"),
                "未见 0，仅余气 5，透或本气 12，透且有根 20，关键受损最多 5"),
            row("T4","透干引领",10 if target in visible else 0,10,
                "日干以外透"+"、".join(shown),f"日干之外透{target}计 10"),
            row("T5","支根分布",min(10,len(roots)*4),10,
                f"{target}根见"+"、".join(roots),"每一支有根计 4，最多 10")]
        bonus = sum(d["score"] for d in dims)
        penalty = sum(d["points"] for d in damage)
        basis = f"{target}占 {concentration:.1f}%，力量得 {power}/25。取{use}{route}，发挥得 {dims[2]['score']}/20"
        quality = dict(state=state,reason=reason,ready=True,concentration=round(concentration,2),
                       use=use+route,effect=effect,focus=power,rank=level,connected=effect>=2)
        eligible.append(dict(base,kind=kind,pattern=name,theme=name,partner=use+route,pivot=target,
            pattern_refs=refs,origin=fact,quality=quality,basis=basis,paths=[route],options=[use+route],
            dims=dims,defects=damage,bonus=bonus,penalty=penalty,raw_score=bonus+penalty,
            score=max(0,bonus+penalty),transform=None,warnings=[],partner_pending=False,
            special=dict(target=target,use=use,forbidden=forbidden,high=high,group=tri),
            conclusion=f"本格以{target}为主，"+(tri+"齐见，" if tri else "")+
            f"所用{use}"+("有支根" if places else "缺少支根")+f"。专格共加 {bonus} 分、实扣 {-penalty} 分。"))

    review = base["transform"]
    if review:
        t = review["element"]
        # 化神与日主同类时，改查合中改变五行的一干，避免把化神的根当作反证。
        other = next(g for g in review["pair"] if g!=dm)
        changing = body if body!=t else GAN_WX[other]
        helpers = [GAN_WX[g] for g in shown if g!=other and GAN_WX[g]!=t]
        root_name = "日主" if body!=t else "合干"+other
        check("化气",review["title"],t,[
            (sum(g in review["pair"] for g in shown)==1,"合干重见"),
            (month==t,"化神不得月支本气"),
            (not rooted(changing),root_name+"仍有根"),
            (not any(e in (changing,shift(changing,-1)) for e in helpers),root_name+"印比仍透"),
            (active.count(t)>=3 and percent(t)>=40,"化神不足三处或未达四成"),
            (shift(t,3) not in seats+helpers,"化神受克")],("d3261","d3265","d3351"))
    check("专旺",NAMES[body]+"格",body,[
        (month==body,"日主未得令"),(full(body),"同气三合、三会或四库未齐"),
        (control not in active,"官杀透干或占支本气"),(percent(body)>=40,"同气不足四成")],("d834","d838","d840"))
    # 食伤方局完整且无冲时，局内杂支不另外当作独立的官印本气（如寅卯辰中的辰）。
    tri = full(output)
    if any(frozenset((a,b)) in LIUCHONG for a in tri for b in zs):
        tri = ""
    independent = visible+[ZHI_WX[z] for z in zs if z not in tri]
    check("从儿","从儿格",output,[
        (month==output,"月建非食伤"),(active.count(output)>=3 and percent(output)>=40,"食伤未达三处四成"),
        (wealth in active,"无明财或本气财承接"),(seal not in independent and control not in independent,"印或官杀透干、得本气")],
        ("d3388","d3390","d3394"))
    for kind,t in (("从财",wealth),("从杀",control)):
        checks = [(not weights[body] and not weights[seal],"仍见印比生扶"),
                  (month==t or full(t),"所从五行不得令又未成局"),
                  (percent(t)>=50 and active.count(t)>=3,"所从五行未达三处五成")]
        if kind=="从杀":
            checks.extend([(any(shishen(dm,g)=="七杀" for g in shown+[HIDE[z][0] for z in zs]),"未见明杀或本气杀"),
                           (output not in active,"食伤制杀")])
        check(kind,kind+"格",t,checks,("d3176","d3182","d3304"))
    return eligible, excluded
