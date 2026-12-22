"""从评分标准 Markdown 生成可离线打印的评分页。依赖 Python Markdown。"""
from pathlib import Path
import re

from markdown import markdown

BASE=Path(__file__).resolve().parents[1]/".claude/skills/bazi-ziwei-report"
TEXT=(BASE/"references/scoring.md").read_text(encoding="utf8")
# 用标题或表头定位分页，避免修改正文时必须同步行号。
PAGES=[
    ("# 八字原局","如何读分"),("## 二、原局","五项正分"),("### 配合、","配合与承载"),
    ("### 选择主路","取格与生克"),("### 调候与","调候查表"),("### 成败、","成败与层次"),
    ("### 专格的","专格计分"),("## 三、瑕疵","格局扣分"),("| B3 / B4","其他损伤"),
    ("## 四、大运","排运与分值"),("### 运干与","运干喜忌"),("### 运支与","运支与结构"),
    ("| Y6 刑害","会局与救应"),("### 当步成败","成败变化"),("### 化气复核","化气与边界"),
    ("## 六、版本","版本校核")]
BOOKS=dict(ziping_zhenquan="z",ditiansui_chanwei="d",qiongtong_baojian="q",
           sanming_tonghui="s",yuanhai_ziping="y")
DOCS=dict(review="review",source_check="check",month_index="months",unmatched="unmatched")
def link(m):
    key,line=m[1],m[2]
    path="/book/"+BOOKS[key]+"#L"+line if line else "/"+DOCS[key]
    src=key+".md"+("#L"+line if line else "")
    return f'href="{path}" data-source="{src}"'

def build():
    cuts=[TEXT.index(k) for k,_ in PAGES]+[len(TEXT)]
    assert cuts==sorted(cuts)
    pages=[]
    for i,(_,name) in enumerate(PAGES):
        chunk=TEXT[cuts[i]:cuts[i+1]]
        if i==8:
            chunk="### 其他损伤与扣分减免\n\n| 规则 | 触发条件 | 原扣上限 | 另查救应 |\n|---|---|---|---|\n"+chunk
        if i==12:
            chunk="### 刑害、会局与缓冲\n\n| 规则 | 条件 | 分值与原文 |\n|---|---|---|\n"+chunk
        html=markdown(chunk,extensions=["tables"])
        html=re.sub(r'href="([a-z_]+)\.md(?:#L([0-9]+))?"',link,html)
        pages.append(f'<section id="p{i+1}"><header>八字评分　/　V3.1 <span>{name}</span></header><article>{html}</article><footer>传统命理规则研究　·　分值由项目设定<span>{i+1:02d}　/　{len(PAGES)}</span></footer></section>')
    nav="".join(f'<a href="#p{i+1}">{i+1:02d}　{label}</a>' for i,(_,label) in enumerate(PAGES))
    template=(Path(__file__).with_name("rules_template.html")).read_text(encoding="utf8")
    (BASE/"scripts/scoring.html").write_text(template.replace("<!--NAV-->",nav).replace("<!--BODY-->","\n".join(pages)),encoding="utf8")

if __name__=="__main__":
    build()
