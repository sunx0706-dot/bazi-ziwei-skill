"""独立核对十二节交接。可选测试依赖 astronomy-engine==2.1.19。"""
import sys
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median
import astronomy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bazi-ziwei-report/scripts"))
from paipan import Solar


def compare():
    for year in range(1901, 2100):
        table = Solar.fromYmd(year, 6, 15).getLunar().getJieQiTable()
        for month, name in enumerate("小寒 立春 惊蛰 清明 立夏 芒种 小暑 立秋 白露 寒露 立冬 大雪".split(),1):
            longitude = (285 + 30*(month-1)) % 360
            t = astronomy.SearchSunLongitude(longitude, astronomy.Time.Make(year, month, 1, 0, 0, 0), 12)
            expected = t.Utc() + timedelta(hours=8)
            actual = datetime.fromisoformat(table[name].toYmdHms())
            yield abs((actual-expected).total_seconds()), name, actual, expected


if __name__=="__main__":
    all_rows = sorted(compare())
    print("节令数", len(all_rows), "绝对时间差秒数（中位、95% 位、最大）",
          median(x[0] for x in all_rows), all_rows[int(len(all_rows)*.95)][0], all_rows[-1][0])
    print("最大差异", all_rows[-1])
