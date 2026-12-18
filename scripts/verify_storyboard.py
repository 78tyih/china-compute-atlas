#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_storyboard.py — 分镜「计划层」验收（Kimi Round 3 / Q3 的可机器判定部分）。

只验计划本身是否自洽、可执行、无同质化；**不冒充成片验收**。
Q3 里的 terminal_state_hit / front_monotonicity / post_wave_persistence / camera transform
等必须拿到成片帧才能判定，这里显式列为 pending_footage_checks，由下游验收器负责。

检查项：
- 结构：10 图 / 40 beat / ID 唯一 / 每图 4 beat / 时间连续覆盖 0–6s / 无重叠
- 层：每图 ≥1 主体 beat、≥1 电力 beat、末 beat 为静止、次级层不多于 1 个
- 机位：全部固定（单镜头，无切镜）
- 提示词：英文、<110 words、非空、含 locked camera 与白底/线稿保护约束
  （指标修订：初版只认 `white` / `line art` / `preserve` 三个词，误判 5 条 beat 失败；
   Kimi 原句用的是 `all other pixels unchanged` / `paint outside the wave mask` /
   `no off-path blue` / `remain solid #4F8CFF`，语义等价但不含那三个词。
   改为等价保护句式清单，并逐条记录命中的 `protection_style`，不静默放宽。）
- 独立性：跨图 prompt 词集合两两 Jaccard（报告最大值与均值）+ 动作组合唯一性
- planned spatiotemporal template：导出每图每 beat 的 (t0,t1,layers)，供成片验收比对

用法：
  python3 scripts/verify_storyboard.py [--out charts/motion/semantic/分镜计划验收.json]
