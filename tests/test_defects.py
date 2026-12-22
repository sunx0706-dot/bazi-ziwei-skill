"""零起点、分格损伤、同因去重与救应的回归例。"""
import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / ".claude/skills/bazi-ziwei-report"
sys.path.insert(0, str(BASE / "scripts"))
from score import analyse, markdown, _ordinary


def report(pillars):
    return analyse(pillars=pillars)["reports"][0]


def issue(pillars, code, path=None):
    # 某些旧盘在新选择器下改取他格，仍单测原路径上的减免。
    r = report(pillars)
    if path:
        r = _ordinary(r["pillars"], *path)
    row, = [x for x in r["defects"] if x["code"]==code]
    return row


class Defects(unittest.TestCase):
    def test_distinct_failures_all_count(self):
        rows = report("辛酉庚寅己巳乙亥")["defects"]
        counted = {x["code"]:x["points"] for x in rows}
        self.assertEqual(counted["P01"],-10)
        self.assertEqual(counted["P02"],-4)
        self.assertLess(sum(x["points"] for x in rows),-14)

    def test_rescue_and_ancient_examples(self):
        # 《子平真诠》253、619 行。隔位另有乙不妨碍年庚与月乙相合。
        for p in ("庚午乙酉甲子乙亥","庚寅乙酉甲子戊辰"):
            x=issue(p,"P02")
            self.assertEqual((x["gross"],x["relief"],x["points"]),(7,7,0))
        self.assertEqual(issue("戊申甲子庚午丁丑","P01")["points"],0)
        self.assertEqual(issue("甲申壬申乙巳戊寅","P05",("壬","中余气透干"))["points"],0)
        self.assertFalse(any(x["code"]=="G2" and x["points"] for x in report("癸酉戊午庚寅丁丑")["defects"]))

    def test_same_conflict_not_charged_twice(self):
        p="癸未己未庚子丁亥"
        self.assertLess(issue(p,"P01")["points"],0)
        self.assertEqual(issue(p,"D3")["points"],0)
        self.assertIn("不再扣分",issue(p,"D3")["evidence"])

    def test_per_pattern_triggers(self):
        cases = {"P03":"庚子己卯庚午甲申","P04":"庚午癸未丙午壬辰","P05":"癸亥丁巳己酉壬申",
                 "P06":"辛卯庚寅丁亥癸卯","P07":"壬申辛亥庚子戊子","P08":"辛酉乙未己巳丙寅",
                 "P09":"甲申戊辰壬子丁未","P10":"戊寅乙卯己丑甲戌","P11":"辛亥庚寅癸亥壬子",
                 "P12":"丁酉丙午丙辰己丑","P13":"丙申辛卯甲寅壬申","P14":"丁卯甲辰戊辰甲子",
                 "P15":"甲申庚午丁卯乙巳","P16":"庚申己丑己未乙亥","P17":"戊辰甲寅己未乙丑",
                 "P18":"戊辰丙辰戊戌丙辰","B4":"戊戌戊午戊辰丙辰","D4":"己丑庚午庚午壬午",
                 "E4":"庚寅甲申己巳己巳","G1":"丁巳丁未壬申癸卯","G2":"癸未戊午辛卯癸巳"}
        for code,p in cases.items():
            with self.subTest(code=code):
                path = {"P09":("戊","月令本气","食神"),"G2":("丁","月令本气","印星")}.get(code)
                self.assertLess(issue(p,code,path)["points"],0)

    def test_month_anchors(self):
        # 午藏丁己，月令无透干时与另三正相同。己透仍取中气。
        for m in ("甲午","丁酉","庚子","辛卯"):
            year = "丙子" if m=="丁酉" else "辛亥"
            a = report(year+m+"甲申壬申")["dims"][0]["rows"][0]
            self.assertEqual(a["points"],9,m)
        self.assertEqual(report("辛亥甲午甲申己巳")["dims"][0]["rows"][0]["points"],12)

    def test_support_in_summer_and_hidden_injury(self):
        r = report("辛卯甲午甲申戊辰")
        self.assertTrue(r["season"]["hold"])
        other=report("辛亥甲午甲申甲子")
        self.assertFalse(other["season"]["hold"])
        self.assertEqual(other["season"]["points"],4)
        self.assertIn("按伤官",other["conclusion"])
        light = issue("辛亥甲午甲申甲子","P01")
        self.assertEqual((light["gross"],light["relief"],light["points"]),(9,4,-5))
        full = issue("辛亥甲午甲戌丙寅","P01",("丁","月令本气","财星"))
        self.assertEqual((full["relief"],full["points"]),(0,-9))
        self.assertIn("寅午戌",full["evidence"])
        shown = issue("辛亥甲午甲申丁卯","P01")
        self.assertEqual((shown["gross"],shown["relief"]),(5,0))
        self.assertNotIn("静藏",shown["evidence"])

    def test_conclusions_when_effects_conflict(self):
        data = analyse(pillars="丁亥壬子庚子辛巳",luck="戊寅")
        r=data["reports"][0]
        step=r["luck"][0]["periods"][0]
        branch=step["rows"][1]
        self.assertTrue(branch["pending"] and step["provisional"])
        self.assertEqual(branch["status"],"不计分")
        self.assertIn("方向相反",branch["reason"])
        self.assertEqual(step["change"],4.8)
        text=markdown(data)
        self.assertIn(step["conclusion"],text)
        self.assertIn(r["conclusion"],text)
        self.assertNotRegex(text,"待核|待复核|另查|须查|还要看|需看|需核|可以这样问")

    def test_floor_and_audit_trail(self):
        data=analyse(pillars="己卯丁卯壬午癸卯")
        r=data["reports"][0]
        self.assertEqual((r["raw_score"],r["score"]),(-2,0))
        self.assertIn("低于 0 分按 0 分显示",markdown(data))
        for row in r["defects"]:
            self.assertIn(row["code"]+" "+row["title"],markdown(data))

    def test_zero_start_and_separate_period(self):
        data=analyse(pillars="乙亥壬午庚辰壬午",luck="乙酉")
        r=data["reports"][0]
        self.assertIn("原局 0 + 75 − 4 = 71",markdown(data))
        self.assertEqual(r["base"],0)
        self.assertEqual(r["luck"][0]["periods"][0]["total"],78.2)
        self.assertEqual([d["limit"] for d in r["dims"]],[35,25,20,10,10])
        self.assertNotIn("基准 60",markdown(data))
