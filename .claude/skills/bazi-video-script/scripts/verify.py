#!/usr/bin/env python3
"""检查一期视频稿：原文是否一字不差、口播字数、凶断词、固定开头和结尾。

用法：python3 verify.py <稿件.md> [--write-table]
稿件约定（见 SKILL.md）：
  - 上屏的古籍原文一律用「」括起来，只写原文，不写文件名
  - --write-table：自动查出每句原文的 文件:行号，写进 "## 出处核对（内部，不发布）"
  - 口播稿在 "## 口播稿" 一节，每行以 [m:ss] 开头，画面提示写在【】里
退出码：有错误时为 1。
"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from retime import retime  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, "..", "..", "bazi-ziwei-report", "references"))
FORBID = ["凶死", "恶死", "寿促", "夭", "愚贱", "残疾", "必死", "刑死", "贫贱", "瞽目", "不全尸", "孤贫", "盗", "娼"]
OPEN_RE = re.compile(r"^\[0:00\]\s*[甲乙丙丁戊己庚辛壬癸][木火土金水]日主，看过来看过来！")
CLOSE_KEY = "截图存好"


def norm(t):
    return re.sub(r"[\s　]", "", t)


def section(text, name):
    m = re.search(rf"^## {name}.*?$(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def locate(q, raw):
    """返回原文所在的 文件:行号（按去空白后的连续文本匹配，可跨行）。"""
    nq = norm(q)
    for f, lines in raw.items():
        buf, owner = [], []
        for i, l in enumerate(lines):
            t = norm(l)
            buf.append(t)
            owner.extend([i] * len(t))
        k = "".join(buf).find(nq)
        if k >= 0:
            return f"{f}:{owner[k] + 1}"
    return None


def write_table(path, text, found):
    rows = "".join(f"| {q} | {loc} |\n" for q, loc in found)
    table = "## 出处核对（内部，不发布）\n\n| 原文 | 文件:行号 |\n|---|---|\n" + rows
    if re.search(r"^## 出处核对", text, re.M):
        text = re.sub(r"^## 出处核对.*?(?=^## |\Z)", table + "\n", text, flags=re.S | re.M).rstrip() + "\n"
    else:
        text = text.rstrip() + "\n\n" + table
    open(path, "w", encoding="utf-8").write(text)


def in_section(text, pos, name):
    heads = [(m.start(), m.group(1)) for m in re.finditer(r"^## (.+)$", text, re.M)]
    cur = None
    for start, title in heads:
        if start <= pos:
            cur = title
    return bool(cur and cur.startswith(name))


def main():
    path = sys.argv[1]
    text = open(path, encoding="utf-8").read()
    raw = {os.path.basename(f): open(f, encoding="utf-8").read().split("\n") for f in glob.glob(os.path.join(REF, "*.md"))}
    err, warn = [], []

    # 1. 原文核对：每句「」都要在原文库里一字不差；口播稿里不写文件名
    found = []  # (原文, 文件:行号)
    for m in re.finditer(r"「([^」]+)」", text):
        q = m.group(1)
        if in_section(text, m.start(), "出处核对"):
            continue
        loc = locate(q, raw)
        if not loc:
            err.append(f"原文库里找不到：「{q}」")
        elif (q, loc) not in found:
            found.append((q, loc))
    if re.search(r"\w+\.md:\d+", section(text, "口播稿")):
        err.append("口播稿里出现了文件名和行号。上屏只写「原文」，位置由 --write-table 写进'出处核对'")

    # 1b. 置顶评论：给观众看的出处，用书名，不用文件名
    pin = section(text, "置顶评论")
    if pin.strip():
        if re.search(r"\w+\.md:\d+", pin):
            err.append("置顶评论里出现了文件名和行号，改成《书名·篇名》，文件位置放到'出处核对（内部，不发布）'")
        if "《" not in pin:
            err.append("置顶评论里没有书名《……》")

    # 2. 口播稿
    body = section(text, "口播稿")
    if not body.strip():
        err.append("缺少 '## 口播稿' 一节")
    else:
        lines = [l for l in body.split("\n") if re.match(r"^\[\d+:\d\d\]", l.strip())]
        spoken = ""
        for l in lines:
            t = re.sub(r"^\[\d+:\d\d\]", "", l.strip())
            t = re.sub(r"【[^】]*】", "", t)
            spoken += t
        n = len(re.findall(r"[一-鿿]", spoken))
        _, sec = retime(text)
        print(f"口播字数：{n}；估算时长：{int(sec) // 60} 分 {int(sec) % 60:02d} 秒")
        if not 120 <= sec <= 180:
            err.append("估算时长不在 2–3 分钟内（按 retime.py 的语速算），请增删内容")
        if not lines or not OPEN_RE.match(lines[0].strip()):
            err.append("第一行不是固定开头：[0:00] X火日主，看过来看过来！")
        if len(lines) > 1 and "这期专门讲你" not in lines[1]:
            err.append("第二行不是固定句式：……的，这期专门讲你。")
        if not lines or CLOSE_KEY not in lines[-1]:
            err.append(f"最后一行不是固定结尾（要含'{CLOSE_KEY}'）")
        long_ = [re.sub(r"【[^】]*】", "", l) for l in lines]
        for l in long_:
            for sent in re.split(r"[。！？!?]", re.sub(r"^\s*\[\d+:\d\d\]", "", l)):
                if len(re.findall(r"[一-鿿]", sent)) > 22:
                    warn.append(f"句子偏长（>22 字）：{sent.strip()[:30]}…")
        spoken_only = re.sub(r"「[^」]*」", "", spoken)
        for w in FORBID:
            if w in spoken_only:
                err.append(f"口播里出现凶断词：{w}")
        for l in lines:
            for q in re.findall(r"【[^】]*「([^」]+)」", l):
                for w in FORBID:
                    if w in q:
                        err.append(f"上屏原文含凶断词，不要上屏：「{q}」")

    if "--write-table" in sys.argv and found:
        write_table(path, text, found)
        print(f"已写入出处核对表（{len(found)} 条）")

    for w in warn:
        print("提醒：" + w)
    for e in err:
        print("错误：" + e)
    if not err:
        print("通过")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
