#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_chart_motion.py — 把已渲染的图表 PNG 做成 6 秒单次不循环的「揭示/通电」GIF。

动效：白纸从左侧逐列绘出原图，头部带一条细蓝扫描线；最后一帧去掉扫描线并定格完整图表。
不新增文字、不新增物件、不移动已有元素；蓝色沿用报告强调色 #4F8CFF。

用法：
  python3 scripts/make_chart_motion.py charts/chart-stills/chart-04.png /tmp/chart-04.gif
  python3 scripts/make_chart_motion.py --batch charts/motion/chart-manifest.json
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BLUE = np.array([79, 140, 255], dtype=np.float32)


def make_chart_motion(src, out, width=1200, fps=15, sec=6.0):
    im = Image.open(src).convert("RGB")
    h = round(width * im.height / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    arr = np.array(im).astype(np.float32)
    H, W = arr.shape[:2]
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    n_frames = int(fps * sec)

    frames = []
    for i in range(n_frames):
        t = i / (n_frames - 1)
        head = W * t
        # 12px 羽化边缘，避免硬切；已是原图像素，不产生新图形
        reveal = np.clip((head - X) / 12.0 + 1.0, 0, 1)
        frame = 255.0 + (arr - 255.0) * reveal[..., None]
        # 细蓝扫描线跟随揭示头；最后一帧收掉，形成明确终态
        if t < 0.98:
            line = np.exp(-((X - head) / 1.8) ** 2) * 0.80
            frame = frame * (1 - line[..., None]) + BLUE * line[..., None]
        frames.append(Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8)))

    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for i, fr in enumerate(frames):
            fr.save(td / f"f_{i:04d}.png")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-framerate", str(fps), "-i", str(td / "f_%04d.png"),
            "-vf", "split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer",
            "-loop", "-1", "-an", str(out),
        ], check=True)
    return {"out": str(out), "frames": n_frames, "size": [W, H], "bytes": out.stat().st_size}


def verify(out):
    im = Image.open(out)
    durations = []
    for i in range(im.n_frames):
        im.seek(i)
        durations.append(im.info.get("duration", 0))
    return {"frames": im.n_frames, "size": list(im.size),
            "loop": im.info.get("loop", None),
            "total_sec": round(sum(durations) / 1000, 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--batch")
    ap.add_argument("--width", type=int, default=1200)
    ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--sec", type=float, default=6.0)
    a = ap.parse_args()

    if a.batch:
        manifest = json.loads((ROOT / a.batch).read_text(encoding="utf-8"))
        for item in manifest:
            src = ROOT / item["src"]
            out = ROOT / item["out"]
            info = make_chart_motion(src, out, a.width, a.fps, a.sec)
            print(json.dumps({"id": item.get("id"), **info, **verify(out)}, ensure_ascii=False))
        return

    if not a.src or not a.out:
        ap.error("需要 src 与 out，或 --batch")
    info = make_chart_motion(Path(a.src), Path(a.out), a.width, a.fps, a.sec)
    print(json.dumps({**info, **verify(Path(a.out))}, ensure_ascii=False))


if __name__ == "__main__":
    main()
