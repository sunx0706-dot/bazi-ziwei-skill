#!/usr/bin/env python3
"""检查一期视频稿：原文是否一字不差、口播字数、凶断词、固定开头和结尾。

用法：python3 verify.py <稿件.md>
稿件约定（见 SKILL.md）：
  - 上屏的古籍原文一律用「」括起来，并在「」后写出处，如 「壬甲两透，科甲定宜」（qiongtong_baojian.md:399）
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
    corpus = {os.path.basename(f): norm(open(f, encoding="utf-8").read()) for f in glob.glob(os.path.join(REF, "*.md"))}
    raw = {os.path.basename(f): open(f, encoding="utf-8").read().split("\n") for f in glob.glob(os.path.join(REF, "*.md"))}
    err, warn = [], []

    # 1. 原文核对
    for m in re.finditer(r"「([^」]+)」(?:（([\w_]+\.md):(\d+)）)?", text):
        q, f, ln = m.group(1), m.group(2), m.group(3)
        nq = norm(q)
        hit = [k for k, v in corpus.items() if nq in v]
        if not hit:
            err.append(f"原文库里找不到：「{q}」")
            continue
        if f:
            if f not in hit:
                err.append(f"「{q}」不在 {f}，实际在 {hit}")
            else:
                lines = raw[f]
                i = int(ln) - 1
                window = norm("".join(lines[max(0, i - 2): i + 6]))
                if nq not in window:
                    warn.append(f"「{q}」在 {f} 里有，但不在第 {ln} 行附近，请核对行号")
        elif in_section(text, m.start(), "口播稿"):
            warn.append(f"「{q}」没写出处（口播稿里的上屏原文要写 文件:行号）")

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

    for w in warn:
        print("提醒：" + w)
    for e in err:
        print("错误：" + e)
    if not err:
        print("通过")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
