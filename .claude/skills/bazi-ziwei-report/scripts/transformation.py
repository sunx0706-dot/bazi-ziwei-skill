"""化气复核。只列证据，不以条件条数代替真化判断。"""
from evidence import citations
from paipan import GAN_HE, GAN_WX, HIDE, POS, SANHE, SANHUI, ZHI_WX, shishen

# 五行、月支、对应辰时、两段原文。异文见 references/review.md。
# 底本「丙午戌」中的丙不是地支，不能径改寅。戌另有《化象》例。
TABLE = {
    "土": ("甲己", "辰戌丑未午", "戊辰", "s2041", "s2065"),
    "金": ("乙庚", "巳酉丑申", "庚辰", "s2046", "s2069"),
    "水": ("丙辛", "申子辰亥", "壬辰", "s2051", "s2072"),
    "木": ("丁壬", "亥卯未寅", "甲辰", "s2056", "s2075"),
    "火": ("戊癸", "午戌巳", "丙辰", "s2060", "s2078"),
}


def review_transform(pillars, defects):
    stems, zs = map(list, zip(*pillars))
    dm, month = stems[2], zs[1]
    positions = [i for i in (1, 3) if frozenset((dm, stems[i])) in GAN_HE]
    if not positions:
        return None
    element = GAN_HE[frozenset((dm, stems[positions[0]]))]
    pair, months, hour, month_ref, hour_ref = TABLE[element]
    groups = [t for t,e in {**SANHE, **SANHUI}.items() if e == element and set(t) <= set(zs)]
    seats = [POS[i]+"支"+z for i,z in enumerate(zs) if ZHI_WX[z] == element]
    # 非典型月份，也保留完整方局或两处本气且透干的强线索。
    two_seats = len(seats) >= 2 and any(i != 2 and GAN_WX[g] == element for i,g in enumerate(stems))
    if month not in months and not groups and not two_seats:
        return None
    rows = []

    def add(label, text, *keys):
        rows.append(dict(label=label, text=text, refs=citations(*keys)))

    matches = "、".join(POS[i]+"干"+stems[i] for i in positions)
    repeated = [POS[i]+"干"+g for i,g in enumerate(stems) if i != 2 and g in pair]
    note = "日干"+dm+"与"+matches+"相邻相合"
    if len(repeated)>1:
        note += "。合中两干另有重复，本表按相邻关系处理，不以个数认定争合"
    if dm=="乙" and element=="金":
        note += "。按普通格，乙合自己的庚官，不能直接当作官星被合去"
    add("合的位置",note,"z245","z251","z253")
    condition = f"{month}月在本表所列月份内" if month in months else f"{month}月在常用范围外"
    if month in months and ZHI_WX[month] != element:
        condition += f"，但月支本气属{ZHI_WX[month]}，不能直接说{element}当令"
    if month not in months and two_seats:
        condition += f"。两支以上本气属{element}且日干之外透{element}，列作表外线索"
    if seats:
        condition += "。"+"、".join(seats)+f"本气属{element}"
    if groups:
        condition += "。"+"、".join(groups)+"齐见，未直接认定成化"
    if pillars[3] == hour:
        condition += f"。时柱正是{hour}，单凭辰时不能定真化"
    else:
        condition += f"。时柱为{pillars[3]}，未见所列{hour}时，本项缺少辰时支持"
    add("月令与时柱",condition,"s2036",month_ref,hour_ref,"d3265",
        *(["d3271"] if month not in months and two_seats else []),
        *(["d3295"] if element=="火" and month=="戌" else []))
    roots = [POS[i]+"支"+z+"藏"+g+("（本气）" if k==0 else "（中余气）")
             for i,z in enumerate(zs) for k,g in enumerate(HIDE[z]) if GAN_WX[g]==GAN_WX[dm]]
    helpers = [POS[i]+"干"+g+"为"+shishen(dm,g) for i,g in enumerate(stems)
               if i != 2 and shishen(dm,g) in ("正印","偏印","比肩","劫财")]
    support = ("、".join(roots) or "四支未见日主同类根")+"。"+("、".join(helpers) or "日主以外未见印比透干")
    if any(d["code"]=="P05" and d["points"]<0 for d in defects):
        support += "。普通格已记财制印，印虽透出，生扶受限"
    support += "。根与印比只作证据，本表不据此认定化神成立"
    add("根气与生扶",support,"z255","d3347","d3351")
    exact = dm=="乙" and month=="申" and pillars[3]=="庚辰"
    if exact:
        wu = "、".join(POS[i]+"干戊" for i,g in enumerate(stems) if g=="戊")
        add("本月特例", "《穷通宝鉴》先论七月乙木常法，再另列辰时从化，化金取戊。"
            + ("本局见"+wu if wu else "本局未见戊透干")+"。本表采用普通格，化金取戊不重复计分",
            "q253","q255","q257","s2069")
        add("丙丁取法有分歧","《穷通宝鉴》在此特例忌丙丁破化。《三命通会》另列化金取火为官、喜丙丁的说法。"
            "前者限定日、月、时，后者泛论化金。本盘未取化金，运中见火不另加扣",
            "q257","s2048","d3265")
    title = pair+"化"+element
    return dict(title=title, element=element, pair=pair, exact=exact, rows=rows,
                summary=title+"未作为计分依据。"+("原局仍见日主同类根或印比透干" if roots or helpers else "未见日主同类根和透干印比，但仅凭无根无法判定真化")
                +"，只列普通格试算。")


def period_reading(review, gz):
    """把运干和支本气分别放在化神有余、不足两种前提下看。"""
    element = review["element"]
    cycle = "木火土金水"
    notes, refs = [], ["d3261","d3265","d3351"]
    for label, g in (("运干",gz[0]), ("运支"+gz[1]+"本气",HIDE[gz[1]][0])):
        rel = (cycle.index(GAN_WX[g])-cycle.index(element))%5
        effect = (f"与{element}同气，若化神不足可助，已有余则加重偏旺",
                  f"泄{element}气，若化神有余可疏泄，偏弱时加重耗损",
                  f"受{element}所克，有耗力作用",
                  f"克{element}，有克制作用",
                  f"生{element}，若化神不足可补，已有余则加重偏旺")[rel]
        notes.append(label+g+effect)
    if gz[0] in review["pair"]:
        notes.append("运干再见合中之字，若已真化，不径断争合")
    if review["exact"] and gz[1] == "戌":
        notes.append("戌冲时支辰，辰中有乙根，又是此节所举的辰时。不能凭一次冲就断去根成化或直接破化")
        refs.extend(["q257","z539","d450"])
    if review["exact"] and gz[0] in "丙丁":
        notes.append(f"本步{gz[0]}透干，《穷通宝鉴》此例忌火，《三命通会》另说喜火为官。两说分列，不据此另扣破格分")
        refs.extend(["q257","s2048"])
    if review["exact"] and gz[0]=="戊":
        notes.append("此节取戊为用，本表不另计戊土生金分")
        refs.extend(["q257","s2069"])
    return dict(title="化"+element+"候选", evidence="本步沿用普通格，以下只列"+review["title"]+"假设下的作用",
                note="。".join(notes), refs=citations(*refs))
