#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
compose_storyboard_beats.py — 按 storyboard.json 的 beat 编排，把「生成式主体层」与
「代码驱动电力/次级层」合成为一条 6 秒单次 GIF，并输出成片层的分镜验收指标。

对应 Kimi Round 3 / Q2 路线 B，Q3 的可机器判定项：
- immutable base：非运动区不触碰；只在既有蓝色像素上改通电状态，不新增路径像素
- path reveal：每条 path 有起点/终点/方向/开始时间/速度，波前推进、波后保持 solid
- 次级层：开始时间绑定主事件到达（city 只在 bottom 尾段之后触发）
- 终态冻结：freeze_at 之后所有层逐帧不变
- 验收：planned ROI 参与率、beat onset 顺序、波前单调、off_path_growth、末段稳定性，
  并与「单层通电波」对比累积幅度，验证分镜编排是否真的提升整幅动感

用法：
  python3 scripts/compose_storyboard_beats.py --image 01
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SEM = ROOT / "charts/motion/semantic"
BLUE = np.array([79, 140, 255], np.float32)
DEEP = np.array([20, 70, 225], np.float32)
FPS = 15


def mask_kind(fr, kind):
    r, g, b = fr[:, :, 0], fr[:, :, 1], fr[:, :, 2]
    if kind == "strict_blue":
        m = (b > 140) & (b > r + 28) & (b > g + 12)
        return np.where(m, np.clip((b - np.maximum(r, g)) / 70.0, 0, 1), 0).astype(np.float32)
    if kind == "blue_ish":
        # 淡蓝电路线：只抓已经偏蓝的像素，不把白底/黑灰线稿算进来
        m = (b > 120) & (b > r + 10) & (b > g + 3)
        # 0.65 → 0.90：首轮小样底部电路线的代码层逐帧差 0.110 未达有效事件阈值 0.12，
        # 不是放宽阈值，而是把既有淡蓝线的通电状态做得更明确（仍不新增路径像素）。
        return np.where(m, np.clip((b - np.maximum(r, g)) / 50.0, 0, 1) * 0.90, 0).astype(np.float32)
    raise ValueError(kind)


def rect(H, W, box):
    x0, y0, x1, y1 = box
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    return (((X / W >= x0) & (X / W <= x1) & (Y / H >= y0) & (Y / H <= y1))
            .astype(np.float32))


def build_path(spec, ref, H, W):
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    s = mask_kind(ref, spec["mask"])
    s *= rect(H, W, [spec["x"][0], spec["y"][0], spec["x"][1], spec["y"][1]])
    axis = spec["axis"]
    if axis == "x":
        coord, stagger = X / W, Y / H
    elif axis == "y":
        coord, stagger = Y / H, X / W
    elif axis == "angle":
        # 闭环：以顶部为 0 顺时针绕一圈归一到 0–1，只走一次
        cx, cy = spec.get("center", [0.5, 0.5])
        coord = ((np.arctan2(X / W - cx, -(Y / H - cy)) + 2 * np.pi) % (2 * np.pi)) / (2 * np.pi)
        stagger = coord
    else:
        raise ValueError(f"未知 axis: {axis}")
    if spec.get("ring"):
        # 只取外圈点线闭环带，避免把三张卡片内蓝线当成环路
        cx, cy = spec.get("center", [0.5, 0.5])
        rx, ry = spec.get("radii", [0.46, 0.44])
        rr = np.sqrt(((X / W - cx) / rx) ** 2 + ((Y / H - cy) / ry) ** 2)
        s *= ((rr >= spec["ring"][0]) & (rr <= spec["ring"][1])).astype(np.float32)
    return {"strength": s, "coord": coord, "stagger": stagger, "spec": spec}


def smooth(u):
    return u * u * (3 - 2 * u)


def apply_path(frame, p, t, ev):
    sp = p["spec"]
    t0, t1 = ev["t0"], ev["t1"]
    if t < t0:
        return frame
    u = float(np.clip((t - t0) / (t1 - t0), 0, 1))
    head = sp["from"] + (sp["to"] - sp["from"]) * smooth(u)
    width = 0.020 if sp["mask"] == "strict_blue" else 0.026
    if sp.get("mode") == "hold":
        # 次级响应：把既有的城市蓝点切到 solid，不画新点、不发光
        amt = p["strength"] * smooth(u) * 0.95
        return frame + amt[..., None] * (BLUE - frame)
    d = p["coord"] - head
    if sp.get("line_stagger"):
        # 多条平行线按垂直于传播方向的坐标依次错峰，形成「按序通电」
        stagger = sp["line_stagger"] * (
            (p["stagger"] - sp.get("stagger_from", 0.0)) / max(sp.get("stagger_span", 1.0), 1e-6))
        d = d + stagger
    wave = np.exp(-((d / width) ** 2))
    behind = np.clip((head - p["coord"]) / 0.055 + 1.0, 0, 1)
    power = p["strength"] * np.clip(0.85 * behind + 0.70 * wave, 0, 1)
    out = frame + power[..., None] * (DEEP - frame) * 0.92
    front = (p["strength"] * wave * 0.55)[..., None]
    return out + front * (BLUE - out)


