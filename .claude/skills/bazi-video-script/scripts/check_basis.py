#!/usr/bin/env python3
"""核对讲解稿 / 视频解盘稿末尾的"依据（内部，不念）"表。

用法：python3 check_basis.py <稿件.md>
  - 表格里写着 文件:行号 的那一格，它左边一格就是古籍原文（逐字照录）；位置写 "—" 的行（推导、藏干常识）跳过。
  - 原文中间用省略号隔开的，分段各自核对；末尾括号里的说明不算原文。
  - 逐字核对原文是否真在原文库里，行号是否对得上（允许差 2 行，原文可能跨行）。
  - 顺便查正文里有没有不该出现的凶断词。
退出码：有错误时为 1。
"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify import FORBID, REF, locate, norm  # noqa: E402


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    text = open(sys.argv[1], encoding="utf-8").read()
    raw = {os.path.basename(f): open(f, encoding="utf-8").read().splitlines() for f in glob.glob(os.path.join(REF, "*.md"))}
    m = re.search(r"^## 依据.*?$(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        sys.exit("找不到 \"## 依据\" 一节")
    err, ok = [], 0
    for line in m.group(1).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        idx = next((i for i, c in enumerate(cells) if re.match(r"^[\w.]+\.md:\d+$", c)), None)
        if not idx:
            continue
        pos = cells[idx]
        quote = re.sub(r"（[^（）]*）$", "", cells[idx - 1])          # 去掉末尾的说明，如（原文逗号为﹐）
        for part in [q for q in re.split(r"……|…", quote) if q.strip()]:   # 省略号分开的几段各自核对
            f0 = pos.split(":")[0]
            found = (locate(part, {f0: raw[f0]}) if f0 in raw else None) or locate(part, raw)   # 先在写明的那本书里找
            if not found:
                err.append(f"原文找不到：{part[:30]}（写的是 {pos}）")
                continue
            f1, l1 = pos.split(":"); f2, l2 = found.split(":")
            if f1 != f2 or abs(int(l1) - int(l2)) > 2:
                err.append(f"位置不对：{part[:20]}… 写 {pos}，实际 {found}")
            else:
                ok += 1
    body = text[:m.start()]
    for w in FORBID:
        if w in norm(body):
            err.append(f"正文出现凶断词：{w}")
    for e in err:
        print("错误：" + e)
    print(f"核对通过 {ok} 条，错误 {len(err)} 条")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
