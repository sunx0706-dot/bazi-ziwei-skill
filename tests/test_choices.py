"""点选四柱的可选范围必须和排盘、校验规则一致。"""
import sys
import unittest
from datetime import timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / ".claude/skills/bazi-ziwei-report"
sys.path.insert(0, str(BASE / "scripts"))
from birth_time import birth_chart, lunar_at
from pillar_choices import CYCLE, calendar_choices, hour_pillars, jie_times, month_pillars, picker_data
from score import validate


class LinkedPillars(unittest.TestCase):
    def test_months_and_hours(self):
        data = picker_data()
        self.assertEqual(len(set(data["cycle"])),60)
        for gz in CYCLE:
            months = month_pillars(gz[0])
            hours = hour_pillars(gz[0])
            self.assertEqual("".join(p[1] for p in months),"寅卯辰巳午未申酉戌亥子丑")
            self.assertEqual("".join(p[1] for p in hours),"子丑寅卯辰巳午未申酉戌亥子")
            for m in months:
                for h in hours:
                    validate([gz,m,gz,h])
        self.assertEqual(month_pillars("甲")[0],"丙寅")
        self.assertEqual(month_pillars("乙")[0],"戊寅")
        self.assertEqual(hour_pillars("庚")[0],"丙子")
        self.assertEqual(hour_pillars("庚")[-1],"戊子")

    def test_all_years_and_jie(self):
        for gz, years in picker_data()["years"].items():
            for year in years:
                # 逐一对照历库的实际交节时刻，含跨到下一公历年的小寒。
                for at,month in zip(jie_times(year),month_pillars(gz[0])):
                    ec = lunar_at(at).getEightChar()
                    self.assertEqual((ec.getYear(),ec.getMonth()), (gz,month),at)

    def test_day_and_hour_boundaries(self):
        choices = calendar_choices(1995,"乙亥","壬午")
        self.assertEqual(len(choices),32)
        self.assertEqual(choices["庚辰"]["date"],"1995-06-18")
        self.assertEqual(choices["戊辰"]["hours"][0],"戊午")
        self.assertEqual(choices["己亥"]["hours"][-1],"乙亥")
        self.assertNotIn("庚子",choices)
        for invalid in [(1996,"乙亥","壬午"),(1995,"乙亥","庚午"),(0,"乙亥","壬午")]:
            with self.assertRaises(ValueError):
                calendar_choices(*invalid)

    def test_zi_day_rollover(self):
        # 某节月在 23 点后结束，包含按次日换日的晚子。
        for year in range(1990,2000):
            times = jie_times(year)
            for i,at in enumerate(times[1:]):
                if at.hour != 23 or at.minute == 0:
                    continue
                t = at-timedelta(minutes=1)
                examples = list(birth_chart(t,t))
                self.assertEqual(len(examples),2)
                for (y,m,d,h),_ in examples:
                    options = calendar_choices(year,y,m)
                    self.assertIn(h,options[d]["hours"])
                self.assertEqual(options[d]["hours"],[h])
                return
        self.fail("没有找到晚子时交节样例")
