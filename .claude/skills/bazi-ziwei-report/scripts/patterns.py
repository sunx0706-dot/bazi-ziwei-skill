"""普通格的取用、成败和用神效力。所有数值是项目约定。"""
from evidence import citations
from paipan import GAN_WX, HIDE, LIUCHONG, SANHE, SANHUI, shishen

# 专门看配合所受的影响，普通的柱间相克不一律算格局破损。
AFFECTS = {"印星":{"P05"}, "正官":{"P01","P02"}, "官杀":{"P01","P02","P13"},
           "财星":{"P03","P04"}, "食神":{"P07","P08","P09"}, "食伤":{"P07"}}
LEVELS = ("已化解或不扣","轻微瑕疵","局部受损","关键用神受损","格局破坏")
# 在其他证据完全相同的情况下使用，独立于候选传入顺序。
FALLBACK = ("正官","印星","食神","食伤","财星","官杀")


def impact(item):
    n = -item["points"]
    code = item["code"]
    if n <= 0:
        return 0
    if code.startswith("P") or code.startswith("S"):
        return 4 if n>=8 else 3 if n>=5 else 2 if n>=3 else 1
    return 3 if n>=5 and code=="E2" else 2 if n>=3 else 1


def classify(defects, ready):
    for d in defects:
        d["severity"] = LEVELS[impact(d)]
        d["severity_before"] = LEVELS[impact(dict(d,points=-d["gross"]))]
    broken = [d for d in defects if d["severity_before"]==LEVELS[4] and not d.get("mitigation")]
    key = [d for d in defects if impact(d)>=3]
    if broken and all(d["points"]==0 for d in broken):
        state = ("成中有败" if key else "败中有成") if ready else "未成格"
    elif broken:
        if any(impact(d)==4 for d in broken):
            state = "破格无救"
        elif ready and not key:
            state = "败中有成"
        else:
            state = "破格有救"
    elif not ready:
        state = "未成格"
    elif key or any(impact(d)>=2 and d["code"].startswith(("P","S")) for d in defects):
        state = "成中有败"
    else:
        state = "成格"
    reason = "具备取格及配合条件" if ready else "核心条件未齐"
    for d in sorted(defects,key=lambda x:(x not in broken,-impact(x),-x["gross"],x["points"])):
        if d["gross"] and (d in broken or d in key or d["points"]<0):
            reduction = d.get("mitigation","减免")
            reason += f"，{d['title']}原扣 {d['gross']}、{reduction} {d['relief']}、实扣 {-d['points']}"
            break
    return state, reason


def monthly_choices(pillars):
    stems,zs=map(list,zip(*pillars))
    month=zs[1]
    shown=stems[:2]+stems[3:]
    # 本气、透出的中余气，以及月令所参与且有透干支持的完整方局。
    choices={HIDE[month][0]:"月令本气"}
    for g in HIDE[month][1:]:
        if g in shown:
            choices[g]="中余气透干"
    for tri,element in {**SANHE,**SANHUI}.items():
        if month not in tri or not set(tri)<=set(zs):
            continue
        if any(frozenset((a,b)) in LIUCHONG for a in tri for b in zs):
            continue
        for g in shown:
            if GAN_WX[g]==element:
                choices[g]=tri+"齐见透"+g
    return choices


