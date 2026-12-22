"""取用的核心关系和旁路分别核实，枚举相连的落点而非按出现次序选两对。"""
from paipan import HIDE, POS

# 对同一格局，确定哪条才是所选取用必须接通的一环。
CORE = {
    ("正官","印星"):("正官","印星"), ("正官","财星"):("财星","正官"),
    ("七杀","食神"):("食神","七杀"), ("七杀","印星"):("七杀","印星"),
    ("伤官","印星"):("印星","伤官"), ("伤官","财星"):("伤官","财星"),
    ("食神","财星"):("食神","财星"),
    **{(t,"食伤"):("食伤","财星") for t in ("正财","偏财")},
    **{(t,"正官"):("财星","正官") for t in ("正财","偏财")},
    **{(t,"官杀"):("官杀","印星") for t in ("正印","偏印")},
    **{(t,"食伤"):("比劫","食伤") for t in ("正印","偏印","比肩","劫财")},
    **{(t,"官杀"):("官杀","比劫") for t in ("比肩","劫财")},
}


def trace(theme,partner,blade,routes,active,matches,pivot,zs,dm):
    core = ("官杀","劫财") if blade else CORE[theme,partner]
    # 月令同一干另藏他支时，只认与明干同柱的局部接应，不把余气当透干。
    side = [(i,POS[i]+"支"+z+"藏"+pivot,pivot) for i,z in enumerate(zs)
            if pivot in HIDE[z][1:] and i!=1 and pivot in HIDE[zs[1]]]
    primary,secondary,far = [],[],[]
    for left,right,verb in routes:
        main = (left,right)==core
        relation = left+verb+right
        nodes = active + (side if main else [])
        # 印生身、身生食伤可由日干承接，印旺时也可取日干泄秀。不让日干自动充当比劫取格。
        day = (2,"日干"+dm,dm)
        if "比劫" in (left,right) and theme not in ("比肩","劫财"):
            nodes = nodes + [day]
        remote = []
        found = False
        for a in nodes:
            if not matches(a[2],left):
                continue
            for b in nodes:
                if a==b or not matches(b[2],right):
                    continue
                distance = abs(a[0]-b[0])
                minor = a in side or b in side
                if minor and (distance or not ("干" in a[1] or "干" in b[1])):
                    continue
                if distance>1:
                    remote.append((distance,a[1]+"与"+b[1]+"隔柱"))
                    continue
                found = True
                entry = dict(name=relation,ends=(a[1],b[1]),label=a[1]+" "+verb+" "+b[1],
                             distance=distance,minor=minor,day=day in (a,b))
                (primary if main else secondary).append(entry)
        if remote and not found:
            far.append(min(remote)[1])
    def extra(x,y):
        if not y:
            return 0
        if not x or not set(x["ends"]).intersection(y["ends"]):
            return 4
        return 6 if y["day"] else 8
    def priority(pair):
        x,y = pair
        return (int(bool(x and not (x["minor"] or x["day"]))),extra(x,y),
                -sum(item["distance"] for item in pair if item))
    first,second = max(((x,y) for x in primary or [None] for y in secondary or [None]),key=priority)
    chosen = [x for x in (first,second) if x]
    core_points = (8 if first["minor"] or first["day"] else 12) if first else 0
    extra_points = extra(first,second)
    label = next(a+v+b for a,b,v in routes if (a,b)==core)
    label = label.replace("伤官生财星","伤官生财")
    status = {12:"直接接通",8:"月令同干在别支同柱接应",0:"未接通"}[core_points]
    if first and first["day"]:
        status = "由日干直接疏导"
    support = {8:"共用同一落点",6:"经日干承接",4:"仅为独立旁路",0:"未见辅助路径"}[extra_points]
    return dict(core=label,core_points=core_points,extra_points=extra_points,
                points=core_points+extra_points,connected=bool(first),status=status,
                calculation=f"主路{label}{status} +{core_points}，{support} +{extra_points}",
                links=[x["label"] for x in chosen],relations=[x["name"] for x in chosen],far=far)
