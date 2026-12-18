#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
video_to_gif.py — 图生视频 MP4 → 项目统一规格 GIF（720×405 / 15fps / 91 帧 / 6.07s / 无 loop）。

ffmpeg 双遍调色板；用 Pillow 逐帧读 duration 求和校验（首帧 duration 不能代表总时长）。
新模型可能给 1344×768 / 24fps / 6.58s，此处统一降采样到项目规格，避免资产规格漂移。

用法：
  python3 scripts/video_to_gif.py charts/motion/semantic/05冷却柜叶轮.mp4 \
    --out charts/motion/semantic/05-冷却柜叶轮.gif
  python3 scripts/video_to_gif.py --batch charts/motion/semantic/tasks-storyboard.json
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS, FRAMES = 720, 405, 15, 91
SECONDS = FRAMES / FPS


def convert(mp4, out):
    mp4, out = Path(mp4), Path(out)
    if not mp4.is_absolute():
        mp4 = ROOT / mp4
    if not out.is_absolute():
        out = ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        pal = td / "palette.png"
        vf = f"fps={FPS},scale={W}:{H}:flags=lanczos,palettegen=stats_mode=diff"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-t", str(SECONDS), "-i", str(mp4),
                        "-vf", vf, str(pal)], check=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-t", str(SECONDS), "-i", str(mp4),
                        "-i", str(pal), "-lavfi",
                        f"fps={FPS},scale={W}:{H}:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer",
                        "-frames:v", str(FRAMES), "-loop", "-1", str(out)], check=True)
    return verify(out)


def verify(p):
    im = Image.open(p)
    ds = []
    for i in range(im.n_frames):
        im.seek(i)
        ds.append(im.info.get("duration", 0))
    r = {"file": str(Path(p).relative_to(ROOT)), "frames": im.n_frames,
         "size": list(im.size), "loop": im.info.get("loop"),
         "total_sec": round(sum(ds) / 1000, 3), "bytes": Path(p).stat().st_size}
    r["ok"] = (im.n_frames == FRAMES and list(im.size) == [W, H]
               and im.info.get("loop") is None and abs(r["total_sec"] - SECONDS) < 0.1)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mp4", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--batch", help="JSON 数组，每项含 mp4 与 out")
    ap.add_argument("--report", default="charts/motion/semantic/主体层规格.json")
    a = ap.parse_args()
    jobs = []
    if a.batch:
        for x in json.loads((ROOT / a.batch).read_text(encoding="utf-8")):
            jobs.append((x["mp4"], x["out"]))
    elif a.mp4 and a.out:
        jobs.append((a.mp4, a.out))
    else:
        raise SystemExit("需要 mp4 + --out，或 --batch")
    res = [convert(m, o) for m, o in jobs]
    for r in res:
        print(json.dumps(r, ensure_ascii=False))
    rp = ROOT / a.report
    rp.write_text(json.dumps({"spec": {"width": W, "height": H, "fps": FPS,
                                       "frames": FRAMES, "seconds": round(SECONDS, 3)},
                              "items": res, "all_ok": all(r["ok"] for r in res)},
                             ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("归档:", a.report)
    if not all(r["ok"] for r in res):
        raise SystemExit("GIF 规格验收未通过")


if __name__ == "__main__":
    main()
