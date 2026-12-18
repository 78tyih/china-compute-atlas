#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_eagle_preview.py — 生成 Eagle 验收集合的本地预览页（相对引用 GIF，图内零文字）。

单文件内置 ZH/EN 与日/夜切换 + ?lang=&theme=；GIF 与本页同目录，离线可开。
数据来自 3 份分镜小样验收 JSON 与 eagle-storyboard-result.json，不手抄第二遍。

用法：
  python3 scripts/build_eagle_preview.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEM = ROOT / "charts/motion/semantic"
OUT = SEM / "分镜小样预览.html"

TPL = r'''<!DOCTYPE html>
<html lang="zh-CN" data-theme="light"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>分镜动效验收 · Eagle</title>
<style>
:root{--bg:#f6f7f9;--panel:#fff;--ink:#14181e;--sub:#69727e;--line:#e2e6ec;--accent:#4F8CFF;--soft:#eaf0ff;--chip:#f1f3f6}
html[data-theme="dark"]{--bg:#151a20;--panel:#1b222b;--ink:#eef1f5;--sub:#9aa5b4;--line:#2b3440;--accent:#6fa0ff;--soft:#1e2b43;--chip:#232c37}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;line-height:1.6}
.wrap{max-width:1240px;margin:0 auto;padding:34px 26px 70px}
header{display:flex;justify-content:space-between;align-items:flex-start;gap:20px;border-bottom:1px solid var(--line);padding-bottom:22px}
.eyebrow{font-size:11px;letter-spacing:.16em;color:var(--sub);text-transform:uppercase;margin:0 0 9px}
h1{font-size:27px;margin:0 0 8px;font-weight:650}
.lede{font-size:13px;color:var(--sub);margin:0;max-width:760px}
.ctrl{display:flex;gap:8px;flex-shrink:0}
button{font:inherit;font-size:12px;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:7px 12px;cursor:pointer}
button:hover{border-color:var(--accent)}
h2{font-size:17px;margin:36px 0 6px;font-weight:640}
.note{font-size:12.5px;color:var(--sub);margin:0 0 18px}
.badges{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px}
.badge{font-size:11.5px;color:var(--sub);border:1px solid var(--line);background:var(--panel);border-radius:5px;padding:5px 10px}
.badge b{color:var(--ink)}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:9px;overflow:hidden}
.card .img{background:#fff;border-bottom:1px solid var(--line)}
.card img{display:block;width:100%}
.card .meta{padding:12px 14px 14px}
.card .id{font-size:11px;font-weight:700;color:#fff;background:var(--accent);border-radius:4px;padding:2px 7px;margin-right:7px}
.card .tt{font-size:12.5px;font-weight:640}
.card .ds{font-size:11px;color:var(--sub);margin:7px 0 0}
.kv{display:flex;gap:10px;flex-wrap:wrap;margin-top:9px;font-size:10.5px;color:var(--sub)}
.kv span{background:var(--chip);border-radius:4px;padding:3px 7px}
.full{margin-top:14px}
table{width:100%;border-collapse:collapse;font-size:11.5px;background:var(--panel);border:1px solid var(--line);border-radius:9px;overflow:hidden}
th{text-align:left;color:var(--sub);font-weight:600;padding:9px 12px;border-bottom:1px solid var(--line)}
td{padding:9px 12px;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}
tr:last-child td{border-bottom:0}
.ok{color:var(--accent);font-weight:650}
footer{margin-top:36px;padding-top:16px;border-top:1px solid var(--line);font-size:11.5px;color:var(--sub)}
@media(max-width:900px){.grid3{grid-template-columns:1fr}header{flex-direction:column}}
</style></head><body><div class="wrap">
<header><div>
<p class="eyebrow">China Compute Atlas / Eagle acceptance</p>
<h1 data-zh="分镜动效验收 · 3 张小样" data-en="Storyboard motion acceptance · 3 samples">分镜动效验收 · 3 张小样</h1>
<p class="lede" id="lede"></p>
<div class="badges" id="badges"></div>
</div><div class="ctrl"><button id="langBtn">EN</button><button id="themeBtn">夜间</button></div></header>

<h2 data-zh="01 · 三张分镜成片（6 秒单次 GIF）" data-en="01 · Three beat composites (6s single-play GIFs)">01 · 三张分镜成片（6 秒单次 GIF）</h2>
<p class="note" data-zh="图内零文字；白底与黑灰线稿不动，蓝色只沿既有路径逐段通电。三张分别覆盖水平开放路径、垂直分支路径、外圈闭环。"
   data-en="No text inside images; white background and line art untouched; blue energizes only along existing paths. Covers horizontal open, vertical branch and dotted-loop choreography.">图内零文字；白底与黑灰线稿不动，蓝色只沿既有路径逐段通电。三张分别覆盖水平开放路径、垂直分支路径、外圈闭环。</p>
<div class="grid3" id="cards"></div>

<h2 data-zh="02 · 同步动态验收总览" data-en="02 · Synchronized animated acceptance sheet">02 · 同步动态验收总览</h2>
<p class="note" data-zh="三格取各自源 GIF 同一帧同步播放；总览自身也是 6 秒单次不循环 GIF，能证明动画存在，而不是只有首中尾静帧。"
   data-en="Three cells play matching frames in sync; the sheet itself is a 6s single-play GIF, proving motion rather than showing only static frames.">三格取各自源 GIF 同一帧同步播放；总览自身也是 6 秒单次不循环 GIF，能证明动画存在，而不是只有首中尾静帧。</p>
<div class="card full"><div class="img"><img src="动态验收-分镜小样.gif" alt=""></div></div>

<h2 data-zh="03 · 三图四拍对比（零文字）" data-en="03 · Three-image four-beat comparison (zero text)">03 · 三图四拍对比（零文字）</h2>
<p class="note" data-zh="每行一张图，0.6 / 2.2 / 3.9 / 5.6 秒四个时刻；通电区域按因果顺序逐段点亮，末拍稳定。"
   data-en="One row per image at 0.6 / 2.2 / 3.9 / 5.6s; energized regions light up in causal order and hold at the end.">每行一张图，0.6 / 2.2 / 3.9 / 5.6 秒四个时刻；通电区域按因果顺序逐段点亮，末拍稳定。</p>
<div class="card full"><div class="img"><img src="分镜小样-三图四拍对比.png" alt=""></div></div>

<h2 data-zh="04 · 成片验收指标" data-en="04 · Footage acceptance metrics">04 · 成片验收指标</h2>
<p class="note" data-zh="在代码层 |成片 − 生成式底层| 上测事件，避免主体层持续重绘污染；全帧幅度仅作参考，不作阈值。"
   data-en="Events measured on the code layer |composite − generative base| so subject redraw cannot contaminate them; full-frame amplitude is reference only.">在代码层 |成片 − 生成式底层| 上测事件，避免主体层持续重绘污染；全帧幅度仅作参考，不作阈值。</p>
<table id="tbl"></table>
<p class="note" id="disclosure" style="margin-top:14px"></p>
<footer id="foot"></footer>
</div>
<script id="d" type="application/json">__DATA__</script>
<script>
(function(){
const D=JSON.parse(document.getElementById('d').textContent);
const q=new URLSearchParams(location.search);
let lang=q.get('lang')==='en'?'en':'zh', theme=q.get('theme')==='dark'?'dark':'light';
const L=(a,b)=>lang==='en'?b:a, esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const names={ '01':{'zh':'水平开放路径','en':'Horizontal open path','dzh':'西段 → 东段 → 底部电路线 → 城市响应','den':'west → east → bottom circuits → city'},
 '05':{'zh':'垂直分支路径','en':'Vertical branch path','dzh':'顶桥 → 竖管 → 地面分配 → 机柜响应','den':'tray → vertical pipes → floor → rack indicators'},
 '10':{'zh':'外圈闭环','en':'Outer dotted loop','dzh':'主箭头 → 外圈点线闭环一圈 → 图标响应','den':'thick arrows → one full outer loop → icons'}};
function themeUI(){document.documentElement.dataset.theme=theme;document.getElementById('themeBtn').textContent=theme==='dark'?L('日间','Light'):L('夜间','Dark');}
function render(){
 document.documentElement.lang=lang==='en'?'en':'zh-CN';
 document.querySelectorAll('[data-zh][data-en]').forEach(e=>{if(e.tagName!=='BUTTON')e.textContent=lang==='en'?e.dataset.en:e.dataset.zh;});
 document.getElementById('langBtn').textContent=lang==='en'?'中文':'EN'; themeUI();
 document.getElementById('lede').textContent=L(
  'Eagle 资源库「'+D.eagle.library+'」· 文件夹「'+D.eagle.folder+'」· ID '+D.eagle.folder_id+'。在 Eagle 左侧文件夹列表打开该文件夹即可逐张双击预览；Eagle 偏好 alwaysPlayGIF=off，双击预览才播放。',
  'Eagle library "'+D.eagle.library+'" · folder "'+D.eagle.folder+'" · ID '+D.eagle.folder_id+'. Open that folder in the Eagle sidebar and double-click any item to play; Eagle preference alwaysPlayGIF=off means playback starts on preview.');
 document.getElementById('badges').innerHTML=[
  ['4',L('项已入 Eagle','items in Eagle')],['3',L('张分镜小样','beat samples')],
  ['91',L('帧 / 15fps','frames / 15fps')],['6.07s',L('单次不循环','single play')],
  ['720×405',L('成片规格','footage spec')],[L('图内文字','Text in image'),'0']
 ].map(([k,v])=>`<span class="badge"><b>${esc(k)}</b> ${esc(v)}</span>`).join('');
 document.getElementById('cards').innerHTML=['01','05','10'].map(i=>{
  const n=names[i],r=D.reports[i];
  return `<div class="card"><div class="img"><img src="${i}-分镜小样.gif" alt=""></div>
   <div class="meta"><span class="id">${i}</span><span class="tt">${esc(lang==='en'?n.en:n.zh)}</span>
   <p class="ds">${esc(lang==='en'?n.den:n.dzh)}</p>
   <div class="kv"><span>${esc(L('ROI 参与','ROI active'))} ${r.participation_rate===1?'4/4':r.participation_rate}</span>
   <span>${esc(L('波前趋势','front trend'))} ${Object.values(r.front_trend).map(v=>v.trend.toFixed(2)).join(' / ')}</span>
   <span>${esc(L('末段冻结','terminal hold'))} ${r.terminal_hold.mean_frame_diff.toFixed(3)}</span></div></div></div>`;
 }).join('');
 const rows=['01','05','10'].map(i=>{const r=D.reports[i];
  return `<tr><td><b>${i}</b></td><td>${r.participation_rate===1?'4 / 4':r.participation_rate}</td>
   <td>${r.onset_order_ok?L('通过','PASS'):L('未通过','FAIL')}</td>
   <td>${Object.values(r.front_trend).map(v=>v.trend.toFixed(2)).join(' / ')}</td>
   <td>${r.off_path_growth_new_blue.toFixed(5)}</td>
   <td>${r.terminal_hold.mean_frame_diff.toFixed(3)}</td><td class="ok">${r.ok?L('通过','PASS'):L('未通过','FAIL')}</td></tr>`;}).join('');
 document.getElementById('tbl').innerHTML=`<thead><tr>
  <th>${esc(L('图','Image'))}</th><th>${esc(L('ROI 参与','ROI active'))}</th><th>${esc(L('onset 顺序','Onset order'))}</th>
  <th>${esc(L('波前 / 覆盖趋势','Front / coverage trend'))}</th><th>${esc(L('路径外新增蓝','New blue off path'))}</th>
  <th>${esc(L('末段逐帧差','Hold frame diff'))}</th><th>${esc(L('判定','Verdict'))}</th></tr></thead><tbody>${rows}</tbody>`;
 document.getElementById('disclosure').textContent=L(
  '如实披露：05 / 10 的生成式主体层由默认 768P 视频模型产出，首尾差仅 2.8% / 2.1%，主体动作偏弱；这两张的主事件是代码电力层的多事件因果编排，未冒充「主体动作达标」。',
  'Disclosure: 05/10 generative subject layers came from the default 768P video model with first/last difference 2.8% / 2.1% — weak subject action. Their main events are the code-layer causal power choreography, not reported as passing subject-action checks.');
 document.getElementById('foot').textContent=L(
  '来源：china-compute-atlas · 分镜方案 Kimi k3.1-pro（Round 3）· 验收 JSON：分镜小样验收.json / -05 / -10',
  'Source: china-compute-atlas · storyboard by Kimi k3.1-pro (Round 3) · acceptance JSON: 分镜小样验收.json / -05 / -10');
}
document.getElementById('langBtn').onclick=()=>{lang=lang==='en'?'zh':'en';render();};
document.getElementById('themeBtn').onclick=()=>{theme=theme==='dark'?'light':'dark';themeUI();};
render();
})();
</script></body></html>
'''


def main():
    data = {
        "eagle": json.loads((SEM / "eagle-storyboard-result.json").read_text(encoding="utf-8")),
        "reports": {
            "01": json.loads((SEM / "分镜小样验收.json").read_text(encoding="utf-8")),
            "05": json.loads((SEM / "分镜小样验收-05.json").read_text(encoding="utf-8")),
            "10": json.loads((SEM / "分镜小样验收-10.json").read_text(encoding="utf-8")),
        },
    }
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    OUT.write_text(TPL.replace("__DATA__", payload), encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}  bytes={OUT.stat().st_size:,}")


if __name__ == "__main__":
    main()
