#!/usr/bin/env python3
"""把排盘脚本的结果导出成视频页面的 EPISODE 数据，并生成本期的 HTML。

用法：
  python3 export_episode.py episodes/jensen.json
  python3 export_episode.py episodes/jensen.json --template ceo_video.html --out ceo_video_jensen.html

配置文件（JSON）分两部分：
  "input"：排盘参数（date, time, gender, lon, now, future）
  其余字段：手写内容（hook、timeline、highlights、verdict 等），原样并入 EPISODE。
排盘得出的四柱、五行、大运、流年、紫微十二宫、四化全部自动生成，不需要手抄。
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_PAIPAN = HERE.parent / ".claude/skills/bazi-ziwei-report/scripts/paipan.py"
SHA = {"擎羊", "陀罗", "火星", "铃星", "地空", "地劫"}
AUX_SHOW = {"左辅", "右弼", "文昌", "文曲", "天魁", "天钺", "禄存", "天马"} | SHA
HUA = {"禄": "lu", "权": "quan", "科": "ke", "忌": "ji"}
MARK_START, MARK_END = "/*EPISODE_START*/", "/*EPISODE_END*/"


def run_paipan(paipan, inp):
    cmd = [sys.executable, str(paipan), "--date", inp["date"], "--time", inp["time"],
           "--gender", inp["gender"], "--now", str(inp.get("now", 2026)),
           "--future", str(inp.get("future", 11))]
    if "lon" in inp:
        cmd += ["--lon", str(inp["lon"])]
    if inp.get("no_solar"):
        cmd += ["--no-solar"]
    if "hour_index" in inp:
        cmd += ["--hour-index", str(inp["hour_index"])]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("排盘失败：\n" + r.stderr)
    return r.stdout


def table_rows(text, header_regex):
    """返回某个以 header_regex 开头的小节里所有表格行（已拆成单元格，跳过表头和分隔行）。"""
    m = re.search(header_regex, text)
    if not m:
        return []
    rows, seen_header = [], False
    for line in text[m.end():].splitlines():
        if line.startswith("## ") or line.startswith("### "):
            if rows:
                break
            continue
        if not line.startswith("|"):
            if rows:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if set("".join(cells)) <= set("-: "):
            continue
        if not seen_header:
            seen_header = True
            continue
        rows.append(cells)
    return rows


KIND = {"六冲": "冲", "天干相冲": "冲", "六合": "合", "天干五合": "合", "六破": "破", "六害": "害",
        "三合半合": "半合", "三合拱合": "拱合", "三合拱合(缺中神)": "拱合", "子卯刑": "刑", "自刑": "自刑", "暗合": "暗合",
        "三刑全": "三刑", "三刑(二见)": "刑", "三合全局": "三合", "三会全局": "三会", "岁运并临": "岁运并临"}
GZ = "甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥"


def short_structs(s, limit=4):
    out = []
    for item in s.split("；"):
        item = re.sub(r"（[^）]*）", "", item).strip()
        if not item:
            continue
        if ":" not in item:
            out.append(KIND.get(item, item)); continue
        kind, where = item.split(":", 1)
        k = KIND.get(kind, kind)
        pair = re.findall(r"(?:年|月|日|时|运|岁|流月)([%s])" % GZ, where)
        if not pair:  # 三刑全:寅巳申 / 三合全局:亥卯未木局
            pair = re.findall(r"[%s]" % GZ, where.split("局")[0])[:3]
        txt = "".join(pair) + k
        if txt not in out:
            out.append(txt)
    pri = lambda x: 0 if re.search(r"并临|三刑|三合$|三会|冲", x) else 1
    out.sort(key=pri)
    return " · ".join(out[:limit])


def parse(text, now):
    ep = {}
    # 四柱
    pz = table_rows(text, r"## 二、四柱")
    d = {r[0]: r[1:5] for r in pz}
    ep["pillars"] = []
    for k, name in enumerate(["年柱", "月柱", "日柱", "时柱"]):
        g = d["干"][k]
        gan, ss = g[0], (re.search(r"（(.+?)）", g).group(1) if "（" in g else "")
        zhi = d["支"][k][0]
        cang = " ".join(x.strip()[0] for x in d["藏干"][k].split("、") if x.strip())
        ep["pillars"].append([name, ss, gan, zhi, cang])
    # 五行
    ep["five"] = [[r[0], int(round(float(r[2].rstrip("%"))))] for r in table_rows(text, r"## 五、五行")]
    # 大运
    dy = []
    for r in table_rows(text, r"## 七、大运"):
        y0 = int(r[1].split("–")[0]); a0 = int(r[2].split("–")[0])
        dy.append([r[0], y0, a0])
    cur = max((i for i, x in enumerate(dy) if x[1] <= now), default=0)
    for i, x in enumerate(dy):
        if i == cur:
            x.append("cur")
        elif i == cur + 1:
            x.append("next")
    ep["dayun"] = dy
    # 紫微
    hm = re.search(r"## 九、紫微斗数（[^；]*；(.+?)；命主 (.+?)，身主 (.+?)）", text)
    ju, mingzhu, shenzhu = hm.group(1), hm.group(2), hm.group(3)
    sm = re.search(r"生年四化（(.)）：禄(\S+) 权(\S+) 科(\S+) 忌(\S+)", text)
    year_gan = sm.group(1)
    ep_sihua = [[sm.group(2), "禄", "lu"], [sm.group(3), "权", "quan"], [sm.group(4), "科", "ke"], [sm.group(5), "忌", "ji"]]
    g = {}
    ming_b = shen_b = None
    for r in table_rows(text, r"## 九、紫微斗数"):
        if len(r) < 7 or not re.match(r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]", r[1]):
            continue
        name, gz, stars, aux, misc, dx, shen = r[:7]
        ms = []
        if stars and stars != "空宫":
            for s in stars.split("、"):
                mm = re.match(r"(\S+?)\((.+?)\)", s)
                if mm:
                    nm, attrs = mm.group(1), mm.group(2).split(",")
                    item = [nm, attrs[0]]
                    for a in attrs[1:]:
                        if a in HUA:
                            item.append(HUA[a])
                    ms.append(item)
                else:
                    ms.append([s, ""])
        aux_list = [re.sub(r"\(.+?\)", "", a) for a in aux.split("、") if a]
        aux_list = [a for a in aux_list if a in AUX_SHOW]
        misc_list = [m for m in misc.split("、") if m][: max(0, 3 - len(aux_list))]
        as_html = " ".join(f"<span class=sha>{a}</span>" if a in SHA else a for a in aux_list + misc_list)
        b = gz[1]
        g[b] = {"n": name, "gz": gz, "ms": ms, "as": as_html, "dx": dx}
        if name == "命宫":
            g[b]["ming"] = 1; ming_b = b
        if shen == "身":
            g[b]["shen"] = 1; shen_b = b
    # 当前大限
    birth_year = int(re.search(r"# 排盘数据（(\d{4})", text).group(1))
    age = now - birth_year + 1
    cur_dx = next((v for v in g.values() if int(v["dx"].split("–")[0]) <= age <= int(v["dx"].split("–")[1])), None)
    rows = [f"{ju} · 命主 <b>{mingzhu}</b> · 身主 <b>{shenzhu}</b>",
            f"命宫 <b>{g[ming_b]['gz']}</b> · 身宫 <b>{g[shen_b]['gz']}（{g[shen_b]['n']}）</b>"]
    if cur_dx:
        rows.append(f"当前大限 <b>{cur_dx['dx']} {cur_dx['n']}</b>")
    ep["ziwei"] = {"center": {"rows": rows, "year": year_gan}, "g": g, "sihua": ep_sihua}
    # 流年
    name2b = {v["n"]: b for b, v in g.items()}
    years = []
    for r in table_rows(text, r"## 八、流年"):
        y = int(r[0]); a = y - birth_year + 1
        dxb = next((b for b, v in g.items() if int(v["dx"].split("–")[0]) <= a <= int(v["dx"].split("–")[1])), None)
        hua = []
        for tok in r[6].split():
            hua.append([tok[1:], HUA[tok[0]]])
        years.append({"y": y, "gz": r[1], "yun": r[2], "ss": r[3], "st": short_structs(r[4]),
                      "ming": name2b.get(r[5]), "dx": dxb, "hua": hua})
    ep["years"] = years
    ep["birthYear"] = birth_year
    ep["now"] = now
    return ep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--template", default=str(HERE / "ceo_video.html"))
    ap.add_argument("--out")
    ap.add_argument("--paipan", default=str(DEFAULT_PAIPAN))
    ap.add_argument("--json-only", action="store_true", help="只打印 EPISODE 数据")
    a = ap.parse_args()
    cfg = json.loads(Path(a.config).read_text(encoding="utf-8"))
    inp = cfg.pop("input")
    auto = parse(run_paipan(a.paipan, inp), int(inp.get("now", 2026)))
    hot = cfg.pop("hot", [])
    for b in hot:
        auto["ziwei"]["g"][b]["hot"] = 1
    if "centerTitle" in cfg:
        auto["ziwei"]["center"]["title"] = cfg["centerTitle"]
    cp = cfg.get("coverPhoto")
    if cp and cp.get("src"):
        import base64, mimetypes
        src = Path(a.template).parent / cp["src"]
        if not src.exists():
            sys.exit(f"封面照片不存在：{src}")
        mime = mimetypes.guess_type(str(src))[0] or "image/jpeg"
        cp["data"] = f"data:{mime};base64," + base64.b64encode(src.read_bytes()).decode()
    ep = {**cfg, **auto}
    js = "const EPISODE = " + json.dumps(ep, ensure_ascii=False, indent=1) + ";"
    if a.json_only:
        print(js); return
    tpl = Path(a.template).read_text(encoding="utf-8")
    i, j = tpl.index(MARK_START), tpl.index(MARK_END)
    html = tpl[: i + len(MARK_START)] + "\n" + js + "\n" + tpl[j:]
    out = Path(a.out or Path(a.template).with_name(f"ceo_video_{ep.get('id', 'episode')}.html"))
    out.write_text(html, encoding="utf-8")
    print(f"已生成 {out}（流年 {len(ep['years'])} 年，大运 {len(ep['dayun'])} 步）")


if __name__ == "__main__":
    main()
