"""V3 用同证据换序、古例、合成四柱和反例检查规则。"""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".claude/skills/bazi-ziwei-report/scripts"))
import score
from luck import luck_score
from patterns import LEVELS
from pillar_choices import CYCLE


def chart(text):
    return score.evaluate([text[i:i+2] for i in range(0,8,2)])


class Patterns(unittest.TestCase):
    def test_order_independent(self):
        for p in ("甲申壬申乙巳戊寅","甲申戊辰壬子丁未","丁未癸卯戊寅乙卯","丁丑壬子丁亥甲辰"):
            r = chart(p)
            pivots = score.monthly_choices(r["pillars"])
            with patch.dict(score.PARTNERS,{k:v[::-1] for k,v in score.PARTNERS.items()}), patch.object(
                    score,"monthly_choices",return_value=dict(reversed(list(pivots.items())))):
                self.assertEqual(chart(p),r)
            self.assertEqual(sum(c["selected"] for c in r["candidates"]),1)
            self.assertTrue(all(c["decision"] and c["evidence"] and c["refs"] for c in r["candidates"]))

    def test_counterevidence(self):
        r = chart("甲申戊辰壬子丁未")
        self.assertEqual(r["partner"],"印星")
        rejected = next(c for c in r["candidates"] if c["name"]=="七杀取食神")
        self.assertTrue(any(d["code"]=="P09" for d in rejected["deductions"]))
        r = chart("丁未癸卯戊寅乙卯")
        self.assertEqual(r["partner"],"财星")
        self.assertEqual(next(d["gross"] for d in r["defects"] if d["code"]=="P05"),4)
        r = chart("丁丑壬寅己巳丙寅")
        self.assertLess(next(c["score"] for c in r["candidates"] if c["selected"]),
                        max(c["score"] or 0 for c in r["candidates"]))

    def test_stages(self):
        levels=set()
        for p,s in [("丁丑丙午丙午壬辰","成格"),("丁丑乙巳癸酉壬子","成中有败"),
                    ("丁丑壬寅丙申壬辰","未成格"),
                    ("丁丑壬寅己巳丙寅","败中有成"),("丁丑癸卯丙戌辛卯","成中有败"),
                    ("丁丑癸丑庚子乙酉","破格无救"),("丁亥壬子庚子辛巳","未成格"),
                    ("丙子辛卯丙子辛卯","破格有救")]:
            r=chart(p)
            self.assertEqual(r["quality"]["state"],s)
            self.assertIn(s,r["conclusion"])
            self.assertIn(r["quality"]["tier"],r["conclusion"])
            for d in r["defects"]:
                levels.update([d["severity_before"],d["severity"]])
                self.assertLessEqual(LEVELS.index(d["severity"]),LEVELS.index(d["severity_before"]))
        self.assertTrue(set(LEVELS[1:])<=levels)

    def test_special_positive_controls(self):
        # 前两例见《滴天髓阐微》842、3396。其他为合成干支，仅验证条件。
        for p,name in [("甲寅丁卯甲辰丙寅","曲直格"),("丁卯壬寅癸卯丙辰","从儿格"),
                       ("癸卯甲子己酉乙亥","从财格"),("癸亥乙卯己卯甲子","从杀格"),
                       ("庚戌己丑甲子庚午","甲己化土"),("丁未乙巳癸卯戊午","戊癸化火"),
                       ("甲寅丙寅壬午丁未","丁壬化木"),("癸酉癸亥丙子辛卯","丙辛化水"),
                       ("戊申庚申乙酉戊子","乙庚化金")]:
            with self.subTest(p=p):
                r=chart(p)
                self.assertEqual(r["pattern"],name)
                self.assertEqual([d["rows"][0]["code"] for d in r["dims"]],["T1","T2","T3","T4","T5"])
                self.assertTrue(all(d["code"].startswith("S") for d in r["defects"]))
                fixed=deepcopy(r)
                steps=[luck_score(r,g) for g in CYCLE]
                self.assertTrue(any(s["deducted"] for s in steps))
                self.assertTrue(any(s["added"] for s in steps))
                self.assertEqual(r,fixed)
                for s in steps:
                    self.assertEqual(s["total"],min(100,max(0,round(r["score"]+s["change"],1))))
                    self.assertFalse(s["alternate"])

    def test_special_rejections(self):
        for p,kind,reason in [("癸卯甲子己丑乙亥","从财","印比"),
                              ("癸亥乙卯己丑甲子","从杀","印比"),
                              ("丁卯壬寅癸酉丙辰","从儿","印或官杀"),
                              ("甲寅丁卯甲申丙寅","专旺","未齐"),
                              ("戊申庚申乙卯戊子","化气","仍有根")]:
            c=next(c for c in chart(p)["candidates"] if c["kind"]==kind)
            self.assertIsNone(c["score"])
            self.assertIn(reason,c["evidence"])

    def test_special_clash_or_relief(self):
        r = chart("甲寅丁卯甲辰丙寅")
        clash = luck_score(r,"甲戌")
        self.assertFalse(clash["rows"][1]["disrupted"])  # 辰戌四库冲
        clash = luck_score(r,"癸酉")
        self.assertTrue(clash["rows"][1]["disrupted"])
        self.assertEqual(len(clash["rows"][1]["ledger"]),1)
        self.assertEqual(clash["structure"]["event"],"破格")
        demo = luck_score(chart("乙亥壬午庚辰壬午"),"癸未")
        self.assertEqual(demo["structure"]["event"],"破格有救")
        self.assertEqual(demo["change"],2.4)

    def test_period_transitions(self):
        for p,g,event in [("丁丑壬子辛巳丙申","丁卯","补格"),("丁丑壬子丁亥甲辰","癸酉","破格"),
                          ("丁丑庚戌庚子甲申","癸酉","变格"),("丁丑癸卯丙戌辛卯","丁卯","救格")]:
            r=chart(p)
            step=luck_score(r,g)
            self.assertEqual(step["structure"]["event"],event)
            self.assertEqual(step["structure"]["before"],r["quality"]["state"])
            self.assertIn(event,step["conclusion"])
            self.assertEqual(luck_score(r,g),step)

    def test_core_is_not_a_side_link(self):
        r = chart("壬申辛亥辛酉庚寅")
        q = r["quality"]
        self.assertEqual(q["flow"]["core"],"伤官生财")
        self.assertFalse(q["connected"])
        self.assertEqual((q["flow"]["core_points"],q["flow"]["extra_points"]),(0,4))
        self.assertEqual(q["credited"],9)
        self.assertEqual(q["integrity"],0)

    def test_same_point_and_indirect_support(self):
        r = chart("乙亥壬午庚辰壬午")
        self.assertTrue(all("月支午" in link for link in r["paths"]))
        self.assertNotEqual(r["quality"]["tier"],"有情有力")
        r = chart("乙亥乙酉乙卯丁丑")
        self.assertEqual(r["quality"]["flow"]["core_points"],8)
        self.assertIn("时支丑藏辛",r["paths"][0])
        self.assertIn("六冲",r["conclusion"])

    def test_alternative_and_boundary(self):
        r=chart("甲戌丙寅戊寅丙辰")
        self.assertEqual((r["partner"],r["quality"]["credited"]),("印星",11))
        self.assertEqual(r["dims"][1]["rows"][1]["points"],12)
        self.assertIn("插值",r["dims"][1]["rows"][1]["calculation"])
        self.assertIn("七杀缺少食神配合",[c["name"] for c in r["candidates"]])

    def test_direct_damage_and_generic_buffer(self):
        step=luck_score(chart("甲子丙寅己丑甲子"),"乙巳")
        self.assertEqual(step["structure"]["event"],"破格")
        self.assertEqual((step["added"],step["deducted"],step["change"]),(3.6,6,-2.4))
        self.assertIn("Y9",step["rows"][1]["calculation"])
        rescue=luck_score(chart("乙亥壬午庚辰壬午"),"癸未")
        self.assertNotIn("Y9",rescue["rows"][1]["calculation"])
        self.assertEqual(rescue["added"],7.2)
