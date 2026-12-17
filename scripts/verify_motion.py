#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_motion.py — 验收代码驱动 GIF：帧数、时长、循环扩展、帧间差异。

用法：
  python3 scripts/verify_motion.py charts/motion/manifest.json
  python3 scripts/verify_motion.py charts/motion/manifest.json --fps 15 --sec 6
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def verify_one(path, fps, sec):
    im = Image.open(path)
    durations = []
    for i in range(im.n_frames):
        im.seek(i)
        durations.append(im.info.get("duration", 0))
    total = sum(durations) / 1000

    im.seek(0)
    first = np.array(im.convert("RGB")).astype(np.int16)
    im.seek(im.n_frames // 2)
    mid = np.array(im.convert("RGB")).astype(np.int16)
    diff = np.abs(first - mid).max(axis=2)

    ok = (
        im.n_frames == int(fps * sec)
        and abs(total - sec) < 0.05
        and im.info.get("loop", None) is None
        and int((diff > 10).sum()) >= 800
    )
    return {
        "file": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
        "frames": im.n_frames,
        "size": list(im.size),
        "loop": im.info.get("loop", None),
        "total_sec": round(total, 2),
        "changed_px_gt10": int((diff > 10).sum()),
        "changed_px_gt30": int((diff > 30).sum()),
        "bytes": path.stat().st_size,
        "ok": ok,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--sec", type=float, default=6.0)
    a = ap.parse_args()

    manifest_path = ROOT / a.manifest
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    results = [verify_one(ROOT / item["out"], a.fps, a.sec) for item in manifest]
    for r in results:
        print(json.dumps(r, ensure_ascii=False))
    failed = [r["file"] for r in results if not r["ok"]]
    if failed:
        raise SystemExit(f"验收失败：{len(failed)} 个文件 -> {failed}")
    print(f"验收通过：{len(results)}/{len(results)}")


if __name__ == "__main__":
    main()
