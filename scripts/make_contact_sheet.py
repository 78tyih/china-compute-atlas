#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_contact_sheet.py — 把每个 GIF 的首/中/尾三帧拼成一张联系表，供人工验收。

行高按该 GIF 的真实宽高比计算，避免把宽幅图表压扁。

用法：
  python3 scripts/make_contact_sheet.py charts/motion/manifest.json
  python3 scripts/make_contact_sheet.py charts/motion/chart-manifest.json --no-workflow --out charts/motion/chart-contact-sheet.png
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
CELL_W = 320


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--out", default="charts/motion/contact-sheet.png")
    ap.add_argument("--cell-width", type=int, default=CELL_W)
    ap.add_argument("--no-workflow", action="store_true")
    a = ap.parse_args()

    manifest = json.loads((ROOT / a.manifest).read_text(encoding="utf-8"))
    items = list(manifest)
    if not a.no_workflow:
        items.append({"id": "WF", "out": "charts/motion/流程与提示词.gif"})

    rows = []
    for item in items:
        path = ROOT / item["out"]
        if not path.exists():
            continue
        im = Image.open(path)
        cell_h = max(24, round(a.cell_width * im.height / im.width))
        picks = [0, im.n_frames // 2, im.n_frames - 1]
        frames = []
        for n in picks:
            im.seek(n)
            frames.append(im.convert("RGB").resize((a.cell_width, cell_h), Image.LANCZOS))
        rows.append((str(item.get("id", "")), cell_h, frames))

    height = sum(r[1] for r in rows)
    sheet = Image.new("RGB", (a.cell_width * 3, height), "white")
    draw = ImageDraw.Draw(sheet)
    y = 0
    for label, cell_h, frames in rows:
        for col, fr in enumerate(frames):
            sheet.paste(fr, (col * a.cell_width, y))
        draw.text((6, y + 5), label, fill=(200, 40, 40))
        y += cell_h

    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"已生成 {out.relative_to(ROOT)}：{sheet.size[0]}x{sheet.size[1]}，{len(rows)} 行")


if __name__ == "__main__":
    main()
