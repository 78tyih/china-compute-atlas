#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_workflow_gif.py — 把“概念生图 → 代码动效”的流程与提示词画成一张 editorial 图，
再用 make_motion.py 把蓝色箭头做成 6 秒单次动效。

输出：
  charts/流程与提示词.png
  charts/motion/流程与提示词.gif
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H = 1800, 1000
BLUE = (79, 140, 255)
DEEP_BLUE = (40, 100, 220)
INK = (24, 28, 34)
SUB = (92, 100, 112)
GRID = (214, 220, 228)

FONT_BOLD = "/System/Library/Fonts/STHeiti Medium.ttc"
FONT_LIGHT = "/System/Library/Fonts/STHeiti Light.ttc"


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_LIGHT, size)


def arrow(draw, x1, y, x2, color=BLUE, width=4):
    draw.line([(x1, y), (x2 - 12, y)], fill=color, width=width)
    draw.polygon([(x2, y), (x2 - 14, y - 7), (x2 - 14, y + 7)], fill=color)


def main():
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)

    d.text((70, 52), "概念视觉 → 代码动效 · 工作流", font=font(38, True), fill=INK)
    d.text((72, 108), "CONCEPT ART → CODE-DRIVEN MOTION · 6s single-play, white editorial style",
           font=font(19), fill=SUB)
    d.line([(70, 150), (W - 70, 150)], fill=GRID, width=2)

    steps = [
        ("01", "选题", "DEFINE", "从研究缺口挑主题"),
        ("02", "提示词", "PROMPT", "白底 / 线稿 / 单蓝"),
        ("03", "生成", "IMAGEGEN", "16:9 概念信息艺术"),
        ("04", "验收", "VISUAL QA", "无文字 / 无漂移"),
        ("05", "动效", "MOTION", "蓝流光 + 持久尾迹"),
        ("06", "验收", "VERIFY", "90帧 / 6秒 / 无循环"),
    ]
    margin, gap = 70, 24
    bw = (W - 2 * margin - 5 * gap) // 6
    by, bh = 190, 160
    for i, (num, zh, en, desc) in enumerate(steps):
        x = margin + i * (bw + gap)
        d.rounded_rectangle([x, by, x + bw, by + bh], radius=14, outline=GRID, width=2)
        d.ellipse([x + 18, by + 18, x + 58, by + 58], outline=BLUE, width=3)
        d.text((x + 28, by + 26), num, font=font(15, True), fill=BLUE)
        d.text((x + 18, by + 72), zh, font=font(24, True), fill=INK)
        d.text((x + 18, by + 106), en, font=font(14), fill=SUB)
        d.text((x + 18, by + 130), desc, font=font(15), fill=SUB)
        if i < len(steps) - 1:
            arrow(d, x + bw + 5, by + bh // 2, x + bw + gap - 5)

    d.text((70, 408), "提示词骨架 / PROMPT TOKENS", font=font(24, True), fill=INK)
    tokens = [
        "纯白背景 · 零装饰底纹",
        "黑灰精细线稿 · flat design",
        "单一强调色 #4F8CFF",
        "16:9 · 高信息密度 · 克制留白",
        "图内零文字 / no readable text",
        "禁渐变 · 禁霓虹 · 禁玻璃拟态",
    ]
    tw, th, tgap = 540, 62, 30
    for i, t in enumerate(tokens):
        col, row = i % 3, i // 3
        x = 70 + col * (tw + tgap)
        y = 460 + row * (th + 20)
        d.rounded_rectangle([x, y, x + tw, y + th], radius=10, outline=GRID, width=2)
        d.ellipse([x + 16, y + 25, x + 26, y + 35], fill=BLUE)
        d.text((x + 40, y + 18), t, font=font(18), fill=INK)

    d.text((70, 650), "动效参数 / MOTION SPECS", font=font(24, True), fill=INK)
    specs = [
        ("90 帧", "15 fps · 6.0 秒"),
        ("960×549", "统一输出尺寸"),
        ("仅蓝像素", "线稿与文字完全不动"),
        ("无 loop", "GIF 不写循环扩展"),
    ]
    sw, sh, sgap = 405, 118, 25
    for i, (big, small) in enumerate(specs):
        x = 70 + i * (sw + sgap)
        y = 710
        d.rounded_rectangle([x, y, x + sw, y + sh], radius=12, outline=GRID, width=2)
        d.text((x + 22, y + 20), big, font=font(27, True), fill=DEEP_BLUE)
        d.text((x + 22, y + 70), small, font=font(17), fill=SUB)

    d.text((70, 910), "概念图是生成式信息艺术，不是数据图；动效只提亮已有蓝色像素，不新增物件。",
           font=font(17), fill=SUB)
    d.line([(70, 890), (W - 70, 890)], fill=GRID, width=2)

    png = ROOT / "charts/流程与提示词.png"
    gif = ROOT / "charts/motion/流程与提示词.gif"
    im.save(png)

    subprocess.run([
        sys.executable, str(ROOT / "scripts/make_motion.py"),
        str(png), str(gif), "--width", "1200", "--fps", "15", "--sec", "6",
    ], check=True)
    print(f"已生成：{png.relative_to(ROOT)} / {gif.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
