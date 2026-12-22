"""行运只评价本步新增条件。成败的变化与加扣共用同一批证据。"""
from evidence import citations
from luck_structure import GROUPS
from paipan import GAN_WX, HIDE, LIUCHONG, LIUHE, SANHE, SANHUI, shishen
from special_patterns import shift


def special_rows(base,gz,caps):
    spec = base["special"]
    target,use = spec["target"],spec["use"]
    kind = base["kind"]
    zs = [p[1] for p in base["pillars"]]
    rows = []
    for i,g in enumerate((gz[0],HIDE[gz[1]][0])):
        e = GAN_WX[g]
        root = any(GAN_WX[h]==e for z in zs+[gz[1]] for h in HIDE[z])
        if e in spec["forbidden"]:
            sign,why = -1,f"{e}触及{base['pattern']}忌神，逆势"
            if kind=="从儿":
                why += "，印制食伤" if e==shift(target,3) else "，官杀泄财并克身"
        elif e==use:
            sign,why = 1,"接应所用"+base["partner"]
        elif e==target:
            sign,why = (-1,"化神有余再增") if kind=="化气" and spec["high"] else (1,"顺所从之势")
        elif kind=="专旺" and e==shift(target,-1):
            sign,why = (-1,"印制已有食伤") if base["elements"][use] else (1,"无食伤，顺旺生扶")
        elif kind=="从儿" and e==shift(target,-1):
            sign,why = 1,"比劫转生食伤"
        else:
            sign,why = 0,"不是本格直接喜忌"
        value = sign*caps[i]
        if not i and not root and sign:
            value //= 2
            why += "，运干无根减半"
        if i and GAN_WX[gz[0]]==e and sign:
            value //= 2
            why += "，与运干同气同向减半"
        checks = []
        disrupted = False
        if i and gz[1] not in zs:
            for seat in dict.fromkeys(zs[1]+spec["group"]):
                pair = frozenset((seat,gz[1]))
                if pair not in LIUCHONG:
                    continue
                if pair<=set("辰戌丑未") or any(frozenset((seat,w)) in LIUHE for w in zs):
                    checks.append("运支冲"+seat+"，四库冲或另合，未按破局扣分")
                    continue
                disrupted = True
                if value<0:
                    why += "，又冲"+seat+"，同向取重一次"
                    value = min(value,-48)
                else:
                    why += "，但冲"+seat+"，暂停本气，只扣冲击月令或方局 4.8"
                    value = -48
        title = ("运支"+gz[1]+"本气" if i else "运干")+g
        ledger = [dict(code="专格运支" if i else "专格运干",points=value/10,reason=why)] if value else []
        rows.append(dict(title=title,points=value/10,evidence=f"{g}属{e}，{base['pattern']}以{target}为主，取{base['partner']}",
            reason=why,status="加分" if value>0 else "扣分" if value<0 else "未触发",
            pending=False,partial=False,ledger=ledger,checks=checks,disrupted=disrupted,calculation=f"{why}，本项 {value/10:+g}",
            refs=base["pattern_refs"]+citations("d4702","z539")))
    return rows


def direct_relief(stem_role,branch_role):
    """支本气只作局部接应，限确有制伤、制杀、制枭的三组作用。"""
    return ((stem_role=="伤官" and branch_role in GROUPS["印星"])
            or (stem_role=="七杀" and branch_role=="食神")
            or (stem_role=="偏印" and branch_role in GROUPS["财星"]))