def box(arr, b):
    H, W = arr.shape[:2]
    x0, y0, x1, y1 = b
    return arr[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]


def metrics(frames, base, spec, sb_beats, events, single_layer_path=None):
    """
    成片层分镜验收：参与率 / onset 顺序 / 波前单调 / off-path / 末段冻结 / 分区幅度。

    指标修订留痕（初版误判原因）：初版把「成片整帧差」当代码层事件的证据，但 A 路线
    生成式底层的风轮持续重绘，整帧差被它主导，导致 onsets 全落在 5.07s、波前趋势反向、
    off_path_growth 被终态冻结时「底层仍在转」污染。改为只在**代码层** `|f - base|`
    上测事件；终态冻结窗口从 freeze 之后一帧起算；off_path_growth 按 Kimi 的定义只测
    「路径外新增蓝像素」，而非任意像素变化。全帧幅度保留为参考值，不作阈值。
    """
    f = np.stack(frames).astype(np.int16)
    n = len(f)
    times = np.arange(n) / FPS
    H, W = f.shape[1:3]
    diff = np.zeros(n, np.float32)
    diff[1:] = np.abs(f[1:] - f[:-1]).mean(axis=(1, 2, 3))
    # 代码层 = 成片与生成式底层的差；用它隔离出「电力/次级层」的事件
    layer = np.abs(f - base).max(axis=3).astype(np.float32)
    layer_step = np.zeros_like(layer)
    layer_step[1:] = np.abs(layer[1:] - layer[:-1])
    subject_roi = spec.get("subject_roi", "rotor")
    base_roi_diff = np.array([0.0] + [float(np.abs(box(base[i], spec["rois"][subject_roi])
                                                     - box(base[i - 1], spec["rois"][subject_roi])).mean())
                                      for i in range(1, n)])
    pmasks = {k: build_path(v, base[0].astype(np.float32), H, W)
              for k, v in spec["paths"].items()}

    # 每个规划事件在其时间窗内是否真的发生（有效事件阈值：ROI 内代码层逐帧差 > 0.12）
    participation, onsets = [], {}
    for ev in events:
        k = ev.get("roi", ev["path"])
        sel = (times >= ev["t0"]) & (times < ev["t1"])
        idxs = np.where(sel)[0]
        if ev.get("path_weighted"):
            pm = box(pmasks[ev["path"]]["strength"], spec["rois"][k]) > 0.01
            peaks = [float(box(layer_step[i], spec["rois"][k])[pm].mean()) for i in idxs]
        else:
            peaks = [float(box(layer_step[i], spec["rois"][k]).mean()) for i in idxs]
        v = float(np.mean(peaks))
        participation.append({"beat": ev["beat"], "path": ev["path"], "roi": k,
                              "window": [ev["t0"], ev["t1"]], "layer_diff": round(v, 3),
                              "active": v > 0.12})
        onsets[k] = float(times[int(idxs[int(np.argmax(peaks))])])
    # 主体起势必须先于其触发的传导；路径检查点按规划顺序到达（±0.35s 容差）
    first = events[0]["t0"]
    rotor_sel = np.where(times < max(first, 1 / FPS))[0]
    rotor_onset = (float(times[int(rotor_sel[int(np.argmax(base_roi_diff[rotor_sel]))])])
                   if len(rotor_sel) else None)
    ordered = [onsets[e.get("roi", e["path"])] for e in events]
    order_ok = all(ordered[i] <= ordered[i + 1] + 0.35 for i in range(len(ordered) - 1))
    # 05 的 B1 本身就是电力起势（主体在 B2），不强制「主体先于首个事件」
    if spec.get("subject_before_events", False):
        onset_order_ok = bool(order_ok and rotor_onset is not None
                              and rotor_onset < first + 0.20)
    else:
        onset_order_ok = bool(order_ok)

    # 波前单调性：只在对应传导窗口、只在代码层上找峰值沿轴坐标
    # axis=angle 的闭环改用「mask 内通电覆盖率随时间增长」——验证一圈只走一次、无重复传播
    front_trend = {}
    paths = spec["paths"]
    for ev in events:
        sp = paths[ev["path"]]
        if sp.get("mode") == "hold":
            continue
        k = ev.get("roi", ev["path"])
        idxs = np.where((times >= ev["t0"]) & (times < ev["t1"]))[0]
        idxs = idxs[idxs > 0]
        if len(idxs) < 3:
            continue
        b = spec["rois"][k]
        if sp["axis"] == "angle":
            pm = pmasks[ev["path"]]["strength"]
            cov = [float(((layer[i] > 12) & (pm > 0.01)).sum() / max((pm > 0.01).sum(), 1))
                   for i in idxs]
            trend = float(np.corrcoef(np.arange(len(cov)), cov)[0, 1])
            if np.isnan(trend):
                trend = 0.0
            front_trend[ev["path"]] = {"metric": "path_coverage_growth",
                                       "trend": round(trend, 3),
                                       "coverage_first": round(cov[0], 3),
                                       "coverage_last": round(cov[-1], 3),
                                       "window": [ev["t0"], ev["t1"]]}
        else:
            # axis=x → 按行求均值(axis=0) 得列向量，峰值为 x；axis=y 反之
            agg = 1 if sp["axis"] == "y" else 0
            base_coord = int((b[0] if sp["axis"] == "x" else b[1]) * (W if sp["axis"] == "x" else H))
            xs = [base_coord + int(np.argmax(box(layer_step[i], b).mean(axis=agg))) for i in idxs]
            trend = float(np.corrcoef(np.arange(len(xs)), xs)[0, 1])
            if np.isnan(trend):
                trend = 0.0
            front_trend[ev["path"]] = {"metric": "front_" + sp["axis"] + "_monotonicity",
                                       "trend": round(trend, 3),
                                       "first_pos": xs[0], "last_pos": xs[-1],
                                       "window": [ev["t0"], ev["t1"]]}

    # off_path_growth（Kimi 定义）：路径外「新增蓝像素」必须为零
    ref = base[0].astype(np.float32)
    union = np.clip(mask_kind(ref, "strict_blue") + mask_kind(ref, "blue_ish"), 0, 1)
    rotor_rect = rect(H, W, spec["rois"][subject_roi])
    new_blue = [float(((mask_kind(f[i].astype(np.float32), "strict_blue") > 0.3)
                       & (union < 0.01) & (rotor_rect < 0.5)).mean()) for i in range(n)]
    off = float(np.max(new_blue))
    # 参考值：终态冻结时底层生成帧仍在转，任意像素差会出现在 mask 外，不判失败
    any_change_off_ref = float((np.abs(f - base).max(axis=3) > 10 & (union < 0.01)).mean())

    # 末段稳定性：freeze 之后一帧起算（边界帧另报参考值）
    hold_sel = times >= spec["freeze_at"] + 1 / FPS
    hold_diff = float(diff[hold_sel].mean())
    boundary_diff = float(diff[int(spec["freeze_at"] * FPS)])

    cum = float(np.abs(f[1:] - f[0]).mean())
    fl = np.abs(f[0] - f[-1]).max(axis=2)
    roi_cum = {k: round(float((box(fl, b) > 12).mean()), 4) for k, b in spec["rois"].items()}
    result = {
        "image": None, "frames": n, "size": [W, H],
        "total_sec": round(n / FPS, 2),
        "cumulative_mean_ref": round(cum, 3),
        "mean_frame_diff_ref": round(float(diff.mean()), 3),
        "first_last_ratio_ref": round(float((fl > 12).mean()), 4),
        "roi_terminal_change": roi_cum,
        "planned_roi_participation": participation,
        "participation_rate": round(sum(x["active"] for x in participation) / len(participation), 3),
        "onsets_sec": {subject_roi: (round(rotor_onset, 2) if rotor_onset is not None else None),
                       **{k: round(v, 2) for k, v in onsets.items()}},
        "onset_order_ok": bool(onset_order_ok),
        "front_trend": front_trend,
        "off_path_growth_new_blue": round(off, 5),
        "any_change_off_path_ref": round(any_change_off_ref, 5),
        "terminal_hold": {"from_sec": round(spec["freeze_at"] + 1 / FPS, 2),
                          "mean_frame_diff": round(hold_diff, 5),
                          "boundary_frame_diff_ref": round(boundary_diff, 4)},
        "beat_plan_source": "charts/motion/semantic/storyboard.json",
        "ok": (sum(x["active"] for x in participation) == len(participation)
               and onset_order_ok
               and all(v["trend"] > 0 for v in front_trend.values())
               and off < 0.002 and hold_diff < 0.02),
    }
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", default="01")
    ap.add_argument("--spec", default="charts/motion/semantic/beat-specs.json")
    ap.add_argument("--out-report", default="charts/motion/semantic/分镜小样验收.json")
    a = ap.parse_args()

    specs = json.loads((ROOT / a.spec).read_text(encoding="utf-8"))
    sb = json.loads((SEM / "storyboard.json").read_text(encoding="utf-8"))
    spec = specs["images"][a.image]
    beats = {b["id"]: b for b in sb["beats"] if b["image"] == a.image}
    for ev in spec["events"]:
        b = beats[ev["beat"]]
        if not (ev["t0"] >= b["t0"] - 1e-6 and ev["t1"] <= b["t1"] + 1e-6):
            raise SystemExit(f"事件 {ev['path']} 超出 beat {b['id']} 时间区间")

    im = Image.open(SEM / spec["base"])
    durations = []
    base = []
    for i in range(im.n_frames):
        im.seek(i)
        durations.append(im.info.get("duration", 0))
        base.append(np.array(im.convert("RGB")).astype(np.float32))
    H, W = base[0].shape[:2]
    paths = {k: build_path(v, base[0], H, W) for k, v in spec["paths"].items()}

    frames, frozen = [], None
    for i in range(im.n_frames):
        t = i / FPS
        if t >= spec["freeze_at"] and frozen is not None:
            frames.append(frozen.copy())
            continue
        fr = base[i].copy()
        for ev in spec["events"]:
            fr = apply_path(fr, paths[ev["path"]], t, ev)
        fr = np.clip(fr, 0, 255).astype(np.uint8)
        if t >= spec["freeze_at"]:
            frozen = fr.copy()
        frames.append(fr)

    out = SEM / spec["out"]
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for i, fr in enumerate(frames):
            Image.fromarray(fr).save(td / f"f_{i:04d}.png")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-framerate", str(FPS),
            "-i", str(td / "f_%04d.png"),
            "-vf", "split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer",
            "-loop", "-1", "-an", str(out),
        ], check=True)
    chk = Image.open(out)
    print(json.dumps({"out": str(out.relative_to(ROOT)), "frames": chk.n_frames,
                      "size": list(chk.size), "loop": chk.info.get("loop"),
                      "total_sec": round(sum(durations) / 1000, 2), "bytes": out.stat().st_size},
                     ensure_ascii=False))

    rep = metrics([np.array(f, np.int16) for f in frames], np.stack(base).astype(np.int16),
                  spec, beats, spec["events"])
    rep["image"] = a.image
    rep["out"] = str(out.relative_to(ROOT))
    # 与「单层通电波」小样对比，检验分镜级多事件编排是否真的提升整幅动感
    onep = SEM / "01-风机旋转-通电合成.gif"
    if a.image == "01" and onep.exists():
        g = Image.open(onep)
        gs = []
        for i in range(g.n_frames):
            g.seek(i)
            gs.append(np.array(g.convert("RGB")).astype(np.int16))
        gs = np.stack(gs)
        one_fl = np.abs(gs[0] - gs[-1]).max(axis=2)
        one_roi = {k: round(float((box(one_fl, b) > 12).mean()), 4)
                   for k, b in json.loads((ROOT / a.spec).read_text(encoding="utf-8"))
                   ["images"][a.image]["rois"].items()}
        rep["single_power_layer_ref"] = {
            "cumulative_mean": round(float(np.abs(gs[1:] - gs[0]).mean()), 3),
            "mean_frame_diff": round(float(np.abs(gs[1:] - gs[:-1]).mean()), 3),
            "roi_terminal_change": one_roi,
        }
        rep["cumulative_gain_vs_single_layer_ref"] = round(
            rep["cumulative_mean_ref"] / rep["single_power_layer_ref"]["cumulative_mean"] - 1, 3)
        rep["newly_active_rois_vs_single_layer"] = [
            k for k, v in rep["roi_terminal_change"].items()
            if v > one_roi[k] + 0.01]
    rp = ROOT / a.out_report
    rp.write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    print("归档:", a.out_report)
    if not rep["ok"]:
        raise SystemExit("分镜小样成片验收未通过")


if __name__ == "__main__":
    main()