def ordinary_quality(partner,level,dims,defects,supports,weights,pivot,zs,flow):
    """把原 E1 的十分上限分给根的分布、主线集中度和实际发挥。"""
    main=dims[0]["rows"][0]

    impaired=[d for d in defects if d["points"]<0 and (
        d["code"] in AFFECTS[partner] or d["code"] in ("G1","G2") or
        (d["code"]=="E2" and len(supports[1][1])==1 and zs[supports[1][1][0]] in d["branches"]))]
    blocked=max((impact(d) for d in impaired),default=0)
    connected=flow["connected"]
    ready=bool(main["points"] and level>=2 and connected)
    state,reason=classify(defects,ready)
    if blocked>=2 and state in ("成格","败中有成"):
        state="成中有败"
    if not ready:
        missing = "、".join(label for absent,label in [(not main["points"],"月令旁证不足"),(level<2,"配合弱"),(not connected,"路径未接通")] if absent)
        reason=reason.replace("核心条件未齐",missing)
    effect = min(level,3 if connected else 1,0 if blocked==4 else 1 if blocked>=2 else 3)
    if state=="破格无救":
        effect=min(1,effect)
    elif not main["points"] or state=="破格有救" or flow["core_points"]==8:
        effect=min(2,effect)
    harm = "、".join(d["title"] for d in impaired) or "没有直接伤及所取配合的实扣"
    use = ("无有效接应","作用有限","可以接应","接应有力")[effect]
    d=dims[4]
    d["name"]="支撑与成格层次"
    rootrow=d["rows"][0]
    rootrow["meaning"]="月令主线和配合各有两处以上支撑，各计 2 分。"
    concentration = weights[GAN_WX[pivot]]*100/sum(weights.values())
    strength = "集中" if concentration>=40 else "有势" if concentration>=25 else "较分散"
    focused = (3 if concentration>=40 else 2 if concentration>=25 else 1) if connected and level>=2 else 0
    if not main["points"] or blocked>=3 or state=="破格无救":
        focused=0
    if concentration>=65 and flow["extra_points"]<6:
        focused=min(1,focused)
    def append(code,title,evidence,value,calculation,refs):
        d["rows"].append(dict(code=code,title=title,points=value,evidence=evidence,
                         meaning=calculation+"。",calculation=f"本项 {value} / 3",refs=citations(*refs)))
    append("E5","主线力量",f"{pivot}属{GAN_WX[pivot]}，该五行占 {concentration:.1f}%，{strength}",focused,
           "占比低于 25%、达 25%、达 40% 依次得 1、2、3。配合未接通、低于二级、月令无依据、配合关键受损或破格无救计 0。达 65% 且无连续辅助路径最多 1",["z338","z342","z348"])
    # A2 已按接应等级计分。此处只认整条结构在损伤后的保留程度。
    integrity = (0 if not ready or state=="破格无救" else
                 1 if state=="破格有救" or blocked>=2 else
                 2 if state=="成中有败" or not flow["extra_points"] else 3)
    append("E6","成格层次",f"{state}。"+harm,integrity,
           "未齐或破格无救 0，破格有救或配合局部以上受损 1，成中有败或无辅助路径 2，其余 3",
           ["z299","z303","z305","z344"])
    d["score"]=sum(r["points"] for r in d["rows"])
    return dict(state=state,reason=reason,ready=ready,
                strength=strength, concentration=round(concentration,2),use=use,effect=effect,
                connected=connected,rank=level, damage=blocked,focus=focused,integrity=integrity,harm=harm)


def ordinary_key(r):
    # 月令依据优先，排除无效配合后再比较通关与受制，不以总分反推取格。
    q=r["quality"]
    main=r["dims"][0]["rows"][0]["points"]
    monthly=4 if "齐见透" in r["origin"] else 3 if main==15 else 2 if main==12 else 1 if main else 0
    shown={shishen(r["day"][0],p[0]) for i,p in enumerate(r["pillars"]) if i!=2}
    prefer={"正官":"印星" if "伤官" in shown or r["support"]<28 else "财星",
            "七杀":"印星" if r["support"]<34 else "食神",
            "伤官":"印星" if r["support"]<40 else "财星"}.get(r["theme"])
    # 有同等或更强月令依据的实质接应优先。透干、完整会局不可被未透本气随意绕过。
    grounded = int(monthly>=2)
    viable = (1 + int(q["effect"]>=2 and q["cap"]>10)
              if q["ready"] and q["state"]!="破格无救" else 0)
    return (grounded, viable, monthly, int(q["rank"]>0), q["effect"], -q["damage"], -max(map(impact,r["defects"]),default=0), q["rank"],
            int(r["partner"]==prefer), len(r["paths"]), -FALLBACK.index(r["partner"]),
            -(HIDE[r["pillars"][1][1]]+ "甲乙丙丁戊己庚辛壬癸").index(r["pivot"]),r["pivot"])


def describe(r):
    q=r["quality"]
    return dict(name=r["pattern"], state=q["state"], score=r["score"], kind=r["kind"],
                evidence=r["origin"]+"。"+q["reason"]+"。"+r["basis"],
                refs=r["pattern_refs"])