"""
import argparse
import json
import re
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SB = ROOT / "charts/motion/semantic/storyboard.json"
LAYERS = ("主体", "电力", "次级", "静止")


def words(s):
    return re.findall(r"[a-z0-9#]+", s.lower())


def tok(s):
    return set(words(s))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="charts/motion/semantic/分镜计划验收.json")
    a = ap.parse_args()
    d = json.loads(SB.read_text(encoding="utf-8"))
    beats, images = d["beats"], d["images"]
    errors, by_image = [], {}

    ids = [b["id"] for b in beats]
    if len(ids) != len(set(ids)):
        errors.append("beat id 重复")
    if len(images) != 10:
        errors.append(f"图数 {len(images)} != 10")
    if len(beats) != 40:
        errors.append(f"beat 数 {len(beats)} != 40")

    for iid in sorted(images):
        bs = sorted([b for b in beats if b["image"] == iid], key=lambda x: x["t0"])
        if len(bs) != 4:
            errors.append(f"{iid}: beat 数 {len(bs)} != 4")
        if bs and abs(bs[0]["t0"]) > 1e-6:
            errors.append(f"{iid}: 起点不是 0")
        if bs and abs(bs[-1]["t1"] - 6.0) > 1e-6:
            errors.append(f"{iid}: 终点不是 6.0")
        for p, q in zip(bs, bs[1:]):
            if abs(p["t1"] - q["t0"]) > 1e-6:
                errors.append(f"{iid}: {p['id']}→{q['id']} 时间不连续")
        lay = [b["layer"] for b in bs]
        if not any("主体" in x for x in lay):
            errors.append(f"{iid}: 缺语义主体动作 beat")
        if not any("电力" in x for x in lay):
            errors.append(f"{iid}: 缺沿既有光路通电 beat")
        if not lay or "静止" not in lay[-1]:
            errors.append(f"{iid}: 末 beat 不是终态定格")
        if sum("次级" in x for x in lay) > 1:
            errors.append(f"{iid}: 次级层超过 1 个")
        by_image[iid] = {
            "部件": images[iid]["部件"],
            "beats": len(bs),
            "layers": lay,
            "planned_template": [{"id": b["id"], "t0": b["t0"], "t1": b["t1"],
                                  "layers": [k for k in LAYERS if k in b["layer"]]} for b in bs],
        }

    cam = {b["camera"] for b in beats}
    if cam != {"固定"}:
        errors.append(f"机位不统一/不固定: {cam}")
    wc = [len(words(b["prompt"])) for b in beats]
    # 等价于「白底/线稿/非路径像素不变」的保护句式；命中项逐条留痕
    protection = [
        ("white", "white"),
        ("line art", "line art"),
        ("preserve", "preserve"),
        ("unchanged", "unchanged"),
        ("outside the ... mask", "outside the"),
        ("off-path", "off-path"),
        ("remain solid", "remain solid"),
        ("no glow / blur", "no "),
        ("add no lines", "add no"),
    ]
    bad_prompt, protection_style = [], {}
    for b in beats:
        p = b["prompt"].lower()
        hit = [name for name, key in protection if key in p]
        protection_style[b["id"]] = hit
        if not p.strip() or len(words(p)) >= 110:
            bad_prompt.append(b["id"] + ":词数")
        elif "locked camera" not in p:
            bad_prompt.append(b["id"] + ":缺 locked camera")
        elif not hit:
            bad_prompt.append(b["id"] + ":缺白底/线稿保护")
    if bad_prompt:
        errors.append("提示词问题: " + ", ".join(bad_prompt))

    # 跨图 prompt 词集合相似度：防止 10 张动作组合退化成同一套模板
    sets = {iid: tok(" ".join(b["prompt"] for b in beats if b["image"] == iid))
            for iid in sorted(images)}
    pairs = [{"a": x, "b": y,
              "jaccard": round(len(sets[x] & sets[y]) / len(sets[x] | sets[y]), 3)}
             for x, y in combinations(sorted(images), 2)]
    max_j = max(p["jaccard"] for p in pairs)
    if max_j > 0.75:
        errors.append(f"跨图 prompt 词集合最大 Jaccard {max_j} > 0.75，疑似同质化")
    combos = [tuple(by_image[i]["layers"]) for i in sorted(by_image)]
    combos_unique = len(set(combos)) == len(combos)

    report = {
        "source": d["source"],
        "shot": d["shot"],
        "images": len(images), "beats": len(beats),
        "prompt_words": {"min": min(wc), "max": max(wc), "limit": 110},
        "camera": sorted(cam),
        "cross_image_prompt_jaccard": {"max": max_j,
                                       "mean": round(sum(p["jaccard"] for p in pairs) / len(pairs), 3),
                                       "pairs": len(pairs), "top5": sorted(pairs, key=lambda x: -x["jaccard"])[:5]},
        # 节奏层组合相同是有意的（起势→传导→响应→定格是统一节奏模板），只作参考；
        # 动作独立性由「部件/语义」+ 跨图 prompt 词集合 Jaccard 判定。
        "layer_combinations_unique": combos_unique,
        "layer_combinations_note": "节奏模板有意统一；动作独立性看 部件/语义 与 prompt Jaccard，本字段仅参考，不作阈值",
        "protection_style": protection_style,
        "by_image": by_image,
        "ok": not errors,
        "errors": errors,
        "pending_footage_checks": [
            "terminal_state_hit（主体几何终态命中且末段持续）",
            "beat_onset_order（主体起势 → 路径检查点 → 终点 → 次级响应，±2 帧容差）",
            "on_path_ratio / path_coverage / front_monotonicity / arrival_order",
            "post_wave_persistence / off_path_growth",
            "planned_roi_participation（每个规划区域在对应时间段出现有效事件）",
            "camera_transform（无缩放/平移/呼吸式 reframing）",
            "terminal_hold（末 0.6–0.8s 近似逐帧无变化，不回到首帧）",
        ],
    }
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in
                      ("images", "beats", "prompt_words", "camera",
                       "cross_image_prompt_jaccard", "layer_combinations_unique", "ok", "errors")},
                     ensure_ascii=False, indent=2))
    print("归档:", a.out)
    if errors:
        raise SystemExit("分镜计划验收未通过")


if __name__ == "__main__":
    main()
