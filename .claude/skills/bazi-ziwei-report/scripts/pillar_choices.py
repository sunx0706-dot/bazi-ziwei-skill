"""四柱选择器与手动四柱校验共用的五虎遁、五鼠遁规则。"""
from datetime import datetime, timedelta
from functools import lru_cache

from birth_time import lunar_at
from paipan import GAN, ZHI

CYCLE = tuple(GAN[i % 10] + ZHI[i % 12] for i in range(60))
JIE = "立春 惊蛰 清明 立夏 芒种 小暑 立秋 白露 寒露 立冬 大雪 XIAO_HAN LI_CHUN".split()


@lru_cache(maxsize=10)
def month_pillars(year_stem):
    start = 2 * GAN.index(year_stem) + 2
    return tuple(GAN[(start+i) % 10] + ZHI[(i+2) % 12] for i in range(12))


@lru_cache(maxsize=10)
def hour_pillars(day_stem):
    """前十二项从早子到亥，末项为保留当日日柱、按次日取时干的晚子。"""
    start = 2 * GAN.index(day_stem)
    return tuple(GAN[(start+i) % 10] + ZHI[i % 12] for i in range(13))


def picker_data():
    return dict(cycle=CYCLE, months={g:month_pillars(g) for g in GAN},
                hours={g:hour_pillars(g) for g in GAN},
                years={p:[y for y in range(1901,2100) if CYCLE[(y-4)%60] == p] for p in CYCLE})


@lru_cache(maxsize=199)
def jie_times(year):
    table = lunar_at(datetime(year,6,15)).getJieQiTable()
    return tuple(datetime.fromisoformat(table[name].toYmdHms()) for name in JIE)


@lru_cache(maxsize=128)
def calendar_choices(year, year_pillar, month_pillar):
    """按 UTC+8 标准时切分节月。每个日柱下保留与本月有交集的时段。"""
    if not 1901 <= year <= 2099 or CYCLE[(year-4)%60] != year_pillar:
        raise ValueError("请核对年柱和立春年份。")
    months = month_pillars(year_pillar[0])
    if month_pillar not in months:
        raise ValueError("所选月柱与年干不符。")
    i = months.index(month_pillar)
    start, end = jie_times(year)[i:i+2]
    midnight = start.replace(hour=0,minute=0,second=0)
    index = CYCLE.index(lunar_at(midnight).getEightChar().getDay())
    days = {}
    while midnight < end:
        day = CYCLE[index]
        allowed = []
        for k, pillar in enumerate(hour_pillars(day[0])):
            # 23:00–24:00 可以按当日晚子或次日子初两种口径选。
            left = midnight + timedelta(hours=max(0,2*k-1))
            right = midnight + timedelta(hours=min(24,2*k+1))
            if left < end and right > start:
                allowed.append(pillar)
        days[day] = dict(date=midnight.date().isoformat(), hours=allowed)
        midnight += timedelta(days=1)
        index = (index+1)%60
    # 晚子时采用 23 点换日时，日柱归次日，时柱与次日早子一致。
    for day, entry in list(days.items()):
        late = hour_pillars(day[0])[-1]
        if late not in entry["hours"]:
            continue
        following = CYCLE[(CYCLE.index(day)+1)%60]
        if following not in days:
            days[following] = dict(date=entry["date"]+" 晚子换日", hours=[late])
    return days
