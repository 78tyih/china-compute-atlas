#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_storyboard_site.py — 生成单文件可视化分镜预览 site/storyboard.html。

数据来自 charts/motion/semantic/storyboard.json（Kimi Round 3）、
分镜计划验收.json、分镜小样验收.json，以及内嵌的 10 张源图 / 01 分镜小样 GIF。
所有资源 base64 内嵌，离线可开；单文件内置 ZH/EN + 日/夜切换 + ?lang=&theme=。

用法：
  python3 scripts/build_storyboard_site.py
"""
import base64
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEM = ROOT / "charts/motion/semantic"
OUT = ROOT / "site/storyboard.html"

SRC = {
    "01": "charts/东数西算概念图.png",
    "02": "charts/Token出海概念图.png",
    "03": "charts/电力到Token概念图.png",
    "04": "charts/双算力生态概念图.png",
    "05": "charts/智算中心剖面概念图.png",
    "06": "charts/绿电与算力概念图.png",
    "07": "charts/GPU服务器资产概念图.png",
    "08": "charts/三大运营商算力概念图.png",
    "09": "charts/全球Token价格概念图.png",
    "10": "charts/算力机会图.png",
}

EN_PART = {
    "01": "Wind-turbine rotor",
    "02": "Wireframe globe",
    "03": "One existing data square",
    "04": "Two central chips",
    "05": "Cooling-cabinet fan rotor",
    "06": "Wind-energy card",
    "07": "Top exploded GPU component",
    "08": "Three switch-node rings",
    "09": "Liquid-level boundary in card 6",
    "10": "Gear inside central compute card",
}

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>整幅画面动画分镜 · 中国算力产业视觉系统</title>
<style>
:root{
  --bg:#f6f7f9; --panel:#ffffff; --ink:#14181e; --sub:#69727e; --line:#e2e6ec;
  --accent:#4F8CFF; --accent-soft:#eaf0ff; --chip:#f1f3f6; --warm:#b26a4c;
  --shadow:0 1px 2px rgba(20,24,30,.04);
}
html[data-theme="dark"]{
  --bg:#151a20; --panel:#1b222b; --ink:#eef1f5; --sub:#9aa5b4; --line:#2b3440;
  --accent:#6fa0ff; --accent-soft:#1e2b43; --chip:#232c37; --warm:#c98a6c;
  --shadow:0 1px 2px rgba(0,0,0,.18);
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC",sans-serif;
  line-height:1.6;letter-spacing:.01em;-webkit-font-smoothing:antialiased}
.wrap{max-width:1280px;margin:0 auto;padding:38px 30px 80px}
header.top{display:flex;justify-content:space-between;align-items:flex-start;gap:24px;padding-bottom:26px;border-bottom:1px solid var(--line)}
.eyebrow{font-size:11px;letter-spacing:.16em;color:var(--sub);text-transform:uppercase;margin:0 0 10px}
h1{font-size:31px;line-height:1.25;margin:0 0 9px;font-weight:650;letter-spacing:.01em}
.lede{font-size:14px;color:var(--sub);margin:0;max-width:700px}
.ctrl{display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end}
button{font:inherit;font-size:12px;color:var(--ink);background:var(--panel);border:1px solid var(--line);
  border-radius:6px;padding:7px 12px;cursor:pointer;box-shadow:var(--shadow)}
button:hover{border-color:var(--accent)}
button.on{background:var(--accent);border-color:var(--accent);color:#fff;box-shadow:none}
button.play{min-width:132px}
h2{font-size:19px;margin:44px 0 6px;font-weight:640;letter-spacing:.01em}
.note{font-size:13px;color:var(--sub);margin:0 0 20px;max-width:900px}
.badges{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0 0}
.badge{font-size:11.5px;color:var(--sub);border:1px solid var(--line);background:var(--panel);border-radius:5px;padding:5px 10px}
.badge b{color:var(--ink);font-weight:600}
/* 结构图 */
.struct{display:grid;grid-template-columns:1.35fr 1fr;gap:16px;margin-top:22px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:9px;padding:20px 22px;box-shadow:var(--shadow)}
.card h3{font-size:13px;margin:0 0 14px;font-weight:640;letter-spacing:.02em}
.axis{position:relative;height:44px;border-bottom:1px solid var(--line);margin:0 0 8px}
.axis .tick{position:absolute;bottom:0;font-size:10.5px;color:var(--sub);transform:translateX(-50%)}
.axis .tick:before{content:"";position:absolute;left:50%;bottom:14px;height:6px;width:1px;background:var(--line)}
.bands{display:flex;height:66px;gap:3px}
.band{flex:1;border-radius:5px;background:var(--chip);padding:8px 9px;font-size:11px;color:var(--sub);overflow:hidden}
.band.e{background:var(--accent-soft);color:var(--accent);font-weight:600}
.band.f{opacity:.55}
.legend{display:flex;gap:16px;flex-wrap:wrap;margin-top:16px;font-size:11.5px;color:var(--sub)}
.legend i{font-style:normal;font-weight:700;margin-right:5px}
.legend .m{color:var(--ink)} .legend .p{color:var(--accent)} .legend .s{color:var(--warm)} .legend .h{color:var(--sub)}
.chain{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:11.5px;color:var(--ink);margin-top:8px}
.chain span{background:var(--chip);border-radius:4px;padding:6px 9px;white-space:nowrap}
.chain em{font-style:normal;color:var(--accent);font-weight:700}
/* 时间矩阵 */
.matrix{background:var(--panel);border:1px solid var(--line);border-radius:9px;padding:18px 18px 20px;box-shadow:var(--shadow)}
.mhead{display:grid;grid-template-columns:118px minmax(0,1fr);gap:12px;align-items:center;margin-bottom:10px}
.ruler{position:relative;height:20px;border-bottom:1px solid var(--line);font-size:10.5px;color:var(--sub)}
.ruler span{position:absolute;bottom:3px;transform:translateX(-50%)}
.mrow{display:grid;grid-template-columns:118px minmax(0,1fr);gap:12px;align-items:center;padding:5px 0}
.mthumb{height:52px;border:1px solid var(--line);border-radius:5px;overflow:hidden;background:#fff}
.mthumb img{width:100%;height:100%;object-fit:cover;object-position:center;display:block}
.mtrack{display:flex;gap:3px;height:52px;min-width:0;overflow:hidden}
.beat{border:1px solid var(--line);background:var(--chip);border-radius:5px;text-align:left;
  padding:6px 8px;overflow:hidden;cursor:pointer;min-width:0;flex-basis:0;box-shadow:none;white-space:normal;line-height:1.35}
.beat:hover{border-color:var(--accent)}
.beat.live{border-color:var(--accent);box-shadow:inset 0 0 0 1px var(--accent)}
.beat .bl{font-size:9.5px;letter-spacing:.04em;display:block;margin-bottom:3px;font-weight:700}
.beat .bn{font-size:11px;color:var(--ink);display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.l-main .bl{color:var(--ink)} .l-power .bl{color:var(--accent)} .l-sec .bl{color:var(--warm)} .l-hold .bl{color:var(--sub)}
.l-power{background:var(--accent-soft)} .l-hold{opacity:.62}
.progress{height:3px;background:var(--line);border-radius:2px;margin:14px 0 4px;overflow:hidden}
.progress i{display:block;height:100%;width:0;background:var(--accent)}
.status{font-size:11.5px;color:var(--sub);display:flex;justify-content:space-between}
/* 图卡 */
.cards{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.icard{background:var(--panel);border:1px solid var(--line);border-radius:9px;overflow:hidden;box-shadow:var(--shadow)}
.ihead{display:flex;gap:12px;align-items:baseline;padding:16px 20px 12px}
.idchip{font-size:12px;font-weight:700;color:#fff;background:var(--accent);border-radius:4px;padding:3px 8px;letter-spacing:.04em}
.ititle{font-size:14.5px;font-weight:640}
.isem{font-size:11.5px;color:var(--sub);padding:0 20px 12px;margin:0;min-height:34px}
.ishot{width:100%;display:block;border-top:1px solid var(--line);border-bottom:1px solid var(--line);background:#fff}
.blist{padding:6px 20px 18px}
.bline{display:grid;grid-template-columns:74px 1fr;gap:12px;padding:11px 0;border-bottom:1px solid var(--line)}
.bline:last-child{border-bottom:0}
.bmeta{font-size:10.5px;color:var(--sub);line-height:1.5}
.bmeta b{display:block;font-size:11px;color:var(--ink);font-weight:650}
.btxt{font-size:12px;line-height:1.55;margin:0 0 7px}
.prompt{font-size:10.8px;line-height:1.5;color:var(--sub);background:var(--chip);border-radius:5px;
  padding:9px 11px;margin:0;white-space:normal;word-break:break-word;font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
.wide{grid-column:1/-1}
.extra{padding:0 20px 20px}
.extra .gifwrap{border:1px solid var(--line);border-radius:6px;overflow:hidden;margin-bottom:10px;background:#fff}
.extra img{width:100%;display:block}
.extra .cap{font-size:11.5px;color:var(--sub);margin:4px 0 14px}
/* 指标与图表 */
.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:18px}
.metric{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:16px 18px;box-shadow:var(--shadow)}
.metric .v{font-size:23px;font-weight:650;letter-spacing:.01em;line-height:1.2}
.metric .k{font-size:11px;color:var(--sub);margin-top:5px}
.charts{display:grid;grid-template-columns:1fr 1fr;gap:16px}
#samplesCard{margin-bottom:16px}
.stable{width:100%;border-collapse:collapse;font-size:11.5px;margin-top:4px}
.stable th{text-align:left;color:var(--sub);font-weight:600;padding:7px 10px;border-bottom:1px solid var(--line);white-space:nowrap}
.stable td{padding:8px 10px;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}
.stable tr:last-child td{border-bottom:0}
.stable .ok{color:var(--accent);font-weight:650}
.bars{margin-top:6px}
.bar{display:grid;grid-template-columns:106px 1fr 46px;gap:10px;align-items:center;font-size:11px;margin:8px 0}
.bar .track{height:9px;background:var(--chip);border-radius:2px;overflow:hidden}
.bar i{display:block;height:100%;background:var(--accent)}
.bar .n{color:var(--sub);text-align:right;font-variant-numeric:tabular-nums}
.onsets{display:flex;align-items:center;height:96px;position:relative;margin-top:14px;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.onsets .dot{position:absolute;width:9px;height:9px;border-radius:50%;background:var(--accent);transform:translate(-50%,-50%);top:50%}
.onsets .dot:after{content:attr(data-l);position:absolute;left:50%;transform:translateX(-50%);top:12px;font-size:9.5px;color:var(--sub);white-space:nowrap}
.onsets .dot.ro{background:var(--ink)}
.olist{font-size:11px;color:var(--sub);columns:2;column-gap:28px;margin:8px 0 0;padding-left:18px}
.olist li{break-inside:avoid;margin:3px 0}
.paths{font-size:11.5px;color:var(--sub);margin:16px 0 0;line-height:1.8}
.paths code{background:var(--chip);border-radius:3px;padding:2px 6px;font-size:10.8px;color:var(--ink)}
footer{margin-top:44px;padding-top:18px;border-top:1px solid var(--line);font-size:11.5px;color:var(--sub)}
@media(max-width:900px){.struct,.cards,.charts{grid-template-columns:1fr}.metrics{grid-template-columns:1fr 1fr}
  .mhead,.mrow{grid-template-columns:74px 1fr}.wrap{padding:24px 16px 60px}header.top{flex-direction:column}}
</style>
</head>
<body>
<div class="wrap">
  <header class="top">
    <div>
      <p class="eyebrow">China Compute Atlas / Motion System / Storyboard</p>
      <h1 data-zh="整幅画面动画分镜" data-en="Full-Frame Motion Storyboard">整幅画面动画分镜</h1>
      <p class="lede" data-zh="10 张概念视觉 · 40 个 Beat · 每图一个固定机位 6 秒单镜头。起势 → 主体动作 → 电力沿既有光路通电 → 次级响应 → 终态定格；各规划区域按因果顺序参与，不是全图同时抖动，也不是泛蓝光。"
         data-en="10 concept visuals · 40 beats · one locked-camera 6s shot each. Onset → subject action → energizing along existing blue paths → secondary response → terminal hold; planned regions participate in causal order, not all-at-once jitter or blue bloom.">10 张概念视觉 · 40 个 Beat · 每图一个固定机位 6 秒单镜头。起势 → 主体动作 → 电力沿既有光路通电 → 次级响应 → 终态定格；各规划区域按因果顺序参与，不是全图同时抖动，也不是泛蓝光。</p>
      <div class="badges" id="badges"></div>
    </div>
    <div class="ctrl">
      <button id="langBtn">EN</button>
      <button id="themeBtn" data-zh="夜间" data-en="Light">夜间</button>
      <button class="play" id="playBtn" data-zh="▶ 播放 6 秒节拍" data-en="▶ Play 6s beats">▶ 播放 6 秒节拍</button>
    </div>
  </header>

  <h2 data-zh="01 · 编排单位与节奏" data-en="01 · Unit and rhythm">01 · 编排单位与节奏</h2>
  <p class="note" data-zh="裁定：Beat 是 6 秒单镜头内的动作时间段，不是机位切换。节奏模板统一，逐图动作组合与几何路径互不重复。下方为 01 的因果链示例（实测 onset 时间）。"
     data-en="Ruling: a beat is a time segment inside one 6s locked shot, not a camera cut. The rhythm template is shared; subject actions and path geometry are unique per image. Below: image 01 causal chain with measured onset times.">裁定：Beat 是 6 秒单镜头内的动作时间段，不是机位切换。节奏模板统一，逐图动作组合与几何路径互不重复。下方为 01 的因果链示例（实测 onset 时间）。</p>
  <div class="struct">
    <div class="card">
      <h3 data-zh="四拍时间结构" data-en="Four-beat structure">四拍时间结构</h3>
      <div class="axis" id="axis"></div>
      <div class="bands" id="bands"></div>
      <div class="legend">
        <span class="m"><i>■</i><span data-zh="主体 语义动作" data-en="Subject · semantic action">主体 语义动作</span></span>
        <span class="p"><i>→</i><span data-zh="电力 既有光路通电" data-en="Power · existing-path energizing">电力 既有光路通电</span></span>
        <span class="s"><i>○</i><span data-zh="次级 从属响应" data-en="Secondary · dependent response">次级 从属响应</span></span>
        <span class="h"><i>—</i><span data-zh="静止 终态定格" data-en="Hold · terminal state">静止 终态定格</span></span>
      </div>
    </div>
    <div class="card">
      <h3 data-zh="因果顺序（01 小样实测）" data-en="Causal order (image 01, measured)">因果顺序（01 小样实测）</h3>
      <div class="chain" id="chain"></div>
      <div class="onsets" id="onsets"></div>
      <p class="note" style="margin:22px 0 0;font-size:11.5px" data-zh="风轮 0.20s → 西段 2.40s → 东段 3.93s → 底部电路线 4.67s → 城市端 5.07s；末段自 5.27s 起逐帧无变化。"
         data-en="Rotor 0.20s → west 2.40s → east 3.93s → bottom circuits 4.67s → city 5.07s; frame-identical hold from 5.27s.">风轮 0.20s → 西段 2.40s → 东段 3.93s → 底部电路线 4.67s → 城市端 5.07s；末段自 5.27s 起逐帧无变化。</p>
    </div>
  </div>

  <h2 data-zh="02 · 40 拍时间轴矩阵" data-en="02 · 40-beat timeline matrix">02 · 40 拍时间轴矩阵</h2>
  <p class="note" data-zh="每行一张图，宽度即时间长度；点击任一 Beat 跳到对应分镜与提示词。按「播放 6 秒节拍」可看各拍按时间依次点亮（单次不循环）。"
     data-en="One row per image; cell width equals beat duration. Click a beat to jump to its prompt. Play the 6s beat track to see beats light up in order (single play, no loop).">每行一张图，宽度即时间长度；点击任一 Beat 跳到对应分镜与提示词。按「播放 6 秒节拍」可看各拍按时间依次点亮（单次不循环）。</p>
  <div class="matrix">
    <div class="mhead"><div></div><div class="ruler" id="ruler"></div></div>
    <div id="matrix"></div>
    <div class="progress"><i id="prog"></i></div>
    <div class="status"><span id="tlabel">0.00s / 6.00s</span><span id="blabel"></span></div>
  </div>

  <h2 data-zh="03 · 逐图分镜与提示词" data-en="03 · Storyboard and prompts by image">03 · 逐图分镜与提示词</h2>
  <p class="note" data-zh="每条 Prompt 可直接给图生视频模型，也可作为代码动效层的动作规格；固定机位、白底与线稿保护、禁新增物件/文字/发光/蓝色扩散。01 附按分镜编排合成的 6 秒小样与五拍对比。"
     data-en="Each prompt is usable directly for image-to-video or as a spec for a code-driven motion layer: locked camera, white background and line-art protection, no new objects/text/glow/blue spread. Image 01 includes the beat-composited 6s sample and a five-beat comparison strip.">每条 Prompt 可直接给图生视频模型，也可作为代码动效层的动作规格；固定机位、白底与线稿保护、禁新增物件/文字/发光/蓝色扩散。01 附按分镜编排合成的 6 秒小样与五拍对比。</p>
  <div class="cards" id="cards"></div>

  <h2 data-zh="04 · 验收与证据" data-en="04 · Acceptance and evidence">04 · 验收与证据</h2>
  <p class="note" data-zh="计划层 40/40 通过；成片层以 01 小样验证。全帧幅度仅作参考，不作阈值——生成式主体层持续重绘会主导整帧差，分镜验收看「规划区域是否在计划时间参与」与到达顺序。"
     data-en="Plan layer: 40/40 pass; footage layer verified on the 01 sample. Full-frame amplitude is reference only, not a threshold — the generative subject layer dominates it. Storyboard acceptance checks planned-region participation in its planned window and arrival order.">计划层 40/40 通过；成片层以 01 小样验证。全帧幅度仅作参考，不作阈值——生成式主体层持续重绘会主导整帧差，分镜验收看「规划区域是否在计划时间参与」与到达顺序。</p>
  <div class="metrics" id="metrics"></div>
  <div class="card" id="samplesCard">
    <h3 data-zh="三张分镜小样（01 水平 / 05 垂直 / 10 闭环）" data-en="Three beat samples (01 horizontal / 05 vertical / 10 loop)">三张分镜小样（01 水平 / 05 垂直 / 10 闭环）</h3>
    <div id="sampleTable"></div>
    <p class="note" style="margin:14px 0 0;font-size:11px" data-zh="成片：charts/motion/semantic/01|05|10-分镜小样.gif；总览：动态验收-分镜小样.gif；对比：分镜小样-三图四拍对比.png。05 / 10 主体层由默认 768P 视频模型生成，动作偏弱（首尾差 2.8% / 2.1%），主事件由代码电力层承担，未冒充「主体动作达标」。"
       data-en="Footage: 01|05|10-分镜小样.gif; overview: 动态验收-分镜小样.gif; grid: 分镜小样-三图四拍对比.png. The 05/10 subject layers came from the default 768P video model and are weak (first/last 2.8% / 2.1%); code power layers carry the main events — not reported as passing subject-action checks.">成片：charts/motion/semantic/01|05|10-分镜小样.gif；总览：动态验收-分镜小样.gif；对比：分镜小样-三图四拍对比.png。05 / 10 主体层由默认 768P 视频模型生成，动作偏弱（首尾差 2.8% / 2.1%），主事件由代码电力层承担，未冒充「主体动作达标」。</p>
  </div>

  <div class="charts">
    <div class="card">
      <h3 data-zh="规划区域参与率（代码层逐帧差）" data-en="Planned ROI participation (code-layer step diff)">规划区域参与率（代码层逐帧差）</h3>
      <div class="bars" id="bars"></div>
      <p class="note" style="margin:14px 0 0;font-size:11px" data-zh="有效事件阈值 0.12；4/4 达标。阈值未放宽，首轮底部电路线 0.110 未达标时是加强通电状态到 0.144。"
         data-en="Effective-event threshold 0.12; 4/4 pass. Threshold unchanged: bottom circuits first measured 0.110, so the energizing state was strengthened to 0.144.">有效事件阈值 0.12；4/4 达标。阈值未放宽，首轮底部电路线 0.110 未达标时是加强通电状态到 0.144。</p>
    </div>
    <div class="card">
      <h3 data-zh="待成片验收项（Q3 未完成部分）" data-en="Footage-layer checks still pending (Q3)">待成片验收项（Q3 未完成部分）</h3>
      <ul class="olist" id="pending"></ul>
    </div>
  </div>
  <p class="paths" id="paths"></p>

  <footer>
    <span data-zh="来源：Kimi k3.1-pro（Round 3）· brief 与原始回答已归档 · 本页为单文件离线预览，支持 ?lang=en / ?theme=dark"
          data-en="Source: Kimi k3.1-pro (Round 3) · brief and raw answer archived · single-file offline preview, supports ?lang=en / ?theme=dark">来源：Kimi k3.1-pro（Round 3）· brief 与原始回答已归档 · 本页为单文件离线预览，支持 ?lang=en / ?theme=dark</span>
  </footer>
</div>

<script id="sbdata" type="application/json">__SB_DATA__</script>
<script>
(function(){
  const D = JSON.parse(document.getElementById('sbdata').textContent);
  const q = new URLSearchParams(location.search);
  let lang = q.get('lang') === 'en' ? 'en' : 'zh';
  let theme = q.get('theme') === 'dark' ? 'dark' : 'light';
  const T = (el) => lang === 'en' ? el.dataset.en : el.dataset.zh;
  const esc = (s) => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const L = (zh, en) => lang === 'en' ? en : zh;
  const layerKeys = (s) => ['主体','电力','次级','静止'].filter(k => s.indexOf(k) >= 0);
  const layerLab = (k) => ({'主体':L('主体','Subject'),'电力':L('电力','Power'),'次级':L('次级','Secondary'),'静止':L('静止','Hold')}[k]);
  const layerCls = (s) => s.indexOf('电力') >= 0 ? 'l-power' : (s.indexOf('主体') >= 0 ? 'l-main' : (s.indexOf('次级') >= 0 ? 'l-sec' : 'l-hold'));
  // 英文拍名取 Kimi prompt 的第一条「动作句」，跳过固定机位套话 Locked camera.
  const actionSegs = (p) => p.split('. ').map(s => s.trim()).filter(s => s && s !== 'Locked camera');
  const beatName = (b) => lang === 'en' ? actionSegs(b.prompt)[0].replace(/\.$/,'').slice(0, 62) : b.beat;
  const firstSentence = (b) => actionSegs(b.prompt).slice(0,2).join('. ').replace(/\.?$/,'') + '.';

  function applyI18n(){
    document.documentElement.lang = lang === 'en' ? 'en' : 'zh-CN';
    document.querySelectorAll('[data-zh][data-en]').forEach(el => {
      if (el.tagName !== 'BUTTON') el.textContent = T(el);
    });
    document.getElementById('langBtn').textContent = lang === 'en' ? '中文' : 'EN';
    document.getElementById('themeBtn').textContent = theme === 'dark' ? L('日间','Light') : L('夜间','Dark');
    document.getElementById('playBtn').textContent = T(document.getElementById('playBtn'));
    render();
  }
  function applyTheme(){
    document.documentElement.dataset.theme = theme;
    document.getElementById('themeBtn').textContent = theme === 'dark' ? L('日间','Light') : L('夜间','Dark');
  }

  function badges(){
    const b = [
      ['10', L('张概念视觉','concept visuals')], ['40', 'Beat'], ['6s', L('单次不循环','single play')],
      ['91', L('帧 / 15fps','frames / 15fps')], ['720×405', L('小样规格','sample spec')],
      ['3', L('张分镜小样已验收','beat samples verified')],
      [L('模型','model'), 'kimi-code/k3.1-pro'], [L('机位','camera'), L('固定','locked')]
    ];
    document.getElementById('badges').innerHTML = b.map(([k,v]) => `<span class="badge"><b>${esc(k)}</b> ${esc(v)}</span>`).join('');
  }

  function structure(){
    const b1 = D.beats.filter(b => b.image === '01');
    document.getElementById('axis').innerHTML = [0,1.2,3.2,5.2,6].map(t =>
      `<span class="tick" style="left:${(t/6*100).toFixed(2)}%">${t.toFixed(1)}s</span>`).join('');
    document.getElementById('bands').innerHTML = b1.map((b,i) =>
      `<div class="band ${i===1?'e':''} ${i===3?'f':''}">${esc(b.t0.toFixed(1))}–${esc(b.t1.toFixed(1))}s<br>${esc(beatName(b))}</div>`).join('');
    const ch = [
      L('风轮转 90°','Rotor 90°'), L('西段管路','West pipe'), L('东段管路','East pipe'),
      L('底部电路线','Bottom circuits'), L('城市端响应','City response')
    ];
    document.getElementById('chain').innerHTML = ch.map((x,i) =>
      `<span>${esc(x)}</span>${i<ch.length-1?'<em>→</em>':''}`).join('');
    const o = D.footage.onsets_sec;
    const keys = [['rotor',L('风轮','Rotor')],['west_pipe',L('西段','West')],['east_pipe',L('东段','East')],
                  ['bottom_lines',L('底部','Bottom')],['city',L('城市','City')]];
    document.getElementById('onsets').innerHTML = keys.map(([k,l]) =>
      `<span class="dot ${k==='rotor'?'ro':''}" style="left:${(o[k]/6*100).toFixed(1)}%" data-l="${esc(l)} ${o[k].toFixed(2)}s"></span>`).join('');
  }

  function matrix(){
    document.getElementById('ruler').innerHTML = [0,1.2,3.2,5.2,6].map(t =>
      `<span style="left:${(t/6*100).toFixed(2)}%">${t.toFixed(1)}s</span>`).join('');
    document.getElementById('matrix').innerHTML = Object.keys(D.images).sort().map(iid => {
      const bs = D.beats.filter(b => b.image === iid);
      const cells = bs.map(b =>
        `<button class="beat ${layerCls(b.layer)}" data-beat="${b.id}" data-t0="${b.t0}" data-t1="${b.t1}" style="flex:${(b.t1-b.t0).toFixed(3)}">
           <span class="bl">${layerKeys(b.layer).map(layerLab).join(' + ')}</span>
           <span class="bn">${esc(beatName(b))}</span></button>`).join('');
      return `<div class="mrow"><div class="mthumb"><img src="${D.assets[iid]}" alt=""></div><div class="mtrack">${cells}</div></div>`;
    }).join('');
    document.querySelectorAll('.beat').forEach(el => el.onclick = () => {
      const id = el.dataset.beat;
      const target = document.getElementById('beat-' + id);
      if (target) { target.scrollIntoView({behavior:'smooth', block:'center'});
        target.style.outline = '2px solid var(--accent)';
        setTimeout(() => target.style.outline = '', 1600); }
    });
  }

  function cards(){
    document.getElementById('cards').innerHTML = Object.keys(D.images).sort().map(iid => {
      const info = D.images[iid];
      const bs = D.beats.filter(b => b.image === iid);
      const lines = bs.map(b => `<div class="bline" id="beat-${b.id}">
          <div class="bmeta"><b>${esc(b.id)}</b>${b.t0.toFixed(1)}–${b.t1.toFixed(1)}s<br>${esc(layerKeys(b.layer).map(layerLab).join(' + '))}<br>${esc(b.camera)}</div>
          <div><p class="btxt">${esc(lang==='en'?firstSentence(b):b.zh)}</p><p class="prompt">${esc(b.prompt)}</p></div></div>`).join('');
      let extra = '';
      if (iid === '01' && D.sample_gif) {
        extra = `<div class="extra">
          <div class="gifwrap"><img src="${D.sample_gif}" alt=""></div>
          <p class="cap">${esc(L('01 分镜小样 · 6 秒单次 GIF：主体风轮 + 西段/东段通电 + 底部电路线 + 城市响应 + 终态冻结','01 storyboard sample · 6s single-play GIF: rotor + west/east energizing + bottom circuits + city response + terminal hold'))}</p>
          <div class="gifwrap"><img src="${D.compare}" alt=""></div>
          <p class="cap">${esc(L('五拍对比（0.6 / 2.2 / 3.8 / 4.8 / 5.6s）：上排生成式主体层小样，下排分镜合成；图内零文字','Five-beat comparison (0.6 / 2.2 / 3.8 / 4.8 / 5.6s): generative subject layer above, beat composite below; no text inside image'))}</p>
        </div>`;
      }
      return `<div class="icard ${iid==='01'?'wide':''}" id="img-${iid}">
        <div class="ihead"><span class="idchip">${iid}</span><span class="ititle">${esc(lang==='en'?D.en_part[iid]:info['部件'])}</span></div>
        <p class="isem">${esc(lang==='en'?firstSentence({prompt:bs[0].prompt}):info['语义'])}</p>
        ${iid==='01'?'':`<img class="ishot" src="${D.assets[iid]}" alt="">`}
        <div class="blist">${lines}</div>${extra}</div>`;
    }).join('');
  }

  function metrics(){
    const f = D.footage, p = D.plan;
    const m = [
      ['40 / 40', L('计划层 Beat 校验通过','plan-layer beats pass')],
      [f.participation_rate === 1 ? '4 / 4' : f.participation_rate, L('规划区域按时间参与','planned ROIs active in window')],
      [f.onset_order_ok ? L('通过','PASS') : L('未通过','FAIL'), L('主体→路径→终点→次级顺序','causal onset order')],
      [f.front_trend.west.trend.toFixed(2) + ' / ' + f.front_trend.east.trend.toFixed(2),
        L('西段 / 东段波前单调','west / east front monotonicity')],
      [f.off_path_growth_new_blue.toFixed(5), L('路径外新增蓝像素','new blue off path')],
      [f.terminal_hold.mean_frame_diff.toFixed(3), L('末段逐帧差（冻结）','terminal hold frame diff')],
      [p.cross_image_prompt_jaccard.max.toFixed(3), L('跨图 Prompt 最大 Jaccard','max cross-image prompt Jaccard')],
      ['+' + (f.cumulative_gain_vs_single_layer_ref*100).toFixed(1) + '%', L('相对单层通电波的幅度（参考）','amplitude vs single layer (ref)')]
    ];
    document.getElementById('metrics').innerHTML = m.map(([v,k]) =>
      `<div class="metric"><div class="v">${esc(v)}</div><div class="k">${esc(k)}</div></div>`).join('');
    const ps = f.planned_roi_participation;
    const names = {'west':L('西段管路','West pipe'),'east':L('东段管路','East pipe'),
                   'bottom':L('底部电路线','Bottom circuits'),'city':L('城市端响应','City response')};
    document.getElementById('bars').innerHTML = ps.map(x =>
      `<div class="bar"><span>${esc(names[x.path])}</span><span class="track"><i style="width:${Math.min(100,x.layer_diff/0.5*100).toFixed(1)}%"></i></span><span class="n">${x.layer_diff.toFixed(3)}</span></div>`).join('');
    document.getElementById('pending').innerHTML = p.pending_footage_checks.map(x =>
      `<li>${esc(x)}</li>`).join('');
    document.getElementById('paths').innerHTML = '<code>charts/motion/semantic/storyboard.json</code> · <code>分镜提示词.md</code> · <code>beat-specs.json</code> · <code>分镜计划验收.json</code> · <code>分镜小样验收[-05|-10].json</code> · <code>分镜小样预览.html</code> · <code>reviews/round3/answer-kimi.md</code> · <code>reviews/round3/convergence.md</code>';
  }

  function sampleTable(){
    const names = {'01':L('水平开放路径','Horizontal open path'),'05':L('垂直分支路径','Vertical branch path'),
                   '10':L('外圈闭环','Outer dotted loop')};
    const rows = Object.keys(D.footage_all).sort().map(iid => {
      const x = D.footage_all[iid];
      const tr = Object.values(x.front_trend).map(v => v.trend.toFixed(2)).join(' / ');
      return `<tr><td><b>${iid}</b> ${esc(names[iid])}</td><td>${x.participation_rate===1?'4 / 4':x.participation_rate}</td>
        <td>${esc(tr)}</td><td>${x.off_path_growth_new_blue.toFixed(5)}</td>
        <td>${esc(JSON.stringify(x.onsets_sec))}</td><td class="ok">${x.ok?L('通过','PASS'):L('未通过','FAIL')}</td></tr>`;
    }).join('');
    document.getElementById('sampleTable').innerHTML =
      `<table class="stable"><thead><tr>
        <th>${esc(L('图 / 编排','Image / choreography'))}</th><th>${esc(L('ROI 参与','ROI active'))}</th>
        <th>${esc(L('波前 / 覆盖趋势','Front / coverage trend'))}</th><th>${esc(L('路径外新增蓝','New blue off path'))}</th>
        <th>${esc(L('onset 顺序（秒）','Onsets (s)'))}</th><th>${esc(L('判定','Verdict'))}</th>
       </tr></thead><tbody>${rows}</tbody></table>`;
  }

  let playing = null;
  function play(){
    if (playing) { clearInterval(playing); playing = null; }
    const t0 = performance.now();
    document.getElementById('playBtn').classList.add('on');
    playing = setInterval(() => {
      const t = Math.min(6, (performance.now() - t0) / 1000);
      document.getElementById('prog').style.width = (t/6*100).toFixed(2) + '%';
      document.getElementById('tlabel').textContent = t.toFixed(2) + 's / 6.00s';
      let active = '';
      document.querySelectorAll('.beat').forEach(el => {
        const on = t >= +el.dataset.t0 && t < +el.dataset.t1;
        el.classList.toggle('live', on);
        if (on && !active) active = el.dataset.beat;
      });
      document.getElementById('blabel').textContent = active ? (L('当前拍','Active beat') + ' · ' + active) : '';
      if (t >= 6) { clearInterval(playing); playing = null;
        document.getElementById('playBtn').classList.remove('on');
        document.querySelectorAll('.beat').forEach(el => el.classList.remove('live'));
        document.getElementById('blabel').textContent = L('单次播放结束','single play finished'); }
    }, 50);
  }

  function render(){ badges(); structure(); matrix(); cards(); metrics(); sampleTable(); }

  document.getElementById('langBtn').onclick = () => { lang = lang==='en'?'zh':'en'; applyI18n(); };
  document.getElementById('themeBtn').onclick = () => { theme = theme==='dark'?'light':'dark'; applyTheme(); };
  document.getElementById('playBtn').onclick = play;
  applyTheme(); applyI18n();
})();
</script>
</body>
</html>
'''


def b64(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def thumb_png(path, width=560):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im = im.resize((width, round(width * im.height / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def strip_png(path, width=1400):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im = im.resize((width, round(width * im.height / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def main():
    sb = json.loads((SEM / "storyboard.json").read_text(encoding="utf-8"))
    plan = json.loads((SEM / "分镜计划验收.json").read_text(encoding="utf-8"))
    foot = json.loads((SEM / "分镜小样验收.json").read_text(encoding="utf-8"))
    foot5 = json.loads((SEM / "分镜小样验收-05.json").read_text(encoding="utf-8"))
    foot10 = json.loads((SEM / "分镜小样验收-10.json").read_text(encoding="utf-8"))
    data = {
        "source": sb["source"], "shot": sb["shot"],
        "images": sb["images"], "beats": sb["beats"], "en_part": EN_PART,
        "plan": plan, "footage": foot,
        "footage_all": {"01": foot, "05": foot5, "10": foot10},
        "assets": {k: thumb_png(ROOT / v) for k, v in SRC.items()},
        "sample_gif": b64(SEM / "01-分镜小样.gif", "image/gif"),
        "compare": strip_png(SEM / "01-分镜小样-四拍对比.png"),
    }
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(HTML.replace("__SB_DATA__", payload), encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}  bytes={OUT.stat().st_size:,}  beats={len(data['beats'])}"
          f"  assets={len(data['assets'])}")


if __name__ == "__main__":
    main()
