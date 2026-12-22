"""对时、版本一致性、来源筛选及原局不可变性回归。"""
import importlib.util
import json
import subprocess
import sys
import unittest
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = Path(__file__).resolve().parents[1] / ".claude/skills/bazi-ziwei-report"
sys.path.insert(0, str(BASE / "scripts"))
from birth_time import birth_chart, corrected_time, periods, probes, standard_times
from find_cases import group_cases
from luck import luck_score
from paipan import GAN, ZHI, Solar
from score import analyse, evaluate, markdown


class Calendar(unittest.TestCase):
    def test_mainland_dst_vs_system_tzdb(self):
        zone = ZoneInfo("Asia/Shanghai")
        utc8 = timezone(timedelta(hours=8))
        t = datetime(1986, 1, 1, 12)
        while t.year <= 1991:
            expected = t.replace(tzinfo=zone).astimezone(utc8).replace(tzinfo=None)
            self.assertEqual(standard_times(t), [expected], t)
            t += timedelta(days=1)

    def test_gap_and_fold(self):
        for year, spring, fall in [(1986,"05-04","09-14"),(1987,"04-12","09-13"),
                                  (1988,"04-17","09-11"),(1989,"04-16","09-17"),
                                  (1990,"04-15","09-16"),(1991,"04-14","09-15")]:
            start = datetime.fromisoformat(f"{year}-{spring}T02:00")
            end = datetime.fromisoformat(f"{year}-{fall}T02:00")
            for minute in (0, 30, 59):
                with self.assertRaisesRegex(ValueError,"不存在"):
                    standard_times(start+timedelta(minutes=minute))
                t = end-timedelta(hours=1)+timedelta(minutes=minute)
                self.assertEqual(standard_times(t), [t-timedelta(hours=1), t])
            self.assertEqual(standard_times(start+timedelta(hours=1)), [start])
            self.assertEqual(standard_times(end), [end])
        with self.assertRaisesRegex(ValueError,"不存在"):
            analyse(date_str="1988-04-17",time_str="02:20")
        rows = analyse(date_str="1991-09-15",time_str="01:30",confirmed=True)["reports"]
        self.assertEqual([r["pillars"][-1] for r in rows],["壬子","癸丑"])

    def test_close_boundaries(self):
        args = dict(date_str="2020-02-04", time_str="16:55")
        data = analyse(**args)
        self.assertEqual(["".join(r["pillars"]) for r in data["reports"]],
                         ["己亥丁丑丁丑戊申","己亥丁丑丁丑己酉","庚子戊寅丁丑己酉"])
        self.assertEqual([r["reference"] for r in data["reports"]],[False,True,True])
        confirmed = analyse(**args, confirmed=True)
        self.assertEqual(len(confirmed["reports"]),1)
        self.assertIn("立春交节",markdown(confirmed))

    def test_probes_against_minute_scan(self):
        def charts(times, lon):
            return {tuple(p) for t in times for p,_ in birth_chart(t,corrected_time(t,lon))}
        for iso, lon in [("2020-02-04T16:55",None), ("2020-02-04T17:05",90),
                         ("2000-01-01T23:00",None), ("2000-01-01T00:05",121.47),
                         ("2000-01-01T01:05",90), ("2024-02-29T22:10",136)]:
            t = datetime.fromisoformat(iso)
            expected = charts((t+timedelta(minutes=m) for m in range(-15,16)), lon)
            self.assertEqual(charts(probes(t,lon,False), lon),expected,iso)
        self.assertEqual(corrected_time(datetime(2000,1,1,1,5),90).day,31)

    def test_paipan_and_score_agree(self):
        for day, tm, lon, sex in [("2020-02-04","17:05",90,"女"), ("1995-06-18","12:30",121.47,"女"),
                                 ("1991-09-15","01:30",None,"男"), ("2000-01-01","23:00",None,"男")]:
            cmd = [sys.executable, str(BASE/"scripts/paipan.py"), "--date", day, "--time", tm,
                   "--gender",sex,"--future","0","--candidates"]
            if lon is not None:
                cmd += ["--lon",str(lon)]
            text = subprocess.check_output(cmd,text=True)
            blocks = text.split("# 排盘数据")[1:]
            reports = analyse(date_str=day,time_str=tm,lon=lon,gender=sex)["reports"]
            self.assertEqual(len(blocks),len(reports))
            for r, block in zip(reports,blocks):
                stems, branches = [[v.strip()[0] for v in line.split("|")[2:6]]
                                   for line in block.splitlines() if line.startswith(("| 干 |","| 支 |"))]
                self.assertEqual([a+b for a,b in zip(stems,branches)],r["pillars"])
                for p in r["luck"][0]["periods"]:
                    self.assertIn(f"| {p['gz']} | {p['start']} 至 {p['end']} |",block)

    @unittest.skipUnless(importlib.util.find_spec("iztro_py"), "完整流月需安装 iztro-py")
    def test_period_transition_inside_year(self):
        cmd = [sys.executable, str(BASE/"scripts/paipan.py"), "--date","1995-06-18","--time","12:30",
               "--lon","121.47","--gender","女","--now","2031","--future","0","--months","2031"]
        text = subprocess.check_output(cmd,text=True)
        self.assertIn("| 2031 | 辛亥 | 乙酉 |",text)
        self.assertIn("| 2031-11-29 | 乙酉 |",text)
        self.assertIn("| 2031-12-28 | 丙戌 |",text)

    def test_leap_day_periods(self):
        class LeapStart:
            def getStartSolar(self):
                return Solar.fromYmd(2000,2,29)
            def getDaYun(self,n):
                return list(range(n))
        rows = list(periods(LeapStart()))
        self.assertEqual(rows[0][1],"2000-02-29")
        self.assertEqual(rows[2][1],"2020-02-29")
        for (_,_,end),(_,start,_) in zip(rows,rows[1:]):
            self.assertEqual(datetime.fromisoformat(start)-datetime.fromisoformat(end),timedelta(days=1))


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        records = json.loads((BASE/"references/cases.json").read_text(encoding="utf8"))
        cls.groups, cls.rejected = group_cases(records)

    def test_sources(self):
        self.assertEqual(len(self.groups),751)
        self.assertEqual(len(self.rejected),127)
        self.assertEqual(len({tuple(c["pillars"]) for c,_ in self.rejected}),119)
        self.assertEqual(sum(map(len,self.groups.values()))+len(self.rejected),908)
        self.assertEqual(len(self.groups[("壬申","壬子","戊午","乙卯")]),4)
        self.assertNotIn(("壬申","癸酉","庚戌","辛亥"),self.groups)

    def test_month_exceptions(self):
        for text in ("癸未己未庚子丁亥","丙辰乙未庚戌丁丑","甲子庚午甲子庚午","丁巳丙午庚午癸未"):
            d = analyse(pillars=text)["reports"][0]["season"]
            self.assertTrue(d["hold"])
            self.assertEqual(d["points"],0)

    def test_review_flags(self):
        r = analyse(pillars="乙亥壬午庚辰壬午")["reports"][0]
        self.assertTrue(luck_score(r,"乙酉")["provisional"])
        self.assertTrue(luck_score(r,"丙戌")["provisional"])
        self.assertFalse(luck_score(r,"癸未")["provisional"])
        self.assertEqual(luck_score(r,"丁亥")["delta"],0)
        for p in self.groups:
            r = evaluate(p)
            if r["warnings"]:
                self.assertTrue(all(r[k] is None for k in ("gain","gap","question")))
                self.assertNotIn("观察是否有效",r["dims"][2]["rows"][0]["meaning"])

    def test_all_periods(self):
        n = pending = 0
        refs=set()
        for p in self.groups:
            r = evaluate(p)
            old = deepcopy(r)
            self.assertTrue(r["conclusion"])
            self.assertNotRegex(str(r), "待复核|待核|另查|另核|需看|还要看|需核|须查")
            if r["transform"]:
                self.assertTrue(r["warnings"])
                for item in r["transform"]["rows"]:
                    self.assertTrue(item["text"] and item["refs"])
                    refs.update((ref["book"],ref["line"]) for ref in item["refs"])
            for row in r["defects"]+[x for d in r["dims"] for x in d["rows"]]:
                self.assertTrue(row["calculation"])
                refs.update((ref["book"],ref["line"]) for ref in row["refs"])
            for i in range(60):
                l = luck_score(r,GAN[i%10]+ZHI[i%12])
                n += 1
                pending += l["provisional"]
                self.assertIn(l["gz"],l["conclusion"])
                for row in l["rows"]:
                    self.assertNotRegex(row["reason"],"待复核|待核|另查|另核|需看|还要看|需核|须查")
                    if "结构作用方向相反" in row["reason"]:
                        self.assertTrue(l["provisional"] and (row["pending"] or row["partial"]))
                if l["structure"]["event"]=="破格":
                    self.assertLess(l["change"],0)
                self.assertEqual(l["base"],old["score"])
                self.assertAlmostEqual(l["change"],sum(row["points"] for row in l["rows"]))
                self.assertTrue(-12<=l["change"]<=12)
                self.assertAlmostEqual(l["raw_total"],old["score"]+l["change"])
                self.assertEqual(l["total"],min(100,max(0,l["raw_total"])))
                if not l["change"]:
                    self.assertEqual(l["total"],old["score"])
                for row,limit in zip(l["rows"],(4.8,7.2)):
                    self.assertLessEqual(abs(row["points"]),limit)
                    self.assertAlmostEqual(row["points"],sum(item["points"] for item in row["ledger"]))
                    self.assertLessEqual(len(row["ledger"]),2)
                    if len(row["ledger"]) == 2:
                        self.assertLess(row["ledger"][0]["points"]*row["ledger"][1]["points"],0)
                    if row["partial"]:
                        self.assertTrue(row["ledger"] and l["provisional"])
                        self.assertFalse(row["pending"])
                    if row["pending"]:
                        self.assertEqual(row["points"],0)
                    self.assertTrue(row["refs"] and row["evidence"] and row["reason"] and row["calculation"])
                    refs.update((ref["book"],ref["line"]) for ref in row["refs"])
                self.assertAlmostEqual(l["total"]-l["base"],l["delta"])
                self.assertAlmostEqual(l["change"],l["added"]-l["deducted"])
                for k, factor in (("added",1),("deducted",-1)):
                    self.assertAlmostEqual(l[k],sum(max(0,factor*a["points"]) for row in l["rows"] for a in row["ledger"]))
                for view in l["alternate"]:
                    self.assertTrue(l["provisional"])
                    refs.update((ref["book"],ref["line"]) for ref in view["refs"])
            self.assertEqual(r,old)
        self.assertEqual(n,45060)
        for key,file in dict(z="ziping_zhenquan",s="sanming_tonghui",q="qiongtong_baojian",d="ditiansui_chanwei").items():
            lines=(BASE/"references"/(file+".md")).read_text(encoding="utf8").splitlines()
            for book,line in refs:
                if book==key:
                    self.assertTrue(lines[line-1].strip(),(book,line))
        print(f"原局与运柱组合 {n}，标记试算 {pending}")
