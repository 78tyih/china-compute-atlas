#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_motion.py — recipe 驱动的代码动效：一张图一个独立引擎，不再共用扫描线模板。

v3.6 变更（对照 v3.5 的"全都是一样的线条"）：
- 10 张概念图对应 10 个独立 engine（motion_engines.py），各自有不同几何主运动与时序；
- recipe 元数据集中在 charts/motion/motion-recipes.json（含画面实况/固定结构/期望动作/params）；
- manifest.json 每条带 recipe + engine，指定用哪个引擎；
- 静态 PNG 黑灰线稿不变，变化只落在既有蓝像素与白底上的蓝色移动部件；
- 6 秒 / 90 帧 / 15fps / 单次播放不循环（GIF 不写 loop 扩展）。

用法：
  python3 scripts/make_motion.py --batch charts/motion/manifest.json
  python3 scripts/make_motion.py --batch charts/motion/manifest.json --only 01,05,06
  python3 scripts/make_motion.py <src.png> <out.gif> --recipe arc-relay
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion_engines import Ctx, ENGINES  # noqa: E402

RECIPES_PATH = ROOT / "charts/motion/motion-recipes.json"


def blue_mask(arr):
    """提取蓝色像素强度：只取 b 明显大于 r/g 且不太暗的像素。"""
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    m = (b > 110) & (b > r + 22) & (b > g + 8)
    strength = np.clip((b - np.maximum(r, g)) / 55.0, 0, 1)
    return np.where(m, strength, 0).astype(np.float32)


def build_ctx(im, width):
    h = round(width * im.height / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    arr = np.array(im).astype(np.float32)
    mask = blue_mask(arr)
    H, W = mask.shape
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    white = (arr.min(axis=2) > 225).astype(np.float32)
    allow = np.clip(mask + white * 0.85, 0, 1).astype(np.float32)
    return Ctx(arr=arr, mask=mask, allow=allow, X=X, Y=Y, H=H, W=W)


def encode_gif(frames, out, fps):
    """逐帧落盘 + ffmpeg 双遍调色板编码：精确 fps、无 loop 扩展、体积可控。"""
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


def verify(out):
    im = Image.open(out)
    durations = []
    for i in range(im.n_frames):
        im.seek(i)
        durations.append(im.info.get("duration", 0))
    return {"frames": im.n_frames, "size": list(im.size),
            "loop": im.info.get("loop", None),
            "total_sec": round(sum(durations) / 1000, 2)}


def make_motion(src, out, recipe, width=960, fps=15, sec=6.0):
    engine_name = recipe["engine"]
    if engine_name not in ENGINES:
        raise ValueError(f"未知 engine: {engine_name}；可用: {sorted(ENGINES)}")
    ctx = build_ctx(Image.open(src).convert("RGB"), width)
    if float((ctx.mask > 0.25).sum()) < 100:
        raise ValueError(f"{src}: 蓝色像素过少，recipe 无法生效")
    fn = ENGINES[engine_name]
    params = recipe.get("params", {})
    n_frames = int(fps * sec)
    frames = []
    for i in range(n_frames):
        t = i / (n_frames - 1)
        frame = fn(ctx, t, params)
        frames.append(Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8)))
    encode_gif(frames, out, fps)
    return {"out": str(out), "recipe": recipe["recipe"], "engine": engine_name,
            "frames": n_frames, "size": [ctx.W, ctx.H], "bytes": out.stat().st_size}


def load_recipes():
    return {r["recipe"]: r for r in json.loads(RECIPES_PATH.read_text(encoding="utf-8"))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--recipe", help="单文件模式指定 recipe 名")
    ap.add_argument("--batch", help="清单路径（每条需含 src/out/recipe）")
    ap.add_argument("--only", help="只生成这些 id，逗号分隔（小样用）")
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--sec", type=float, default=6.0)
    a = ap.parse_args()

    recipes = load_recipes()
    if a.batch:
        manifest = json.loads((ROOT / a.batch).read_text(encoding="utf-8"))
        only = set(a.only.split(",")) if a.only else None
        for item in manifest:
            if only and item.get("id") not in only:
                continue
            r = recipes.get(item.get("recipe"))
            if not r:
                raise SystemExit(f"recipe 缺失: {item.get('recipe')}")
            # manifest 与 recipe 表必须一致，避免"改了一边忘另一边"
            if r["engine"] != item.get("engine") or r["src"] != item["src"]:
                raise SystemExit(f"清单与 recipe 表不一致: {item['id']}")
            info = make_motion(ROOT / item["src"], ROOT / item["out"], r,
                               a.width, a.fps, a.sec)
            print(json.dumps({"id": item["id"], **info, **verify(ROOT / item["out"])},
                             ensure_ascii=False))
        return

    if not a.src or not a.out or not a.recipe:
        ap.error("单文件模式需要 src / out / --recipe，或使用 --batch")
    r = recipes.get(a.recipe)
    if not r:
        raise SystemExit(f"未知 recipe: {a.recipe}")
    info = make_motion(Path(a.src), Path(a.out), r, a.width, a.fps, a.sec)
    print(json.dumps({**info, **verify(Path(a.out))}, ensure_ascii=False))


if __name__ == "__main__":
    main()
