#!/usr/bin/env python3
"""按字数重算口播稿时间码，并估算总时长。

用法：python3 retime.py <稿件.md> [--write]
规则：口播语速 4.7 字/秒（约 280 字/分，快节奏）；每处【上屏：「…」】加 1 秒；
      写了"停 N 秒"的画面加 N 秒。不加 --write 只打印估算。
"""
import re, sys

RATE = 4.7


def line_seconds(text):
    spoken = re.sub(r"【[^】]*】", "", text)
    n = len(re.findall(r"[一-鿿]", spoken))
    extra = len(re.findall(r"上屏：「", text))
    extra += sum(int(x) for x in re.findall(r"停\s*(\d+)\s*秒", text))
    return n / RATE + extra


def retime(text):
    out, t, in_body = [], 0.0, False
    for line in text.split("\n"):
        if line.startswith("## "):
            in_body = line.startswith("## 口播稿")
        m = re.match(r"^\[\d+:\d\d\]\s*(.*)$", line) if in_body else None
        if m:
            s = int(round(t))
            out.append(f"[{s // 60}:{s % 60:02d}] {m.group(1)}")
            t += line_seconds(m.group(1))
        else:
            out.append(line)
    return "\n".join(out), t


if __name__ == "__main__":
    p = sys.argv[1]
    new, total = retime(open(p, encoding="utf-8").read())
    print(f"估算总时长：{int(total) // 60} 分 {int(total) % 60:02d} 秒")
    if "--write" in sys.argv:
        open(p, "w", encoding="utf-8").write(new)
        print("时间码已更新")
