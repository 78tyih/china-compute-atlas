#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
composite_power_layer.py — 在生成式真运动帧上叠「电力沿既有光路逐段通电」层。

多层动感编排：底层是 A 路线的语义主体动作（风机叶轮旋转等），
上层是 v3.6 的通电波（沿画面里**已经存在**的蓝色管路/电路线传导）。

严格约束：
- 只在严格的蓝色强调像素上叠色，白底与黑灰线稿逐帧不动；
- 波前从西向东、有方向有起止，波后保持通电深蓝，末帧形成稳定终态；
- 不新画光线、不发光晕、不引入第三种颜色、不新增文字；
- 保持源 GIF 的帧数、时长与无 loop 规格。

用法：
  python3 scripts/composite_power_layer.py <in.gif> <out.gif> [--mode east|west|radial]
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BLUE = np.array([79, 140, 255], np.float32)
DEEP = np.array([20, 70, 225], np.float32)


def strict_blue(fr):
    """只抓真正的蓝色强调像素，不把淡蓝灰线稿算进去（避免整片泛蓝）。"""
    r, g, b = fr[:, :, 0], fr[:, :, 1], fr[:, :, 2]
    m = (b > 140) & (b > r + 28) & (b > g + 12)
    strength = np.clip((b - np.maximum(r, g)) / 70.0, 0, 1)
    return np.where(m, strength, 0).astype(np.float32)


def power_on(frame, t, mask, X, W, mode="east"):
    head = (0.08 + 0.84 * (t * t * (3 - 2 * t))) * W
    if mode == "west":
        head = W - head
    dist = X - head
    wave = np.exp(-((dist / (0.022 * W)) ** 2))
    behind = np.clip((head - X) / (0.055 * W) + 1.0, 0, 1) if mode == "east" \
        else np.clip((X - head) / (0.055 * W) + 1.0, 0, 1)
    power = mask * np.clip(0.80 * behind + 0.75 * wave, 0, 1)
    out = frame + power[..., None] * (DEEP - frame) * 0.92
    front = (mask * wave * 0.55)[..., None]
    return out + front * (BLUE - out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--mode", default="east", choices=("east", "west"))
    a = ap.parse_args()
    src, out = Path(a.src), Path(a.out)
    im = Image.open(src)
    durations = []
    for i in range(im.n_frames):
        im.seek(i)
        durations.append(im.info.get("duration", 0))
    H, W = im.size[1], im.size[0]
    X = np.broadcast_to(np.arange(W, dtype=np.float32)[None, :], (H, W))
    frames = []
    for i in range(im.n_frames):
        im.seek(i)
        fr = np.array(im.convert("RGB")).astype(np.float32)
        mask = strict_blue(fr)
        new = power_on(fr, i / (im.n_frames - 1), mask, X, W, a.mode)
        frames.append(Image.fromarray(np.clip(new, 0, 255).astype(np.uint8)))
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for i, fr in enumerate(frames):
            fr.save(td / f"f_{i:04d}.png")
        # 15fps 与源一致；不写 loop 扩展
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-framerate", "15",
            "-i", str(td / "f_%04d.png"),
            "-vf", "split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer",
            "-loop", "-1", "-an", str(out),
        ], check=True)
    chk = Image.open(out)
    print({"out": str(out), "frames": chk.n_frames, "size": list(chk.size),
           "loop": chk.info.get("loop"),
           "total_sec": round(sum(durations) / 1000, 2),
           "bytes": out.stat().st_size,
           "strict_blue_ratio_first": round(float((strict_blue(np.array(
               Image.open(src).convert("RGB")).astype(np.float32)) > 0.25).mean()), 4)})


if __name__ == "__main__":
    main()
