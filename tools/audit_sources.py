"""比对已经取得的公开网页。来源清单及报告用 UTF-8 保存，需 opencc-python-reimplemented 及 beautifulsoup4。"""
import argparse
import json
import re
import html
import time
import urllib.parse
import urllib.request
from opencc import OpenCC
from collections import Counter

converter = OpenCC("t2s")

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / ".claude/skills/bazi-ziwei-report/references"
BOOKS = {"z":"ziping_zhenquan", "d":"ditiansui_chanwei", "s":"sanming_tonghui",
         "q":"qiongtong_baojian", "y":"yuanhai_ziping"}
LABELS = dict(z="子平真诠", d="滴天髓阐微", s="三命通会", q="穷通宝鉴", y="渊海子平")


def normalize(s):
    return re.sub(r"[^\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002ee5f\U0002f800-\U0002fa1f\U00030000-\U0003347f]", "", s)


def segments():
    for key, book in BOOKS.items():
        lines = (REF/(book+".md")).read_text(encoding="utf-8").splitlines()
        refs = [i for i, line in enumerate(lines, 1) if i > 5 and re.match(r"(链接|来源)：https://", line)]
        for j, start in enumerate(refs or [5]):
            end = refs[j+1]-2 if j+1 < len(refs) else len(lines)
            body = [s for s in lines[start:end] if not s.startswith(("#","关键词：","来源："))]
            title = lines[start-2].lstrip("# ") if refs else "全书"
            yield key, (key+str(start) if refs else key), title, start+1, end, body


def simplify(text):
    return normalize(converter.convert(text)).translate(str.maketrans("剋洩綬羣纔瞭餘裏燄","克泄绶群才了余里焰"))


def refresh(folder):
    """可选重新取页，先前取过的页面保留。"""
    folder.mkdir(exist_ok=True, parents=True)
    urls = {}
    for key,name,_,first,_,_ in segments():
        lines=(REF/(BOOKS[key]+".md")).read_text(encoding="utf8").splitlines()
        link = lines[first-2].split("：",1)[1] if key not in "qy" else lines[2].split(" ")[-1]
        urls[name] = link.replace("/wiki/", "/zh-hans/")
    urls.update(sk="https://zh.wikisource.org/wiki/三命通會_(四庫全書本)",
                dts="https://zh.wikisource.org/wiki/滴天髓",
                w="https://chinesebooks.github.io/yijingshuji/qianliminggao/115101.html",
                w2="https://chinesebooks.github.io/yijingshuji/qianliminggao/115105.html")
    for i in range(1,13):
        urls["sk"+str(i)]=urls["sk"]+"/卷%02d"%i
    (folder/"links.json").write_text(json.dumps(urls,ensure_ascii=False,indent=2),encoding="utf8")
    for key,url in urls.items():
        target=folder/(key+".txt")
        if target.exists() and (folder/(key+".html")).exists():
            continue
        time.sleep(1)
        req=urllib.request.Request(urllib.parse.quote(url,safe=":/?=%&"),headers={"User-Agent":"BaziTextAudit/1.2"})
        with urllib.request.urlopen(req,timeout=25) as r:
            raw=r.read().decode()
        (folder/(key+".html")).write_text(raw,encoding="utf8")
        t=html.unescape(re.sub("<[^>]+>","",re.sub(r"<(script|style).*?</\1>","",raw,flags=re.S)))
        target.write_text("".join(t.split()),encoding="utf8")


def page_body(path, key):
    """抽出对应正文。保留正文表格，排除编辑控件、页眉页脚及上下篇导航。"""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(path.read_text(encoding="utf8"), "html.parser")
    main = soup.select_one("#articleContent, .lacontent, .mw-parser-output")
    if main is None:
        raise ValueError(f"{path} 未找到正文")
    if "mw-parser-output" in main.get("class", []) and key in ("q","y"):
        header = main.find("div",recursive=False)
        if not header or not normalize(header.get_text()).startswith(LABELS[key]):
            raise ValueError(f"{path} 书头结构已变")
        header.decompose()
    for node in main.select(".mw-heading, .ws-header, .ws-footer, .licenseContainer, .metadata, .contextdhall, style, script"):
        node.decompose()
    for p in main.select("p"):
        if p.get_text(strip=True).startswith("关键词："):
            p.decompose()
    return normalize(main.get_text())


