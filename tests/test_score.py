import json
import sys
import unittest
from collections import Counter
from pathlib import Path
from statistics import median

BASE = Path(__file__).resolve().parents[1] / ".claude/skills/bazi-ziwei-report"
sys.path.insert(0, str(BASE / "scripts"))
from score import analyse, band, evaluate, markdown
from luck import combined, luck_score
from month_rules import INDEX, MONTHS, lookup
from paipan import GAN, ZHI
from copy import deepcopy
from datetime import date, timedelta


def one(pillars):
    return analyse(pillars=pillars)["reports"][0]


class Scores(unittest.TestCase):
    def test_example(self):
        a = analyse(date_str="1995-06-18", time_str="12:30", lon=121.47)
        r, = a["reports"]
        self.assertEqual(r["pillars"], ["乙亥", "壬午", "庚辰", "壬午"])
        self.assertEqual((r["score"], r["bonus"], r["penalty"]), (71, 75, -4))
        self.assertEqual([d["score"] for d in r["dims"]], [29, 7, 20, 10, 9])
        self.assertEqual(r.pop("label"), "按输入时间")
        self.assertEqual(r.pop("standard_time"), "1995-06-18T12:30:00")
        self.assertTrue(r.pop("chart_time").startswith("1995-06-18T12:35:12"))
        self.assertFalse(r.pop("reference"))
        self.assertEqual(r, evaluate(r["pillars"]))

    def test_not_adding_multiple_clashes(self):
        r = one("己卯 丙子 戊午 戊午")
        e, = [x for x in r["defects"] if x["code"]=="E2"]
        self.assertIn("月子与日午",e["evidence"])
        self.assertIn("月子与时午",e["evidence"])
        self.assertEqual(e["points"],-6)
        self.assertEqual(len(r["defects"]),5)
        self.assertEqual(r["penalty"],-18)

    def test_no_double_bonus(self):
        r=one("丁丑壬寅己巳丙寅")
        row,=[x for x in r["defects"] if x["code"]=="P05"]
        self.assertEqual((row["gross"],row["relief"],row["points"]),(8,8,0))
        self.assertFalse(any(x["code"]=="G2" for x in r["defects"]))
        self.assertLessEqual(r["bonus"],100)
        self.assertEqual(r["dims"][2]["score"],20)

    def test_extreme_and_transformation(self):
        r = one("辛卯辛卯辛卯辛卯")
        self.assertEqual(r["dims"][3]["score"], 0)
        special = analyse(pillars="辛丑癸巳戊申丙辰")
        self.assertIn("化神", markdown(special))
        self.assertNotIn("与当事人核对的假设", markdown(special))
        self.assertTrue(one("丙戌戊戌辛丑戊戌")["warnings"])

    def test_input(self):
        for x in ["己卯", "乙亥 壬午 庚辰 乙卯", "甲子壬午庚辰壬午", "甲丑戊寅甲子甲子"]:
            with self.subTest(x=x), self.assertRaises(ValueError):
                one(x)
        for args in [dict(date_str="2000-02-30"), dict(date_str="2000-01-01", lon=float("nan")),
                     dict(date_str="2000-01-01", time_str="24:00")]:
            with self.assertRaises(ValueError):
                analyse(**args)

    def test_unknown_time(self):
        result = analyse(date_str="2000-01-01")
        self.assertEqual(result["reports"], [])
        self.assertIn("己卯 丙子 戊午", markdown(result))

    def test_boundaries(self):
        for t, count in [("10:44", 1), ("10:45", 2), ("11:15", 2),
                         ("11:16", 1), ("23:00", 3), ("23:30", 2), ("00:30", 1)]:
            with self.subTest(t=t):
                data = analyse(date_str="2000-01-01", time_str=t)
                self.assertEqual(len(data["reports"]), count)
        a = analyse(date_str="2000-01-01", time_str="11:00", confirmed=True)
        self.assertEqual(len(a["reports"]), 1)

    def test_jie_uses_standard_time(self):
        a = analyse(date_str="2020-02-04", time_str="17:05", lon=90.0)
        self.assertEqual(a["reports"][0]["pillars"][:2], ["庚子", "戊寅"])
        self.assertIn(["己亥", "丁丑"], [r["pillars"][:2] for r in a["reports"]])

    def test_bands(self):
        self.assertEqual([band(x) for x in (39,40,55,70,85,100)],
                         ["证据有限", "局部受限", "有支撑也有牵制", "主线清楚", "多项配合", "多项配合"])

    def test_calendar_matrix(self):
        self.assertEqual(set(INDEX), set(GAN))
        self.assertEqual(set(MONTHS),set(ZHI))
        deferred = 0
        for dm in GAN:
            for m in MONTHS:
                n,targets,hold,source = lookup(dm,m)
                self.assertTrue(targets and set(targets)<=set(source), (dm,m,n))
                deferred += hold
        self.assertEqual(deferred,27)
        self.assertEqual(lookup("庚","午")[1][0],"壬")
        self.assertEqual(lookup("庚","未")[1][0],"丁")
        self.assertTrue(lookup("乙","酉")[2])
        self.assertEqual(one("癸未己未庚子甲申")["season"]["points"],4)

    def test_theme_and_clash(self):
        r=one("辛酉辛丑己酉丙寅")
        self.assertEqual((r["main_theme"],r["theme"]),("比肩","食神"))
        from score import _ordinary
        r=_ordinary(["甲申","壬申","乙巳","戊寅"],"壬","中余气透干")
        row,=[x for x in r["defects"] if x["code"]=="P05"]
        self.assertIn("隔柱",row["evidence"])
        self.assertEqual(row["points"],0)
        self.assertEqual(r["pattern"],"正印取官杀")
        row,=[x for x in one("辛未辛卯壬辰己酉")["defects"] if x["code"]=="E2"]
        self.assertEqual((row["gross"],row["relief"],row["points"]),(3,1,-2))

    def test_period_isolation(self):
        r=one("乙亥壬午庚辰壬午")
        original=deepcopy(r)
        for i in range(60):
            gz=GAN[i%10]+ZHI[i%12]
            l=luck_score(r,gz)
            self.assertEqual(r,original)
            self.assertEqual(l["base"],71)
            self.assertAlmostEqual(l["change"],sum(x["points"] for x in l["rows"]))
            self.assertAlmostEqual(l["total"],71+l["change"])
            self.assertTrue(-12<=l["change"]<=12)
        self.assertEqual(combined(70,7.2),77.2)
        self.assertEqual(combined(70,-4.8),65.2)
        self.assertEqual(luck_score(r,"乙酉")["change"],7.2)
        self.assertEqual(luck_score(r,"丙戌")["change"],-4.8)
        self.assertTrue(luck_score(one("辛丑癸巳戊申丙辰"),"乙酉")["provisional"])

    def test_luck_floor_cap_and_neutral(self):
        r = one("乙亥壬午庚辰壬午")
        for score in (0, 20, 60, 70, 100):
            base = dict(r, score=score)
            self.assertEqual(luck_score(base, "丁亥")["total"], score)
        for score,gz,raw,end in [(98,"乙酉",105.2,100),(1,"丙戌",-3.8,0)]:
            step = luck_score(dict(r, score=score), gz)
            self.assertEqual((step["raw_total"],step["total"],step["delta"]), (raw,end,end-score))
            self.assertIn("按百分制", step["formula"])

    def test_luck_trace_and_exceptions(self):
        r = one("乙亥壬午庚辰壬午")
        p = luck_score(r, "癸未")
        self.assertEqual([x["points"] for x in p["rows"]], [-4.8,7.2])
        self.assertEqual(p["formula"], "71 − 4.8 + 7.2 = 73.4")
        self.assertIn("月支午见六合",p["notes"][0])
        self.assertIn("时支午见六合",p["notes"][0])
        self.assertIn("日干庚", luck_score(r, "乙酉")["rows"][0]["reason"])
        self.assertIn("日支辰见六冲",luck_score(r,"丙戌")["notes"][0])
        self.assertIn("制水",luck_score(r,"戊子")["rows"][0]["reason"])
        self.assertEqual(luck_score(r,"戊子")["rows"][0]["points"],0)
        self.assertEqual(luck_score(r,"戊子")["change"],-4.8)
        self.assertIn("本局取 7",r["dims"][1]["rows"][1]["calculation"])
        self.assertIn("隔柱，减半",r["defects"][-1]["evidence"])

    def test_branch_does_not_count_as_exposed_stem(self):
        r = one("乙亥壬午庚辰壬午")
        p = luck_score(r,"甲子")
        self.assertIn("癸伤官",p["rows"][1]["evidence"])
        self.assertNotIn("伤官克正官",p["rows"][1]["reason"])
        self.assertTrue(p["rows"][1]["partial"])
        self.assertEqual([x["code"] for x in p["rows"][1]["ledger"]],["Y5"])
        self.assertEqual(p["rows"][1]["points"],-4.8)

    def test_luck_pattern_guards_and_recovery(self):
        cases = [
            ("丁丑乙巳癸酉壬子","己巳",0,"有食制与转生两种作用"),
            ("乙酉戊寅壬午庚戌","丙寅",-4.8,"七杀取明印"),
            ("丁丑壬寅丙申壬辰","庚午",-4.8,"印取明杀"),
            ("丁丑癸卯丙戌辛卯","丁卯",4.8,"可缓解原局 P05"),
            ("丁丑癸卯乙卯己卯","丙寅",4.8,"多项同向，只记一次"),
            ("丁亥庚戌甲辰壬申","戊辰",-4.8,"伤官佩印"),
            ("丁卯壬寅癸卯丙辰","己巳",-4.8,"官杀泄财"),
            ("丁未乙巳甲午丁卯","壬申",-4.8,"印制食伤"),
            ("丁未癸卯戊寅乙卯","辛未",-1.2,"明印有制伤作用"),
            ("丙寅甲午丙午癸巳","戊辰",0,"阳刃用明官"),
        ]
        for chart, period, value, evidence in cases:
            with self.subTest(chart=chart, period=period):
                stem = luck_score(one(chart),period)["rows"][0]
                self.assertIn(evidence,stem["reason"])
                self.assertEqual(stem["points"],value)
                self.assertEqual(stem["pending"],value==0)

    def test_luck_labels_separate_mixed_and_unscored(self):
        data = analyse(pillars="乙亥壬午庚辰壬午",gender="女")
        periods = data["reports"][0]["luck"][0]["periods"]
        self.assertEqual([r["points"] for r in periods[0]["rows"]],[-4.8,7.2])
        self.assertIn("| -4.8 | +7.2 | 7.2 | 4.8 | +2.4 |",markdown(data))
        self.assertIn("| 不计分 | 未触发 | 0 | 0 | 0 |",markdown(data))
        self.assertIn("牵动月令", periods[5]["rows"][1]["reason"])
        self.assertTrue(periods[5]["rows"][1]["partial"])

    def test_luck_reductions_and_conflict(self):
        stem = luck_score(one("丁丑乙巳癸酉壬子"),"甲子")["rows"][0]
        self.assertEqual(stem["points"],2.4)
        self.assertIn("无同类根，减半",stem["calculation"])
        branch = luck_score(one("丁丑丙午丙午壬辰"),"癸亥")["rows"][1]
        self.assertEqual(branch["points"],3.6)
        self.assertIn("同五行同向",branch["calculation"])
        both = luck_score(one("丁丑庚戌庚子甲申"),"乙丑")["rows"][1]
        self.assertTrue(both["pending"])
        self.assertIn("同一字兼有利弊",both["reason"])
        self.assertEqual(both["points"],0)

    def test_new_structural_effects(self):
        # 覆盖重官、印受损但仍能缓冲、同柱重叠、会局和解冲。
        for chart, gz, code, amount in [
            ("丁未癸卯戊寅乙卯","乙丑","Y1",-4.8),
            ("丁未癸卯戊寅乙卯","辛未","Y2",-1.2),
            ("甲子己巳辛卯癸巳","乙丑","Y3",-2.4),
            ("乙亥庚辰丙申壬辰","乙亥","Y4",-3.6),
            ("丙子己亥乙酉壬午","己巳","Y5",-6),
            ("丁丑壬寅丙申壬辰","己巳","Y6",-2.4),
            ("丁丑庚戌庚子甲申","辛酉","Y7",-1.8),
            ("丁卯丁未庚午己卯","己巳","Y7",3.6),
            ("丁卯甲辰辛亥癸巳","壬申","Y8",2.4),
        ]:
            with self.subTest(code=code,chart=chart):
                step = luck_score(one(chart),gz)
                found = [a["points"] for r in step["rows"] for a in r["ledger"] if a["code"]==code]
                self.assertEqual(found,[amount])

    def test_branch_rescue_and_duplication(self):
        branch = luck_score(one("丁丑丙午丙午壬辰"),"甲子")["rows"][1]
        self.assertIn("可能解冲","".join(branch["checks"]))
        self.assertNotIn("Y5",[a["code"] for a in branch["ledger"]])
        branch = luck_score(one("丁丑癸卯乙卯己卯"),"癸酉")["rows"][1]
        self.assertEqual([item["code"] for item in branch["ledger"]],["Y5"])
        self.assertIn("只计一次",branch["reason"])

    def test_distinguish_ordinary_from_alternative(self):
        for chart, candidate in [("甲申壬申乙巳庚辰","化金候选"),
                                 ("戊戌戊午戊辰丙辰","专旺候选"),
                                 ("丙寅庚寅壬午乙巳","从势候选")]:
            base = one(chart)
            step = luck_score(base,"丙辰")
            self.assertIn(candidate,[v["title"] for v in step["alternate"]])
            self.assertTrue(step["provisional"])
            ordinary = luck_score(dict(base,warnings=[]),"丙辰")
            self.assertEqual(step["total"],ordinary["total"])
            self.assertFalse(ordinary["alternate"])
        self.assertFalse(luck_score(one("戊辰丙辰戊戌丙辰"),"丁酉")["alternate"])

    def test_transform_review(self):
        for chart, expected in [
            ("乙丑甲申甲辰己巳","甲己化土"),  # 《化象》3267，月令不同
            ("丙戌戊戌癸巳壬戌","戊癸化火"),  # 《化象》3291
            ("壬寅乙巳庚寅丙子","乙庚化金"),  # 四库本的巳月
            ("己卯丁卯壬午甲辰","丁壬化木"),
            ("乙亥丙戌辛丑戊子","丙辛化水"),
        ]:
            with self.subTest(chart=chart):
                base = one(chart)
                self.assertEqual(base["transform"]["title"],expected)
                self.assertIsNone(base["question"])
                self.assertTrue(base["warnings"])
                self.assertEqual(base["band"],band(base["score"]))
                self.assertIn(expected,markdown(analyse(pillars=chart)))
                self.assertEqual(luck_score(base,"壬午")["total"],
                                 luck_score(dict(base,transform=None),"壬午")["total"])
        self.assertIsNone(one("乙亥壬午庚辰壬午")["transform"])  # 年日隔位

    def test_conflicting_fire_sources(self):
        base = one("甲申壬申乙巳庚辰")
        self.assertTrue(base["transform"]["exact"])
        self.assertIn("时支辰藏乙",base["transform"]["rows"][2]["text"])
        for gz in ("丙辰","丁丑"):
            view = luck_score(base,gz)["alternate"][0]
            self.assertIn(gz[0]+"透干",view["note"])
            self.assertIn("不据此另扣",view["note"])
            self.assertTrue({("q",257),("s",2048)} <= {(v["book"],v["line"]) for v in view["refs"]})
        self.assertIn("戌冲时支辰",luck_score(base,"庚戌")["alternate"][0]["note"])
        other = one("壬寅乙巳庚寅丙子")
        self.assertNotIn("此例忌火",luck_score(other,"丙辰")["alternate"][0]["note"])

    def test_period_recap(self):
        from luck import series_summary
        data=analyse(pillars="乙亥壬午庚辰壬午",gender="双向")
        for s in data["reports"][0]["luck"]:
            self.assertIn(s["summary"],markdown(data))
            self.assertIn("实加 | 实扣",markdown(data))
        steps=[dict(change=1,delta=1,deducted=2),dict(change=-2,delta=0,deducted=2),
               dict(change=-3,delta=-3,deducted=3),dict(change=0,delta=0,deducted=0)]
        self.assertIn("有 3 步实扣，1 步低于原局，1 步的扣分被加分抵消",series_summary(steps))
        self.assertIn("上下限",series_summary(steps))

    def test_auto_manual_consistency(self):
        args=dict(date_str="1995-06-18",time_str="12:30",lon=121.47)
        raw=analyse(**args)["reports"][0]
        both=analyse(**args,gender="双向")["reports"][0]
        schedules=both.pop("luck")
        self.assertEqual(raw,both)
        self.assertEqual(len(schedules),2)
        self.assertEqual([s["periods"][0]["gz"] for s in schedules],["辛巳","癸未"])
        for sched in schedules:
            self.assertEqual(len(sched["periods"]),8)
            prev=None
            for entry in sched["periods"]:
                if prev:
                    self.assertEqual(date.fromisoformat(entry["start"])-prev,timedelta(days=1))
                prev=date.fromisoformat(entry["end"])
                self.assertEqual(entry["total"],luck_score(raw,entry["gz"])["total"])
        sample=analyse(**args,luck="乙酉")
        self.assertIn("78.2",markdown(sample))
        self.assertEqual(len(sample["reports"][0]["luck"][0]["periods"]),1)

    def test_pillar_luck_matches_dated_scores(self):
        pillars = "乙亥壬午庚辰壬午"
        direct = analyse(pillars=pillars, gender="双向")
        dated = analyse(date_str="1995-06-18", time_str="12:30", lon=121.47, gender="双向")
        text = markdown(direct)
        self.assertEqual(text.count("第 8 步"), 2)
        self.assertNotIn("日期按交运日估算", text)
        self.assertNotIn("2001-12-06", text)
        report, = direct["reports"]
        series = report.pop("luck")
        self.assertEqual(report, one(pillars))
        self.assertEqual(len(series), 2)
        for i, (sex, direction, sequence) in enumerate([
                ("男", "逆排", "辛巳 庚辰 己卯 戊寅 丁丑 丙子 乙亥 甲戌"),
                ("女", "顺排", "癸未 甲申 乙酉 丙戌 丁亥 戊子 己丑 庚寅")]):
            single = analyse(pillars=pillars, gender=sex)["reports"][0]["luck"]
            self.assertEqual(single, [series[i]])
            self.assertTrue(series[i]["label"].startswith(f"{sex} · {direction}"))
            steps = series[i]["periods"]
            self.assertEqual([p["gz"] for p in steps], sequence.split())
            for order, p in enumerate(steps, 1):
                reference = dated["reports"][0]["luck"][i]["periods"][order-1]
                expected = {k:v for k,v in reference.items() if k not in ("start", "end")}
                self.assertEqual(p, dict(expected, order=order))
                self.assertEqual(p["base"], 71)
                self.assertAlmostEqual(p["total"], 71 + p["change"])

    def test_pillar_luck_yang_year_and_cycle_wrap(self):
        for month, first in [("癸亥", ["甲子", "壬戌"]), ("甲子", ["乙丑", "癸亥"])]:
            both = analyse(pillars=f"戊辰{month}甲子甲子", gender="双向")["reports"][0]["luck"]
            self.assertEqual([s["periods"][0]["gz"] for s in both], first)
            self.assertIn("男 · 顺排", both[0]["label"])
            self.assertIn("女 · 逆排", both[1]["label"])

    def test_missing_or_invalid_luck_inputs(self):
        for kwargs in [dict(luck="甲丑"),dict(gender="未知"),dict(luck="壬申",gender="女")]:
            with self.assertRaises(ValueError):
                analyse(pillars="乙亥壬午庚辰壬午",**kwargs)
        self.assertFalse(analyse(date_str="1995-06-18",gender="女")["reports"])
        self.assertNotIn("luck",one("乙亥壬午庚辰壬午"))

    def test_library(self):
        cases = json.loads((BASE / "references/cases.json").read_text(encoding="utf8"))
        counts = Counter()
        totals = []
        for p in sorted({tuple(c["pillars"]) for c in cases}):
            try:
                result = evaluate(p)
            except ValueError as e:
                self.assertRegex(str(e), "年干与月干不符|日干与时干不符")
                counts["配对待核"] += 1
                continue
            self.assertEqual(result, evaluate(p))
            self.assertEqual(len(result["dims"]), 5)
            for d in result["dims"]:
                self.assertLessEqual(0, d["score"])
                self.assertLessEqual(d["score"], d["limit"])
                self.assertEqual(d["base"]+sum(x["points"] for x in d["rows"]), d["score"])
            if result["kind"]=="普通格":
                q=result["quality"]
                self.assertEqual(q["credited"],min(q["cap"],q["foundation"]+q["application"]))
                if q["effect"]<=1:
                    self.assertLessEqual(q["credited"],11)
                if not q["connected"]:
                    self.assertEqual(q["flow"]["core_points"],0)
                    self.assertLessEqual(result["dims"][2]["score"],4)
                if q["state"] in ("未成格","破格无救"):
                    self.assertEqual(q["integrity"],0)
            self.assertEqual(result["base"],0)
            self.assertTrue(all(d["base"]==0 for d in result["dims"]))
            self.assertTrue(all(row["points"]>=0 for d in result["dims"] for row in d["rows"]))
            self.assertEqual(sum(d["limit"] for d in result["dims"]),100)
            self.assertEqual(sum(d["score"] for d in result["dims"]), result["bonus"])
            for row in result["defects"]:
                self.assertLessEqual(row["points"],0)
                self.assertEqual(row["relief"]-row["gross"],row["points"])
                self.assertTrue(row["evidence"] and row["source"])
            self.assertEqual(result["penalty"],sum(x["points"] for x in result["defects"]))
            self.assertEqual(result["raw_score"],result["bonus"]+result["penalty"])
            self.assertEqual(result["score"],max(0,result["raw_score"]))
            counts[result["band"]] += 1
            if not result["warnings"]:
                totals.append(result["score"])
        self.assertEqual(len(totals), 537)
        self.assertEqual(median(totals),66)
        self.assertEqual(sum(counts.values())-len(totals)-counts["配对待核"],214)
        self.assertEqual(counts["配对待核"],119)
        print(f"去重后 {sum(counts.values())} 组，{dict(counts)}，常规样本中位数 {median(totals)}")


if __name__ == "__main__":
    unittest.main()
