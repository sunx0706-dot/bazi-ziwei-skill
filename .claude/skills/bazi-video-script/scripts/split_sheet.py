#!/usr/bin/env python3
"""把一张"多格姿势图"切成单张透明 PNG，并统一大小、脚底对齐。

用法：
  python3 split_sheet.py <拼图.png> --grid 2x2 --names 01,02,03,04 --out art/poses/bing
  （--grid 列x行；--names 按从左到右、从上到下的顺序；格子里没有角色的会自动跳过）
做的事：
  1. 按格子均分切开
  2. 去掉纯绿背景（#00FF00 附近）或已有的透明背景
  3. 裁到角色边缘，再放进统一画布（竖版 2:3），角色底部对齐到画布下方 10% 处，所有张大小一致
"""
import argparse, os
from PIL import Image, ImageFilter


def key_green(im):
    im = im.convert("RGBA")
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            # 绿色占优势：去掉；边缘半绿：降低透明度并去绿边
            if g > 120 and g > r * 1.35 and g > b * 1.35:
                px[x, y] = (r, g, b, 0)
            elif g > r * 1.1 and g > b * 1.1 and g > 90:
                spill = min(g, max(r, b))
                px[x, y] = (r, spill, b, int(a * 0.6))
    # 去掉孤立噪点
    alpha = im.split()[3].filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    im.putalpha(alpha)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet")
    ap.add_argument("--grid", default="2x2")
    ap.add_argument("--names", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--canvas", default="1024x1536")
    a = ap.parse_args()
    cols, rows = map(int, a.grid.lower().split("x"))
    names = a.names.split(",")
    cw, ch = map(int, a.canvas.split("x"))
    os.makedirs(a.out, exist_ok=True)
    sheet = Image.open(a.sheet).convert("RGBA")
    W, H = sheet.size
    cells = []
    for r in range(rows):
        for c in range(cols):
            box = (c * W // cols, r * H // rows, (c + 1) * W // cols, (r + 1) * H // rows)
            cells.append(sheet.crop(box))
    figs = []
    for name, cell in zip(names, cells):
        im = key_green(cell)
        bbox = im.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()
        if not bbox or (bbox[2] - bbox[0]) * (bbox[3] - bbox[1]) < cell.size[0] * cell.size[1] * 0.02:
            print(f"跳过 {name}：格子里没有角色")
            continue
        figs.append((name, im.crop(bbox)))
    if not figs:
        return
    # 统一缩放：以最高的那张为准，放到画布高度的 80%
    tallest = max(f.size[1] for _, f in figs)
    scale = ch * 0.8 / tallest
    for name, f in figs:
        f = f.resize((max(1, int(f.size[0] * scale)), max(1, int(f.size[1] * scale))), Image.LANCZOS)
        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        x = (cw - f.size[0]) // 2
        y = int(ch * 0.9) - f.size[1]
        canvas.alpha_composite(f, (x, max(0, y)))
        path = os.path.join(a.out, f"{name}.png")
        canvas.save(path)
        print(f"已存 {path}")


if __name__ == "__main__":
    main()