def compare_bodies(folder, urls):
    from difflib import SequenceMatcher
    counts = Counter()
    differences = []
    summary = []
    for key, name, title, first, last, body in segments():
        local = normalize("".join(body))
        online = page_body(folder/(name+".html"),key)
        if not local or not online:
            raise ValueError(f"{name} 正文为空")
        if local == online:
            counts["same"] += 1
            continue
        # 第三轮保留字序，按原字比较，另查整页归并后的结果。
        folded = simplify(local) == simplify(online)
        counts["fold" if folded else "diff"] += 1
        lines = (REF/(BOOKS[key]+".md")).read_text(encoding="utf8").splitlines()
        locs = [i for i in range(first,last+1) if not lines[i-1].startswith(("#","关键词：","来源："))
                for _ in normalize(lines[i-1])]
        assert len(locs) == len(local)
        changes = []
        for op,i,j,m,n in SequenceMatcher(None,local,online,autojunk=False).get_opcodes():
            if op == "equal":
                continue
            counts[op] += 1
            at = locs[min(i,len(local)-1)]
            where = f"[{at}]({BOOKS[key]}.md#L{at})"
            context = local[max(i-8,0):i]+"【"+(local[i:j] or "∅")+"】"+local[j:j+8]
            changes.append(f"| {where} | {context} | {online[m:n] or '∅'} |")
        summary.append(f"| [{LABELS[key]} · {title}]({urls[name]}) | {len(local)} | {len(online)} | {len(changes)} | {'一致' if folded else '待辨'} |")
        differences.extend([f"### {LABELS[key]} · {title}", "", "| 库内行 | 仓库上下文及差异 | 网页对应字 |",
                            "|---|---|---|", *changes, ""])
    report = ["# 五书正文顺序比对与待核差异", "",
              "第三轮从网页快照提取正文，剔除网页导航、书头、编辑控件及篇章标题等，保留正文表格。两侧保留基本、兼容及扩展区汉字，按页从头至尾比较字序。另对整页作繁简与异体字归并。标点、非收录字区及图像未比对。页面自带的来源或完整性警告应另查，字序一致也不能证明底本可靠。", "",
              f"共 {counts['same']+counts['fold']+counts['diff']} 页。原字一致 {counts['same']} 页，另有 {counts['fold']} 页归并后一致，余 {counts['diff']} 页仍有差异。原字对齐得到 {counts['replace']} 处替换、网页多出 {counts['insert']} 处、仓库多出 {counts['delete']} 处。对齐位置为程序判断，重复字句可能有多种切法。", "",
              "下表仅列原字存在差异的页面。点击行号可读仓库原段，点击篇名可查对应网页。∅ 表示该侧为空。", "",
              "| 篇目 | 仓库字数 | 网页字数 | 差异段数 | 整页归并后 |","|---|---:|---:|---:|---|", *summary, "",
              "## 原字差异逐条定位", "", *differences]
    print(counts)
    return report


