"""把调候数据嵌进模板，生成可直接打开或发布的单文件页面。

用法：python3 demo/tiaohou/build.py [日主拼音，默认 jia]
先跑 check_quotes.py 确认引文无误。
"""
import json
import pathlib
import sys

here = pathlib.Path(__file__).resolve().parent
ref = here.parents[1] / ".claude/skills/bazi-ziwei-report/references/tiaohou"
name = sys.argv[1] if len(sys.argv) > 1 else "jia"

data = json.loads((ref / f"{name}.json").read_text(encoding="utf-8"))
payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
html = (here / "template.html").read_text(encoding="utf-8").replace("__DATA__", payload)
out = here / f"{name}.html"
out.write_text(html, encoding="utf-8")
print(f"写出 {out.relative_to(here.parents[1])}（{len(html) // 1024} KB）")
