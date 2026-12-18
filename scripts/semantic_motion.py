#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
semantic_motion.py — 部件级语义真运动（v3.7 路线 B 小样）。

与 v3.6 的区别：不再在画面上叠加蓝色光效，而是把**原图里已有的部件**抠成
独立图层，做刚体旋转 / 平移 / 缩放，再用遮挡关系合成回去。

约束（GPT-6-astra 评审给的局部豁免）：
- 非动作区域黑灰线稿逐帧像素级不变；
- 指定动作部件允许受控刚体变换，部件自身线条不得扭曲、增删或变色；
- 每帧从原始部件重采样（不用上一帧继续变换），避免细线逐帧变软；
- 不新增物件、文字、颜色；不用发光/模糊/加色混合/拖尾；
- 6 秒 / 90 帧 / 15fps / 单次播放不循环。

用法：
  python3 scripts/semantic_motion.py --spec charts/motion/semantic/parts.json --only 01
"""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_motion import encode_gif  # noqa: E402
from motion_engines import ease  # noqa: E402


def load_base(src, width=960):
    im = Image.open(src).convert("RGB")
    h = round(width * im.height / im.width)
    return np.array(im.resize((width, h), Image.LANCZOS)).astype(np.uint8)


def inpaint_base(arr, mask, supersample=2):
    """把部件原位置恢复成有依据的背景；只在遮罩内动，其余像素完全复制原图。"""
    m = (mask.astype(np.uint8) * 255)
    k = 3 if supersample > 1 else 1
    m = cv2.dilate(m, np.ones((k + 2, k + 2), np.uint8), iterations=1)
    bgr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
    return cv2.cvtColor(cv2.inpaint(bgr, m, 3, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)


def rotate_part(arr, s, width, height):
    """亮色部件在深色底上（如白色风机叶轮在深树林前）：只旋转叶轮，不旋转塔架。"""
    cx, cy = s["hub"][0] * width, s["hub"][1] * height
    r = s["radius"] * width
    Y, X = np.mgrid[0:height, 0:width].astype(np.float32)
    R = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
    # 阈值放宽到包含抗锯齿灰边，再轻微膨胀，保证叶片实体完整不碎
    bright = arr.min(axis=2) > int(s.get("bright_threshold", 165))
    mask = bright & (R < r) & (R > s.get("inner", 0.008) * width)
    mask = cv2.dilate(mask.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=1).astype(bool)
    if s.get("exclude_tower"):
        # 塔架是轮毂正下方的白色细竖线，旋转时不能跟着转
        mask &= ~((np.abs(X - cx) < s.get("tower_half", 0.0035) * width) & (Y > cy + 4))
    # 只保留与轮毂相连的亮像素（叶轮本身），去掉圆域里偶然穿过的雪山线/背景亮线
    n, lab, _, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    if n > 1:
        iy, ix = int(cy), int(cx)
        seed = lab[max(0, iy - 3):iy + 4, max(0, ix - 3):ix + 4]
        vals = seed[seed > 0]
        if len(vals):
            keep = int(np.bincount(vals).argmax())
            mask = lab == keep
    return mask


def rect_part(arr, s, width, height):
    """白底线稿里的一个矩形部件：取框内非白像素作为图层 alpha。"""
    x0, y0, x1, y1 = [v * (width if i % 2 == 0 else height)
                      for i, v in enumerate(s["box"])]
    Y, X = np.mgrid[0:height, 0:width]
    inside = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
    ink = arr.min(axis=2) < int(s.get("ink_threshold", 235))
    return inside & ink


def make_layer(arr, mask, supersample=2, solid=None):
    """RGBA 图层：只含部件像素；solid 用纯色重填，避免深色底混进旋转插值。"""
    a = (mask.astype(np.float32) * 255)
    a = cv2.GaussianBlur(a, (3, 3), 0.35 if supersample > 1 else 0.6)
    rgb = (np.ones_like(arr) * np.array(solid, np.uint8)) if solid else arr
    rgba = np.dstack([rgb, np.clip(a, 0, 255).astype(np.uint8)])
    return Image.fromarray(rgba, "RGBA")


def render(src, out, s, fps=15, sec=6.0, width=960, ss=2):
    work = width * ss
    arr = load_base(src, work)
    H, W = arr.shape[:2]
    mask = (rotate_part(arr, s, W, H) if s["action"] == "rotate"
            else rect_part(arr, s, W, H))
    if mask.sum() < 50 * ss * ss:
        raise ValueError(f"{s['id']}: 部件遮罩像素过少({mask.sum()})，请核对 hub/box 坐标")
    # 底板用更大的遮罩做 inpaint，覆盖原部件的抗锯齿边，避免旋转后留残影
    base = Image.fromarray(inpaint_base(
        arr, cv2.dilate(mask.astype(np.uint8), np.ones((5, 5), np.uint8), 1).astype(bool),
        ss)).convert("RGBA")
    layer = make_layer(arr, mask, ss, solid=s.get("solid"))
    cx, cy = s.get("pivot", s.get("hub", [0.5, 0.5]))
    cx, cy = cx * W, cy * H
    ang = float(s.get("angle", 200))
    dx, dy = [v * (W if i == 0 else H) for i, v in enumerate(s.get("shift", [0, 0]))]
    scale_to = float(s.get("scale", 1.0))
    n = int(fps * sec)
    frames = []
    for i in range(n):
        u = ease(i / (n - 1))
        part = layer
        if ang:
            part = part.rotate(ang * u, resample=Image.BILINEAR, center=(cx, cy), expand=False)
        if dx or dy or scale_to != 1.0:
            sc = 1 + (scale_to - 1) * u
            part = part.resize((max(1, round(W * sc)), max(1, round(H * sc))), Image.BILINEAR) \
                if sc != 1.0 else part
            can = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ox = round(dx * u - (part.width - W) / 2)
            oy = round(dy * u - (part.height - H) / 2)
            can.alpha_composite(part, (ox, oy))
            part = can
        frame = base.copy()
        frame.alpha_composite(part)
        fr = frame.convert("RGB")
        if ss > 1:
            src_im = Image.open(src)
            fr = fr.resize((width, round(width * src_im.height / src_im.width)), Image.LANCZOS)
        frames.append(fr)
    encode_gif(frames, out, fps)
    return {"id": s["id"], "action": s["action"], "part_px": int(mask.sum()),
            "supersample": ss, "size": frames[0].size, "frames": n,
            "bytes": out.stat().st_size}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--only")
    a = ap.parse_args()
    spec = json.loads((ROOT / a.spec).read_text(encoding="utf-8"))
    only = set(a.only.split(",")) if a.only else None
    for s in spec:
        if only and s["id"] not in only:
            continue
        out = ROOT / s["out"]
        info = render(ROOT / s["src"], out, s)
        print(json.dumps(info, ensure_ascii=False))


if __name__ == "__main__":
    main()