def transition(base,gz,rows,pattern_signal=None):
    """不因净分正负认定成败。核对新透、根、会局与损伤是否实际成立。"""
    q = base["quality"]
    before = after = q["state"]
    event = "守格" if q["ready"] and not before.startswith("破格") else "原判延续"
    reason = "本步未改变原局成败条件"
    stems,zs = map(list,zip(*base["pillars"]))
    dm = stems[2]
    g,z = gz
    stem,branch = rows
    codes = {x["code"]:x for row in rows for x in row["ledger"]}
    if "special" in base:
        bad = base["special"]["forbidden"]
        threats = [h for h in (g,HIDE[z][0]) if GAN_WX[h] in bad]
        if threats or branch["disrupted"]:
            reason = "、".join(threats)+"逆"+base["pattern"]+"之势" if threats else "运支冲击月令或方局"
            if threats and branch["disrupted"]:
                reason += "，并冲月令或方局"
            if any(r["points"]>0 for r in rows):
                event,after = "破格有救","成中有败"
                reason += "，另有顺势接应"
            elif branch["points"]<0 or stem["points"]<=-4.8:
                event,after = "破格","破格无救"
            else:
                event,after = "受损","成中有败"
        elif any(r["points"]<0 for r in rows):
            event,after = "受损","成中有败"
            reason = next(r["reason"] for r in rows if r["points"]<0)
        elif q["rank"]<2 and any(GAN_WX[h]==base["special"]["use"] for h in (g,HIDE[z][0])):
            event,reason = "补格","补入原局偏弱的"+base["partner"]
    else:
        role = shishen(dm,g)
        active = stems[:2]+stems[3:]
        defects = [x for x in base["defects"] if x["points"]<0]
        damage = {x["code"] for x in defects}
        remedies = {"P01":("正印","偏印"),"P04":("食神",),"P05":("劫财",),"P15":("食神","伤官")}
        rescued = [x for x in defects if role in remedies.get(x["code"],())]
        pivot = base["pivot"]
        new = g in HIDE[zs[1]] and g not in active and "运干" in codes
        group = next(((tri,e) for tri,e in {**SANHE,**SANHUI}.items()
                      if "Y7" in codes and zs[1] in tri and z in tri and z not in zs and set(tri)<=set(zs+[z])),None)
        changed = (group and group[1]!=GAN_WX[pivot]) or (new and g!=pivot and
                    (g==HIDE[zs[1]][0] or not base["dims"][0]["rows"][0]["points"]))
        if pattern_signal and pattern_signal[0]==-1 and "运干" in codes and stem["points"]<0:
            reason = pattern_signal[1]
            if q["ready"] and before!="破格无救" and stem["points"]<=-4.8:
                event,after = "破格","破格无救"
            else:
                event = "受损"
                if before=="成格":
                    after = "成中有败"
            if event=="破格" and "本气" in codes and branch["points"]>0:
                branch_role = shishen(dm,HIDE[z][0])
                if direct_relief(role,branch_role):
                    event,after = "破格有救","成中有败"
                    reason += "，运支本气"+branch_role+"提供部分救应"
        elif "Y8" in codes or (rescued and pattern_signal and pattern_signal[0]==1 and stem["points"]>0):
            event = "救格"
            reason = codes["Y8"]["reason"] if "Y8" in codes else g+"缓解"+rescued[0]["title"]
            if rescued and "Y8" not in codes and before=="破格无救" and not any(x["severity"]=="格局破坏" and x not in rescued for x in defects):
                after = "破格有救"
            elif "Y8" not in codes and before=="成中有败" and len(damage)==1 and rescued and stem["points"]==4.8:
                after = "败中有成"
        elif changed:
            event = "变格"
            if group and group[1]==GAN_WX[pivot]:
                group = None
            reason = (group[0]+"齐见，月令转向"+group[1] if group else
                      f"月支{zs[1]}所藏{g}在本步透出，转取{role}")+"，仅本步生效"
            after = "转入"+(group[1]+"局" if group else role+"格")
        elif "Y5" in codes:
            event,reason = "受损",codes["Y5"]["reason"]
            if before=="成格" and codes["Y5"]["points"]<=-4.8:
                after = "成中有败"
        else:
            partner = base["partner"]
            needed = GROUPS.get(partner,(partner,))
            supplies = (q["rank"]<2 and any(shishen(dm,h) in needed and row["points"]>0
                        for h,row in ((g,stem),(HIDE[z][0],branch))))
            root = "B3" in damage and "本气" in codes and branch["points"]>0 and GAN_WX[HIDE[z][0]]==GAN_WX[dm]
            if supplies or root or (new and pivot==g and stem["points"]>0) or (group and group[1]==GAN_WX[pivot] and codes["Y7"]["points"]>0):
                event = "补格"
                reason = ("补入"+partner if supplies else "新增日主根" if root else
                          group[0]+"会齐，强化原取五行" if group else f"原取{pivot}在运中透出")
                if before=="未成格" and base["dims"][0]["rows"][0]["points"] and supplies and not damage:
                    after = "成格"
    if event in ("守格","原判延续") and any(row["points"] for row in rows):
        event = "格局不变"
        reason = "本步有局部加扣，未改变取格或成败条件"
    return dict(event=event,before=before,after=after,reason=reason,
                refs=citations("z305","z546","z548","z550","z552","z554"))