def audit(folder):
    urls = json.loads((folder/"links.json").read_text(encoding="utf8"))
    rows, stats, misses = [], {}, []
    for key, name, title, first, last, body in segments():
        online = normalize((folder/(name+".txt")).read_text(encoding="utf8"))
        if not online:
            raise ValueError(name+" 没有取得正文")
        raw = normalize("".join(body))
        blocks = [raw[i:i+16] for i in range(0,len(raw),16)]
        missing = [b for b in blocks if b not in online]
        count = len(blocks) - len(missing)
        simple_online = simplify(online) if missing else ""
        missing = [part for part in missing if simplify(part) not in simple_online]
        norm_hits = len(blocks)-len(missing)
        stats.setdefault(key,Counter()).update(pages=1,chars=len(raw),hits=count,folded=norm_hits,n=len(blocks))
        rows.append(f"| {LABELS[key]} | [{title}]({urls[name]}) | {first}–{last} | {count}/{len(blocks)} | {norm_hits}/{len(blocks)} |")
        if missing:
            misses.append(f"## {LABELS[key]} · {title} · {first}–{last}\n\n"+"　".join(missing))
    lines = ["# 五书网页对读清单", "", "库内正文按来源页分段，去掉标点、数字、拉丁字母、空白和标题等，保留汉字原字形。自段首每 16 字切一块，尾块保留。在对应网页去标签后的全文中查找连续字串。表中分子为找到的块数，分母为总块数。", "",
             "全量单向检索。第二遍对未命中块使用 OpenCC t2s 及少量异体字归并。两列均非正确率。异体字、图表、站点缺文、换序和排版均可能造成差异。命中也不能排除两边共有的错字、网页另有段落或底本误署。篇目标题、目录和源链接不作正文。第三轮另见[正文顺序比对及差异定位](unmatched.md)。", "",
             "| 本地底本 | 对应页数 | 比对汉字 | 原字匹配 | 归并后匹配 | 归并后占比 |", "|---|---:|---:|---:|---:|---:|"]
    for k, st in list(stats.items())+[("合计",sum(stats.values(),Counter()))]:
        lines.append(f"| {LABELS.get(k,k)} | {st['pages']} | {st['chars']} | {st['hits']}/{st['n']} | {st['folded']}/{st['n']} | {st['folded']/st['n']:.2%} |")
    lines += ["", "## 逐页结果", "", "| 书 | 在线对应页 | 仓库行号 | 原字匹配 | 归并后匹配 |", "|---|---|---:|---:|---:|", *rows, "",
              "## 另读材料", "", "以下用于查异文、版本及作者观点，不计入上表。", ""]
    for name, title in [('sk','四库本提要'),*[(f'sk{i}',f'四库本三命通会卷{i}') for i in range(1,13)],
                        ('dts','滴天髓'),('w','千里命稿·格局篇'),('w2','千里命稿·强弱篇')]:
        text = (folder/(name+'.txt')).read_text(encoding="utf8")
        if len(text)<800:
            raise ValueError(name+" 补充材料异常")
        lines.append(f"- [{title}]({urls[name]})")
    import sys
    sys.path.insert(0,str(REF.parent/"scripts"))
    from month_rules import INDEX, MONTHS, lookup
    web = simplify((folder/"q.txt").read_text(encoding="utf8"))
    table=["# 十干十二月原文索引", "", "月按节气排，正月起寅。按行号跳到五书全文时，请读同节后文。次查字不代表在任何条件下都可替代首字。季度总论、限定语、合局和变例另核。", "",
           "| 日干 | 月支 | 查阅干 | 本表处理 | 库内行 | 归并字形后整行在网页中 |", "|---|---|---|---|---|---|"]
    for dm in INDEX:
        for m in MONTHS:
            n,t,hold,line=lookup(dm,m)
            found=simplify(line) in web
            table.append(f"| {dm} | {m} | {t} | {'仅索引' if hold else '条件计分'} | [{n}](qiongtong_baojian.md#L{n}) | {'是' if found else '待核'} |")
    (REF/"month_index.md").write_text("\n".join(table)+"\n",encoding="utf8")
    (REF/"source_check.md").write_text("\n".join(lines)+"\n",encoding="utf8")
    report = compare_bodies(folder, urls)
    (REF/"unmatched.md").write_text("\n".join(report)+"\n## 前两轮归并后仍未命中的文本块\n\n以下是查异用的位置线索，须返回全章核对，不能作为独立引文。\n\n"+"\n\n".join(misses)+"\n",encoding="utf8")
    print("\n".join(lines[6:14]))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("folder", type=Path)
    cli.add_argument("--fetch", action="store_true")
    args=cli.parse_args()
    if args.fetch:
        refresh(args.folder)
    audit(args.folder)
