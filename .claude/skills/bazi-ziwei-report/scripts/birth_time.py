"""中国大陆出生时刻处理。交节用北京时间标准时，日时柱可选真太阳时。"""
from datetime import datetime, timedelta
from math import cos, pi, sin
from lunar_python import Solar

HOUR = timedelta(hours=1)
SECOND = timedelta(seconds=1)


def standard_times(clock):
    """IANA tzdb asia 的 PRC 规则，仅处理 1986–1991 统一夏令时。"""
    year = clock.year
    if not 1986 <= year <= 1991:
        return [clock]

    def sunday(month):
        d = datetime(year, month, 11, 2)
        return d + timedelta(days=(6-d.weekday()) % 7)

    start = datetime(1986, 5, 4, 2) if year == 1986 else sunday(4)
    end = sunday(9)
    if start <= clock < start+HOUR:
        raise ValueError("中国大陆夏令时开始日从 02:00 跳到 03:00。该钟表时刻不存在，请核对原始记录或输入已确认的四柱。")
    if end-HOUR <= clock < end:
        return [clock-HOUR, clock]  # 回拨前、回拨后各一次
    return [clock-HOUR if start+HOUR <= clock < end else clock]


def equation_of_time(day):
    """NOAA 近似均时差，单位为分钟。"""
    g = 2*pi/365*(day.timetuple().tm_yday-1)
    return 229.18*(0.000075 + 0.001868*cos(g) - 0.032077*sin(g)
                   - 0.014615*cos(2*g) - 0.040849*sin(2*g))


def corrected_time(standard, lon):
    if lon is None:
        return standard
    if not 73 <= lon <= 136:
        raise ValueError("经度请填 73 至 136 之间的东经度数，海外出生请用已核对的四柱。")
    return standard + timedelta(minutes=(lon-120)*4 + equation_of_time(standard.date()))


def lunar_at(dt):
    return Solar.fromYmdHms(dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second).getLunar()


def birth_chart(standard, solar):
    ym = lunar_at(standard).getEightChar()
    dh = lunar_at(solar).getEightChar()
    for sect in ([2, 1] if solar.hour == 23 else [2]):
        dh.setSect(sect)
        yield [ym.getYear(), ym.getMonth(), dh.getDay(), dh.getTime()], sect


def nearby_jie(standard):
    lunar = lunar_at(standard)
    for jie in (lunar.getPrevJie(), lunar.getNextJie()):
        at = datetime.fromisoformat(jie.getSolar().toYmdHms())
        if abs(at-standard) <= timedelta(minutes=15):
            yield jie.getName(), at


def probes(standard, lon, confirmed):
    """逐一覆盖 15 分钟内各交节、换日和换时辰的两侧，包括紧邻的双边界。"""
    yield standard
    if confirmed:
        return
    lo, hi = standard-timedelta(minutes=15), standard+timedelta(minutes=15)
    edges = {t for _, t in nearby_jie(standard)}
    # 均时差按标准日计算，标准时跨午夜时两天的位移分别计算。
    for d in {lo.date(), hi.date()}:
        midnight = datetime(d.year, d.month, d.day)
        shift = corrected_time(midnight, lon) - midnight
        edges.add(midnight)
        for day_delta in (-1, 0, 1):
            for hour in (0, *range(1,24,2)):
                edge = midnight + timedelta(days=day_delta, hours=hour) - shift
                if edge.date() == d:
                    edges.add(edge)
    # 历库精度到秒。取交界后第一个整秒及前一秒，并从靠近输入时刻的一侧开始。
    times = set()
    for t in edges:
        if lo <= t <= hi:
            after = t.replace(microsecond=0) + (SECOND if t.microsecond else timedelta())
            times.update((after-SECOND, after))
    yield from sorted(times-{standard}, key=lambda t:(abs(t-standard), t))


def periods(yun):
    """按交运日期的周年划分连续八步，结束日也算在本步内。"""
    first = yun.getStartSolar()
    for i,dy in enumerate(yun.getDaYun(9)[1:]):
        yield dy, first.nextYear(i*10).toYmd(), first.nextYear((i+1)*10).next(-1).toYmd()
