#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_semantic.py — 生成式真运动小样的机器验收（editorial-comic-motion 第一层 + 语义附加检查）。

检查项：
- 规格：帧数 90±2、尺寸 720×405、总时长 6.0±0.25s、无 loop 扩展、无黑帧
- 动作：累积幅度 cumulative_mean、瞬时峰值 max_frame_diff、首尾差 first_last_ratio
- 背景：白底像素占比逐帧变化幅度（背景变色/黑底检测）
- 强调色：网格化「新增蓝块增益」max_blue_blob_gain（扩散检测）。
  注：初版把「整图蓝色占比波动 <0.03」当硬阈值，实测 03/07 分别为 0.118/0.035 判失败，
  但目视并无大片亮块——源图本身就是淡蓝灰调（蓝像素占比 20%–64%），生成式重绘的轻微
  色温波动会把它顶穿。这是指标选错，不是动效不行。改为只看「某一网格是否突然变成大片蓝」，
  整图波动 blue_swing_ref / white_swing_ref 保留为参考值并列展示，不作阈值。
- 动作区：指定矩形内的首尾差占比，证明变化落在动作部件上而非全图重绘
- 静态参照：画面角落参照区的逐帧差，量化非动作区漂移

用法：
  python3 scripts/verify_semantic.py charts/motion/semantic/tasks.json --out charts/motion/semantic/验收报告.json
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def box(arr, b):
    x0, y0, x1, y1 = b
    H, W = arr.shape[:2]
    return arr[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]


def blue_ratio(fr):
    r, g, b = fr[:, :, 0], fr[:, :, 1], fr[:, :, 2]
    return float(((b > 110) & (b > r + 22) & (b > g + 8)).mean())


def white_ratio(fr):
    return float((fr.min(axis=2) > 240).mean())


def blue_grid(fr, gw=24, gh=14):
    """蓝像素占比降采样到网格：用来抓『某块区域突然变成大片蓝』，而不是整图色温波动。"""
    r, g, b = fr[:, :, 0], fr[:, :, 1], fr[:, :, 2]
    m = ((b > 110) & (b > r + 22) & (b > g + 8)).astype(np.float32)
    im = Image.fromarray((m * 255).astype(np.uint8)).resize((gw, gh), Image.BOX)
    return np.array(im, dtype=np.float32) / 255.0


def verify(path, spec):
    im = Image.open(path)
    frames, durations = [], []
    for i in range(im.n_frames):
        im.seek(i)
        durations.append(im.info.get("duration", 0))
        frames.append(np.array(im.convert("RGB")).astype(np.int16))
    first = frames[0]
    diffs = [float(np.abs(frames[i] - frames[i - 1]).mean()) for i in range(1, len(frames))]
    cum = [float(np.abs(f - first).mean()) for f in frames[1:]]
    blues = [blue_ratio(f.astype(np.uint8)) for f in frames]
    whites = [white_ratio(f.astype(np.uint8)) for f in frames]
    lums = [float(f.astype(np.uint8).mean()) for f in frames]
    grids = [blue_grid(f.astype(np.uint8)) for f in frames]
    # 与首帧比，任一网格里新增蓝占比的最大值；大面积亮块会让它接近 1
    max_blue_blob_gain = float(np.max([np.max(g - grids[0]) for g in grids]))
    fl = np.abs(first - frames[-1]).max(axis=2)

    action = spec.get("action_box")
    static = spec.get("static_box", [0.0, 0.0, 0.08, 0.12])
    action_fl = float((box(fl, action) > 12).mean()) if action else None
    static_drift = float(np.mean([np.abs(box(f, static) - box(first, static)).mean()
                                  for f in frames]))

    return {
        "id": spec["id"], "file": str(Path(path).relative_to(ROOT)),
        "frames": im.n_frames, "size": list(im.size),
        "loop": im.info.get("loop"), "total_sec": round(sum(durations) / 1000, 2),
        "mean_frame_diff": round(float(np.mean(diffs)), 3),
        "max_frame_diff": round(float(np.max(diffs)), 3),
        "cumulative_mean": round(float(np.mean(cum)), 3),
        "first_last_ratio": round(float((fl > 12).mean()), 4),
        "blue_ratio_range": [round(min(blues), 4), round(max(blues), 4)],
        "blue_swing_ref": round(max(blues) - min(blues), 4),
        "max_blue_blob_gain": round(max_blue_blob_gain, 4),
        "white_ratio_range": [round(min(whites), 3), round(max(whites), 3)],
        "white_swing_ref": round(max(whites) - min(whites), 3),
        "min_frame_luma": round(min(lums), 1),
        "action_first_last_ratio": round(action_fl, 4) if action_fl is not None else None,
        "static_ref_drift": round(static_drift, 3),
        "bytes": Path(path).stat().st_size,
        "ok": (abs(im.n_frames - 90) <= 2
               and abs(sum(durations) / 1000 - 6.0) <= 0.25
               and list(im.size) == [720, 405]
               and im.info.get("loop") is None
               and min(lums) > 120
               and np.mean(cum) >= 0.8
               and max_blue_blob_gain < 0.60
               and min(whites) > 0.45),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--out")
    a = ap.parse_args()
    items = json.loads((ROOT / a.manifest).read_text(encoding="utf-8"))
    specs = {
        "01": {"action_box": [0.02, 0.14, 0.34, 0.62]},
        "03": {"action_box": [0.45, 0.25, 0.80, 0.70]},
        "07": {"action_box": [0.32, 0.02, 0.62, 0.30]},
    }
    res = []
    for it in items:
        p = ROOT / "charts/motion/semantic" / it["mp4"].replace(".mp4", ".gif")
        if not p.exists():
            raise SystemExit(f"缺 GIF: {p}")
        res.append(verify(p, {"id": it["id"], **specs.get(it["id"], {})}))
    for r in res:
        print(json.dumps(r, ensure_ascii=False))
    ok = all(r["ok"] for r in res)
    print(json.dumps({"count": len(res), "all_machine_ok": ok}, ensure_ascii=False))
    if a.out:
        (ROOT / a.out).write_text(json.dumps({"items": res, "all_machine_ok": ok},
                                            ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("归档:", a.out)
    if not ok:
        raise SystemExit("机器验收未全通过")


if __name__ == "__main__":
    main()
