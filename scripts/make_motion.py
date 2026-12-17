#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_motion.py — 代码驱动动效：让蓝色光点沿概念图的蓝色数据流跑动。

原理：静态 PNG 线稿完全不动，叠加两个明确动作：
1) 通电波：蓝色光路从左到右逐段由原蓝变为高饱和深蓝，波过后保持通电状态；
2) 移动扫描头：一条 3px 细蓝竖线全宽扫过 960px，6 秒内走完，末帧撤掉。
- 零文字 / 零漂移 / 零乱码；线稿坐标与内容完全不变
- 只用既有蓝色系（#4F8CFF 扫描头、深蓝通电态），不引入第三种颜色
- 6 秒单次不循环（GIF 不写 loop 扩展）
- 动作可见度比"只微调蓝像素亮度"高一个量级：扫描头每帧位移约 11px

用法：
  python3 scripts/make_motion.py <src.png> <out.gif> [--width 960] [--fps 15] [--sec 6]
  python3 scripts/make_motion.py --batch charts/manifest.json
"""
import sys
import json
import argparse
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def blue_mask(arr):
    """提取蓝色像素强度：只取 b 明显大于 r/g 且不太暗的像素。"""
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    m = (b > 110) & (b > r + 22) & (b > g + 8)
    strength = np.clip((b - np.maximum(r, g)) / 55.0, 0, 1)
    return np.where(m, strength, 0).astype(np.float32)


HEAD_BLUE = np.array([79, 140, 255], dtype=np.float32)  # #4F8CFF，报告既有强调色


def make_motion(src, out, width=960, fps=15, sec=6.0, target=(20, 70, 225)):
    im = Image.open(src).convert("RGB")
    h = round(width * im.height / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    arr = np.array(im).astype(np.float32)
    mask = blue_mask(arr)

    ys, xs = np.where(mask > 0.25)
    if len(xs) == 0:
        raise ValueError(f"{src}: 未找到蓝色数据流像素，无法生成动效")
    xmin, xmax = int(xs.min()), int(xs.max())

    H, W = mask.shape
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    target = np.array(target, dtype=np.float32)
    n_frames = int(fps * sec)

    frames = []
    for i in range(n_frames):
        t = i / (n_frames - 1)
        # 扫描头走满全宽，位移 W px，动作不依赖蓝色像素密度
        head = (W - 1) * t
        d = X - head
        wave = np.exp(-((d / (W * 0.055)) ** 2))
        behind = np.clip((head - X) / (W * 0.10) + 1.0, 0, 1)
        power = mask * np.clip(0.85 * behind + 0.60 * wave, 0, 1)
        power = power[..., None]
        new = arr + power * (target - arr) * 0.95
        # 移动扫描头：明确的运动主体；末帧撤掉形成静止终态
        if t < 0.98:
            line = (np.exp(-((d / 1.6) ** 2)) * 0.90)[..., None]
            new = new * (1 - line) + HEAD_BLUE * line
        frames.append(Image.fromarray(np.clip(new, 0, 255).astype(np.uint8)))

    out.parent.mkdir(parents=True, exist_ok=True)
    # 先用 Pillow 逐帧落盘，再用 ffmpeg 双遍调色板编码 GIF：
    # - 精确控制 fps（Pillow 会把 66.7ms 取整成 60ms，导致总时长偏短）
    # - -loop -1 省略循环扩展；palettegen 控制体积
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
    return {"out": str(out), "frames": n_frames, "size": [W, H],
            "span": [xmin, xmax], "bytes": out.stat().st_size}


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
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--sec", type=float, default=6.0)
    ap.add_argument("--batch")
    a = ap.parse_args()

    if a.batch:
        manifest = json.loads((ROOT / a.batch).read_text(encoding="utf-8"))
        for item in manifest:
            src = ROOT / item["src"]
            out = ROOT / item["out"]
            info = make_motion(src, out, a.width, a.fps, a.sec)
            print(json.dumps({"id": item.get("id"), **info, **verify(out)}, ensure_ascii=False))
        return

    if not a.src or not a.out:
        ap.error("需要 src 与 out，或 --batch")
    info = make_motion(Path(a.src), Path(a.out), a.width, a.fps, a.sec)
    print(json.dumps({**info, **verify(Path(a.out))}, ensure_ascii=False))


if __name__ == "__main__":
    main()
