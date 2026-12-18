#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
export_storyboard_md.py — 把 storyboard.json 渲染成中文优先、可直接交给动效模型的分镜提示词单。

来源：reviews/round3/answer-kimi.md（kimi-code/k3.1-pro），解析为 charts/motion/semantic/storyboard.json。
改分镜改 JSON，重跑本脚本即可，不手抄第二遍。

用法：
  python3 scripts/export_storyboard_md.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SB = ROOT / "charts/motion/semantic/storyboard.json"
OUT = ROOT / "charts/motion/semantic/分镜提示词.md"

LAYER_ZH = {"主体": "语义主体动作", "电力": "沿既有光路通电", "次级": "次级状态响应", "静止": "终态定格"}


def main():
    d = json.loads(SB.read_text(encoding="utf-8"))
    beats = d["beats"]
    images = d["images"]
    lines = [
        "# 整幅画面动画分镜 · 10 图 / 40 个 Beat / 每条附可直接使用的提示词",
        "",
        f"> 来源：{d['source']}　｜　机位：{d['shot']}",
        "> 规格：白底、黑灰精细线稿、唯一强调色 `#4F8CFF`、图内零文字、6 秒单次播放不循环。",
        "> 中文为主，Prompt 为英文（<110 words），可直接给图生视频模型，也可作为代码动效层的动作规格。",
        "",
        "## 编排单位",
        "",
        "- **Shot**：每张图一个固定机位、连续 6 秒，不切镜、不推拉摇移、不改变构图。",
        "- **Beat**：镜头内的动作时间段，是主体动作 / 电力传导 / 次级响应 / 终态定格的编排单位。",
        "- 「整幅画面动起来」= 各规划区域按因果顺序参与，**不是**所有部件同时抖动、也不是全图泛蓝光。",
        "",
        "## 10 图 × 4 Beat 总览（时间轴）",
        "",
        "| 图 | 00–1.2s | 1.2–3.2s | 3.2–5.2s | 5.2–6.0s |",
        "|---|---|---|---|---|",
    ]
    for iid in sorted(images):
        bs = [b for b in beats if b["image"] == iid]
        cells = []
        for b in bs:
            layers = "/".join(k for k in ("主体", "电力", "次级", "静止") if k in b["layer"])
            cells.append(f"{b['beat']}<br>`{layers}`")
        lines.append(f"| **{iid}** | " + " | ".join(cells) + " |")

    lines += ["", "---", "", "## 逐图分镜与提示词", ""]
    for iid in sorted(images):
        info = images[iid]
        lines += [
            f"### {iid} · {info['部件']}",
            "",
            f"**核心语义**：{info['语义']}",
            "",
            "| ID | Beat | 时间 | 动作层 | 中文动作 | Camera |",
            "|---|---|---|---|---|---|",
        ]
        for b in [x for x in beats if x["image"] == iid]:
            lines.append(f"| `{b['id']}` | {b['beat']} | {b['t0']:.1f}–{b['t1']:.1f}s | {b['layer']} | {b['zh']} | {b['camera']} |")
        lines.append("")
        for b in [x for x in beats if x["image"] == iid]:
            layers = "/".join(LAYER_ZH[k] for k in ("主体", "电力", "次级", "静止") if k in b["layer"])
            lines += [
                f"**`{b['id']}` {b['beat']}** · {b['t0']:.1f}–{b['t1']:.1f}s · {layers}",
                "",
                f"```text",
                b["prompt"],
                "```",
                "",
            ]
        lines += ["---", ""]

    lines += [
        "## 交付与验收接口",
        "",
        "- 机器可读：`charts/motion/semantic/storyboard.json`（40 beats，含 `t0` / `t1` / `layer` / `prompt`）。",
        "- 计划层验收：`scripts/verify_storyboard.py` → `charts/motion/semantic/分镜计划验收.json`。",
        "- 成片层验收：`scripts/verify_semantic.py`（规格/动作/白底/扩散）+ beat 顺序、路径到达与终态命中（Q3 待补项）。",
        "- 可视化：`site/storyboard.html`（中英 / 日夜 / 时间轴矩阵 / 源图对照）。",
        "",
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}  bytes={OUT.stat().st_size}  beats={len(beats)}  images={len(images)}")


if __name__ == "__main__":
    main()
