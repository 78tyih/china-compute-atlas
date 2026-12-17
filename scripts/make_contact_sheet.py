#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_contact_sheet.py — 把每个 GIF 的首/中/尾三帧拼成一张联系表，供人工验收。

用法：
  python3 scripts/make_contact_sheet.py charts/motion/manifest.json
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
CELL_W, CELL_H = 320, 183


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--out", default="charts/motion/contact-sheet.png")
    a = ap.parse_args()

    manifest = json.loads((ROOT / a.manifest).read_text(encoding="utf-8"))
    items = list(manifest) + [{"id": "WF", "out": "charts/motion/流程与提示词.gif"}]

    sheet = Image.new("RGB", (CELL_W * 3, CELL_H * len(items)), "white")
    draw = ImageDraw.Draw(sheet)
    for row, item in enumerate(items):
        path = ROOT / item["out"]
        if not path.exists():
            continue
        im = Image.open(path)
        picks = [0, im.n_frames // 2, im.n_frames - 1]
        for col, n in enumerate(picks):
            im.seek(n)
            fr = im.convert("RGB").resize((CELL_W, CELL_H), Image.LANCZOS)
            sheet.paste(fr, (col * CELL_W, row * CELL_H))
        draw.text((6, row * CELL_H + 5), str(item.get("id", "")), fill=(200, 40, 40))

    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"已生成 {out.relative_to(ROOT)}：{sheet.size[0]}x{sheet.size[1]}")


if __name__ == "__main__":
    main()
