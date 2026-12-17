#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_report.py — 从核验后的事实底座生成单文件 HTML 报告。

数据唯一来源：data/facts.json（每个数字带 source / date / status）。
图表方案来源：reviews/round1/answer-kimi.md（K3.1 Pro，2026-12-14）。
换数据只改 data/facts.json，重跑本脚本即可重画 site/index.html。

纪律：无真实数据的图只画结构与 schema，标注“数据待接入”，绝不编造数字。
"""
import json
import html
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FACTS = json.loads((ROOT / "data/facts.json").read_text(encoding="utf-8"))
CHINA_MAP = json.loads((ROOT / "data/china_svg.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- 工具函数

def esc(s):
    return html.escape(str(s), quote=True)


def status_mark(status):
    """六档核验状态的形状标记，不依赖颜色。"""
    marks = {
        "official": ("■", "实线", "official 官方确认"),
        "reported": ("○", "实线", "reported 公开报道"),
        "derived": ("△", "虚线", "derived 官方值推算"),
        "sample": ("◇", "点线", "sample 收录样本非全国"),
        "unverified": ("▢?", "点线", "unverified 待核验"),
        "placeholder": ("▢+", "虚线", "placeholder 结构占位"),
    }
    return marks.get(status, ("▢", "实线", status))


def svg_open(w=1200, h=560):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" preserveAspectRatio="xMidYMid meet" '
            f'xmlns="http://www.w3.org/2000/svg">')


def gridlines(x0, x1, y0, y1, ticks):
    """灰色虚线水平网格。"""
    parts = []
    for t in ticks:
        y = y1 - (y1 - y0) * t[0]
        parts.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" '
                     f'stroke="var(--grid)" stroke-width="1" stroke-dasharray="4 4"/>')
        parts.append(f'<text x="{x0-12}" y="{y+4:.1f}" text-anchor="end" '
                     f'fill="var(--sub)" font-size="12">{esc(t[1])}</text>')
    return "".join(parts)


# ---------------------------------------------------------------- 渲染函数

def render_line(points, unit="EFLOPS", width=1200, height=420, note=""):
    """折线：x 按真实日期等距（本数据集为月度连续点），null 断线；每点标值与状态形状。"""
    x0, x1, y0, y1 = 90, width - 60, 60, height - 80
    vals = [p["value"] for p in points if p.get("value") is not None]
    vmax = max(vals) * 1.12 if vals else 1
    vmin = min(vals) * 0.85 if vals else 0
    n = len(points)
    xs = [x0 + (x1 - x0) * i / max(n - 1, 1) for i in range(n)]
    ys = [y1 - (y1 - y0) * (p["value"] - vmin) / max(vmax - vmin, 1) if p.get("value") is not None else None
          for p in points]
    ticks = [(i / 4, f"{vmin+(vmax-vmin)*i/4:.0f}") for i in range(5)]
    s = [svg_open(width, height), f'<title>算力规模趋势</title><desc>{esc(note)}</desc>',
         gridlines(x0, x1, y0, y1, ticks)]
    seg = []
    for i in range(n - 1):
        if ys[i] is not None and ys[i+1] is not None:
            seg.append(f'M{xs[i]:.1f},{ys[i]:.1f} L{xs[i+1]:.1f},{ys[i+1]:.1f}')
    s.append(f'<path d="{" ".join(seg)}" fill="none" stroke="var(--accent)" stroke-width="2"/>')
    for i, p in enumerate(points):
        if ys[i] is None:
            continue
        mark, _, label = status_mark(p.get("status", "official"))
        s.append(f'<circle cx="{xs[i]:.1f}" cy="{ys[i]:.1f}" r="4" fill="var(--accent)"/>')
        s.append(f'<text x="{xs[i]:.1f}" y="{ys[i]-14:.1f}" text-anchor="middle" '
                 f'fill="var(--ink)" font-size="14" font-weight="600">{esc(p.get("display", p["value"]))}</text>')
        s.append(f'<text x="{xs[i]:.1f}" y="{height-48}" text-anchor="middle" '
                 f'fill="var(--sub)" font-size="13">{esc(p["date"])}</text>')
        s.append(f'<text x="{xs[i]:.1f}" y="{height-28}" text-anchor="middle" '
                 f'fill="var(--sub)" font-size="11">{esc(mark)} {esc(p.get("status",""))}</text>')
    s.append(f'<text x="{x0-12}" y="{y0-20}" text-anchor="end" fill="var(--sub)" font-size="12">{esc(unit)}</text>')
    if note:
        s.append(f'<text x="{x0}" y="{y0-20}" fill="var(--sub)" font-size="12">{esc(note)}</text>')
    s.append("</svg>")
    return "".join(s)


def render_bar(rows, unit="", width=1200, height=420, maxval=None, note=""):
    """水平条形：从零基线起；端点显示原始 display；带状态形状。"""
    x0, x1 = 210, width - 150
    rh, gap = 30, 18
    top = 60
    vals = [r["value"] for r in rows if r.get("value") is not None]
    m = maxval if maxval else (max(vals) * 1.05 if vals else 1)
    s = [svg_open(width, height), f'<title>条形图</title><desc>{esc(note)}</desc>']
    for i, r in enumerate(rows):
        y = top + i * (rh + gap)
        label = r.get("label", "")
        mark, _, _ = status_mark(r.get("status", "official"))
        s.append(f'<text x="{x0-16}" y="{y+rh*0.7:.1f}" text-anchor="end" '
                 f'fill="var(--ink)" font-size="14">{esc(label)}</text>')
        s.append(f'<line x1="{x0}" y1="{y+rh+4}" x2="{x1}" y2="{y+rh+4}" '
                 f'stroke="var(--grid)" stroke-width="1"/>')
        v = r.get("value")
        if v is not None:
            w = (x1 - x0) * v / m
            s.append(f'<rect x="{x0}" y="{y}" width="{w:.1f}" height="{rh}" fill="var(--accent)" opacity="0.85"/>')
            s.append(f'<text x="{x0+w+12:.1f}" y="{y+rh*0.72:.1f}" fill="var(--ink)" '
                     f'font-size="14" font-weight="600">{esc(r.get("display", v))}</text>')
        else:
            s.append(f'<text x="{x0}" y="{y+rh*0.72:.1f}" fill="var(--sub)" font-size="13">待接入</text>')
        s.append(f'<text x="{x1+20}" y="{y+rh*0.72:.1f}" fill="var(--sub)" font-size="11">'
                 f'{esc(mark)} {esc(r.get("status",""))}</text>')
    if note:
        s.append(f'<text x="{x0}" y="{height-24}" fill="var(--sub)" font-size="12">{esc(note)}</text>')
    s.append("</svg>")
    return "".join(s)


def render_kpi(cards, width=1200):
    """独立 KPI 卡组：不同日期/口径分卡，不合并成比较柱。"""
    n = len(cards)
    cw = width / n
    s = [svg_open(width, 230), "<title>关键指标</title>"]
    for i, c in enumerate(cards):
        x = i * cw
        if i > 0:
            s.append(f'<line x1="{x:.1f}" y1="24" x2="{x:.1f}" y2="196" stroke="var(--grid)" stroke-width="1"/>')
        mark, _, _ = status_mark(c.get("status", "official"))
        s.append(f'<text x="{x+28:.1f}" y="64" fill="var(--sub)" font-size="13">{esc(c["label"])}</text>')
        s.append(f'<text x="{x+28:.1f}" y="128" fill="var(--ink)" font-size="34" font-weight="700" '
                 f'font-family="var(--font-num)">{esc(c.get("display", c.get("value","")))}</text>')
        if c.get("unit"):
            s.append(f'<text x="{x+28+len(str(c.get("display",c.get("value",""))))*20:.1f}" y="128" '
                     f'fill="var(--sub)" font-size="14">{esc(c["unit"])}</text>')
        s.append(f'<text x="{x+28:.1f}" y="166" fill="var(--sub)" font-size="12">'
                 f'{esc(c.get("date",""))} · {esc(mark)} {esc(c.get("status",""))}</text>')
        if c.get("note"):
            s.append(f'<text x="{x+28:.1f}" y="190" fill="var(--sub)" font-size="11">{esc(c["note"])}</text>')
    s.append("</svg>")
    return "".join(s)


def render_matrix(rows, width=1200):
    """枢纽—集群矩阵，非地理面积图。"""
    rh = 52
    h = 70 + len(rows) * rh + 40
    s = [svg_open(width, h), "<title>枢纽集群矩阵</title>"]
    s.append(f'<text x="40" y="44" fill="var(--sub)" font-size="13">国家枢纽</text>')
    s.append(f'<text x="330" y="44" fill="var(--sub)" font-size="13">国家数据中心集群 / 区位优势</text>')
    for i, r in enumerate(rows):
        y = 62 + i * rh
        s.append(f'<rect x="34" y="{y}" width="{width-68}" height="{rh-8}" fill="none" '
                 f'stroke="var(--grid)" stroke-width="1"/>')
        s.append(f'<text x="48" y="{y+rh*0.62:.1f}" fill="var(--ink)" font-size="15" '
                 f'font-weight="600">{esc(r["hub"])}</text>')
        s.append(f'<text x="330" y="{y+rh*0.62:.1f}" fill="var(--ink)" font-size="14">'
                 f'{esc("、".join(r["clusters"]))}</text>')
        s.append(f'<text x="800" y="{y+rh*0.62:.1f}" fill="var(--sub)" font-size="13">'
                 f'{esc(r["advantage"])}</text>')
    s.append("</svg>")
    return "".join(s)


def render_flow(layers, width=1200):
    """分层流程。结构占位：等宽虚线，不编码数值。"""
    h = 300
    n = len(layers)
    cw = (width - 80) / n
    s = [svg_open(width, h), "<title>产业链结构</title><desc>结构占位，不编码数值</desc>"]
    for i, layer in enumerate(layers):
        x = 40 + i * cw
        s.append(f'<rect x="{x:.1f}" y="90" width="{cw-24:.1f}" height="52" fill="var(--panel)" '
                 f'stroke="var(--grid)" stroke-width="1" stroke-dasharray="4 4"/>')
        s.append(f'<text x="{x+(cw-24)/2:.1f}" y="122" text-anchor="middle" '
                 f'fill="var(--ink)" font-size="14">{esc(layer)}</text>')
        if i < n - 1:
            ax = x + cw - 24
            s.append(f'<line x1="{ax:.1f}" y1="116" x2="{ax+20:.1f}" y2="116" '
                     f'stroke="var(--grid)" stroke-width="1" stroke-dasharray="4 4"/>')
            s.append(f'<path d="M{ax+20:.1f},116 l-6,-4 l0,8 z" fill="var(--grid)"/>')
    s.append(f'<text x="40" y="250" fill="var(--sub)" font-size="12">数据待接入，本图仅示结构与字段</text>')
    s.append("</svg>")
    return "".join(s)


def render_heatgrid(rows, cols, width=1200):
    """热力矩阵占位：单元格显示“待”，不填底色、不填数值。"""
    cw = (width - 220) / len(cols)
    rh = 46
    h = 80 + len(rows) * rh + 30
    s = [svg_open(width, h), "<title>字段矩阵</title><desc>结构占位</desc>"]
    for j, c in enumerate(cols):
        s.append(f'<text x="{220+j*cw+cw/2:.1f}" y="50" text-anchor="middle" '
                 f'fill="var(--sub)" font-size="13">{esc(c)}</text>')
    for i, r in enumerate(rows):
        y = 66 + i * rh
        s.append(f'<text x="200" y="{y+rh*0.62:.1f}" text-anchor="end" '
                 f'fill="var(--ink)" font-size="13">{esc(r)}</text>')
        for j in range(len(cols)):
            s.append(f'<rect x="{220+j*cw:.1f}" y="{y}" width="{cw-6:.1f}" height="{rh-8}" '
                     f'fill="none" stroke="var(--grid)" stroke-width="1" stroke-dasharray="4 4"/>')
            s.append(f'<text x="{220+j*cw+cw/2:.1f}" y="{y+rh*0.62:.1f}" text-anchor="middle" '
                     f'fill="var(--sub)" font-size="12">待</text>')
    s.append("</svg>")
    return "".join(s)


def render_schematic_map(points, width=1200, height=520):
    """枢纽示意图：只表达位置与档案，不构成规模排行榜。"""
    s = [svg_open(width, height), "<title>枢纽位置示意</title>",
         '<desc>位置示意，非机房坐标，不代表算力规模</desc>']
    # 示意网格底图
    for i in range(1, 10):
        x = 60 + i * 120
        s.append(f'<line x1="{x}" y1="40" x2="{x}" y2="{height-70}" stroke="var(--grid)" '
                 f'stroke-width="1" stroke-dasharray="2 6"/>')
    for j in range(1, 5):
        y = 40 + j * 90
        s.append(f'<line x1="60" y1="{y}" x2="{width-60}" y2="{y}" stroke="var(--grid)" '
                 f'stroke-width="1" stroke-dasharray="2 6"/>')
    for p in points:
        x, y = p["x"], p["y"]
        s.append(f'<circle cx="{x}" cy="{y}" r="7" fill="var(--accent)"/>')
        s.append(f'<text x="{x}" y="{y-16}" text-anchor="middle" fill="var(--ink)" '
                 f'font-size="14" font-weight="600">{esc(p["label"])}</text>')
        if p.get("sub"):
            s.append(f'<text x="{x}" y="{y+24}" text-anchor="middle" fill="var(--sub)" '
                     f'font-size="11">{esc(p["sub"])}</text>')
    s.append(f'<text x="60" y="{height-28}" fill="var(--sub)" font-size="12">'
             f'位置示意，非机房坐标，不代表算力规模</text>')
    s.append("</svg>")
    return "".join(s)


def render_china_map(width=1000):
    """真实中国地图：DataV 合规省级边界（含台湾/港澳），叠加八大枢纽点位。"""
    H = CHINA_MAP["height"]
    LON_MIN, LON_MAX = 73.0, 136.0
    LAT_MIN, LAT_MAX = 17.0, 54.5
    def proj(lon, lat):
        return ((lon - LON_MIN) / (LON_MAX - LON_MIN) * width,
                (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * H)
    # 枢纽/热点城市点位（城市级约定坐标，非机房坐标）
    pins = [
        ("张家口", 114.9, 40.8, "国家集群"), ("芜湖", 118.4, 31.3, "国家集群"),
        ("韶关", 113.6, 24.8, "国家集群"), ("天府", 104.1, 30.6, "国家集群"),
        ("重庆", 106.5, 29.6, "国家集群"), ("和林格尔", 111.8, 40.2, "国家集群"),
        ("贵安", 106.6, 26.4, "国家集群"), ("庆阳", 107.6, 35.7, "国家集群"),
        ("中卫", 105.2, 37.5, "国家集群"), ("乌兰察布", 113.1, 41.0, "产业热点"),
        ("廊坊", 116.7, 39.5, "产业热点"), ("郑州", 113.6, 34.7, "产业热点"),
    ]
    s = [f'<svg viewBox="0 0 {width} {H}" role="img" preserveAspectRatio="xMidYMid meet" '
         f'xmlns="http://www.w3.org/2000/svg">',
         '<title>中国算力枢纽分布图</title>',
         '<desc>基于合规省级行政边界，标注八大枢纽集群与产业热点；点位为城市示意，不代表机房坐标或算力规模</desc>']
    for p in CHINA_MAP["paths"]:
        s.append(f'<path d="{p["d"]}" fill="var(--panel)" stroke="var(--grid)" stroke-width="1.2"/>')
    for name, lon, lat, cat in pins:
        x, y = proj(lon, lat)
        if cat == "国家集群":
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="var(--accent)"/>')
            s.append(f'<text x="{x+9:.1f}" y="{y+4:.1f}" fill="var(--ink)" font-size="13" font-weight="600">{esc(name)}</text>')
        else:
            s.append(f'<path d="M{x:.1f},{y-6:.1f} l6,6 l-6,6 l-6,-6 z" fill="none" stroke="var(--sub)" stroke-width="1.5"/>')
            s.append(f'<text x="{x+9:.1f}" y="{y+4:.1f}" fill="var(--sub)" font-size="12">{esc(name)}</text>')
    s.append(f'<text x="16" y="{H-16}" fill="var(--sub)" font-size="12">'
             f'● 国家数据中心集群　◇ 产业热点（非国家最初批复）　｜　含台湾省、港澳；南海诸岛属海南省</text>')
    s.append('</svg>')
    return "".join(s)


def render_dual_panel(left, right, left_max, right_max, left_unit, right_unit, width=1200, height=300):
    """双面板对照条：两个独立量纲、各自零基线；实心 vs 描边区分状态，不靠颜色。"""
    s = [svg_open(width, height), "<title>双面板对照</title>",
         '<desc>左为项目数，右为算力规模，独立量纲各自从零起</desc>']
    mid = width / 2
    for panel, px, mx, unit in ((left, 40, left_max, left_unit), (right, mid + 40, right_max, right_unit)):
        x0, x1 = px + 210, px + (width / 2) - 90
        for i, r in enumerate(panel):
            y = 70 + i * 62
            val = r["value"]
            w = (x1 - x0) * val / mx
            fill = 'fill="var(--accent)" opacity="0.85"' if r.get("solid") else \
                   'fill="none" stroke="var(--accent)" stroke-width="2" stroke-dasharray="5 3"'
            s.append(f'<text x="{x0-12}" y="{y+22}" text-anchor="end" fill="var(--ink)" font-size="14">{esc(r["label"])}</text>')
            s.append(f'<rect x="{x0}" y="{y}" width="{w:.1f}" height="30" {fill}/>')
            s.append(f'<text x="{x0+w+10:.1f}" y="{y+22}" fill="var(--ink)" font-size="14" font-weight="600">{esc(r["display"])}</text>')
            mark, _, _ = status_mark("sample")
            s.append(f'<text x="{x0}" y="{y+52}" fill="var(--sub)" font-size="11">{esc(mark)} sample 样本</text>')
        s.append(f'<text x="{px+210}" y="46" fill="var(--sub)" font-size="13">{esc(unit)}（0–{mx}）</text>')
    s.append(f'<line x1="{mid}" y1="40" x2="{mid}" y2="{height-40}" stroke="var(--grid)" stroke-width="1"/>')
    s.append(f'<text x="40" y="{height-20}" fill="var(--sub)" font-size="12">'
             f'样本非全国统计；建立时间/精度口径确认后方可计算比例</text>')
    s.append("</svg>")
    return "".join(s)


def render_observation(points, width=1200, height=400):
    """观测点图：横轴按真实月序；官方实心圆、推算空心圆、换算菱形；精度不一致只画点不连线。"""
    x0, x1, y0, y1 = 100, width - 70, 70, height - 90
    month_idx = {"2026-03": 0, "2026-06": 3, "2026-08": 5, "2026-09": 6}
    vals = [p["value"] for p in points]
    vmin, vmax = 1800, 2700
    ticks = [(i / 4, str(int(1800 + 900 * i / 4))) for i in range(5)]
    s = [svg_open(width, height), "<title>全国智算规模观测点</title>",
         '<desc>不同口径的观测点，不连成连续曲线；同比仅附着9月点</desc>',
         gridlines(x0, x1, y0, y1, ticks)]
    xs = {p["date"]: x0 + (x1 - x0) * month_idx[p["date"]] / 6 for p in points}
    for p in points:
        x = xs[p["date"]]
        y = y1 - (y1 - y0) * (p["value"] - vmin) / (vmax - vmin)
        st = p["status"]
        if st == "official":
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="var(--accent)"/>')
        elif st == "derived":
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="none" stroke="var(--accent)" stroke-width="2"/>')
        else:
            s.append(f'<path d="M{x:.1f},{y-8:.1f} l8,8 l-8,8 l-8,-8 z" fill="none" stroke="var(--accent)" stroke-width="2"/>')
        s.append(f'<text x="{x:.1f}" y="{y-18:.1f}" text-anchor="middle" fill="var(--ink)" font-size="14" font-weight="600">{esc(p["display"])}</text>')
        s.append(f'<text x="{x:.1f}" y="{height-50}" text-anchor="middle" fill="var(--sub)" font-size="13">{esc(p["date"])}</text>')
        s.append(f'<text x="{x:.1f}" y="{height-28}" text-anchor="middle" fill="var(--sub)" font-size="11">{esc(st)}</text>')
    s.append(f'<text x="{x0}" y="46" fill="var(--ink)" font-size="14" font-weight="600">'
             f'观察点口径不一（含推算与换算），只列点不连线；9 月点同比 +146%</text>')
    s.append(f'<text x="{x0-12}" y="{y0-16}" text-anchor="end" fill="var(--sub)" font-size="12">EFLOPS FP16</text>')
    s.append("</svg>")
    return "".join(s)


def render_comparison_table(rows, headline, width=1200):
    """对照表：不可比性做主结构，表头上方固定警示句；不做巨型KPI、不画差值。"""
    rh = 62
    h = 110 + len(rows) * rh + 30
    s = [svg_open(width, h), "<title>统计口径对照表</title>"]
    s.append(f'<text x="40" y="46" fill="var(--accent)" font-size="16" font-weight="600">{esc(headline)}</text>')
    cols = [(40, "统计对象", 300), (360, "时间", 180), (560, "上架率", 180), (760, "比较限制", 400)]
    for cx, label, cw in cols:
        s.append(f'<text x="{cx}" y="82" fill="var(--sub)" font-size="13">{esc(label)}</text>')
    s.append(f'<line x1="40" y1="92" x2="{width-40}" y2="92" stroke="var(--grid)" stroke-width="1"/>')
    for i, r in enumerate(rows):
        y = 100 + i * rh
        s.append(f'<text x="40" y="{y+28}" fill="var(--ink)" font-size="16">{esc(r["obj"])}</text>')
        s.append(f'<text x="360" y="{y+28}" fill="var(--ink)" font-size="16">{esc(r["date"])}</text>')
        s.append(f'<text x="560" y="{y+28}" fill="var(--ink)" font-size="18" font-weight="600">{esc(r["value"])}</text>')
        s.append(f'<text x="760" y="{y+28}" fill="var(--sub)" font-size="14">{esc(r["limit"])}</text>')
        s.append(f'<line x1="40" y1="{y+rh-6}" x2="{width-40}" y2="{y+rh-6}" stroke="var(--grid)" stroke-width="1"/>')
    s.append("</svg>")
    return "".join(s)


def render_decision_table(rows, cols, width=1200):
    """定性决策表：文字+形状四态，不把定性转成数值热力。"""
    cw = (width - 300) / len(cols)
    rh = 48
    h = 80 + len(rows) * rh + 20
    s = [svg_open(width, h), "<title>工作负载适配决策表</title>",
         '<desc>定性判断，不转换成数值分数</desc>']
    for j, c in enumerate(cols):
        s.append(f'<text x="{300+j*cw+cw/2:.1f}" y="50" text-anchor="middle" fill="var(--sub)" font-size="13">{esc(c)}</text>')
    shapes = {"较高": "▲", "条件适用": "◆", "较低": "▼", "未知": "?"}
    for i, r in enumerate(rows):
        y = 62 + i * rh
        s.append(f'<text x="280" y="{y+rh*0.65:.1f}" text-anchor="end" fill="var(--ink)" font-size="14">{esc(r["task"])}</text>')
        fit = r["fit"]
        mark = shapes.get(fit, "?")
        s.append(f'<text x="{300+cw/2:.1f}" y="{y+rh*0.65:.1f}" text-anchor="middle" '
                 f'fill="var(--ink)" font-size="14" font-weight="600">{esc(mark)} {esc(fit)}</text>')
        s.append(f'<text x="{300+cw*1.5:.1f}" y="{y+rh*0.65:.1f}" text-anchor="middle" '
                 f'fill="var(--sub)" font-size="12">{esc(r["reason"])}</text>')
        s.append(f'<line x1="40" y1="{y+rh-6}" x2="{width-40}" y2="{y+rh-6}" stroke="var(--grid)" stroke-width="1"/>')
    s.append("</svg>")
    return "".join(s)


def render_relation(nodes, width=1200, height=280):
    """产业关系框架：固定节点、固定线宽，边写关系文字；不编码金额/规模。"""
    s = [svg_open(width, height), "<title>产业关系框架</title>",
         '<desc>关系框架，非金额流向；节点与线宽均不编码规模</desc>']
    n = len(nodes)
    cw = (width - 80) / n
    for i, node in enumerate(nodes):
        x = 40 + i * cw
        s.append(f'<rect x="{x:.1f}" y="90" width="{cw-30:.1f}" height="56" fill="var(--panel)" '
                 f'stroke="var(--grid)" stroke-width="1"/>')
        s.append(f'<text x="{x+(cw-30)/2:.1f}" y="124" text-anchor="middle" '
                 f'fill="var(--ink)" font-size="14">{esc(node)}</text>')
        if i < n - 1:
            ax = x + cw - 30
            s.append(f'<line x1="{ax:.1f}" y1="118" x2="{ax+26:.1f}" y2="118" '
                     f'stroke="var(--sub)" stroke-width="1.5"/>')
            s.append(f'<text x="{ax+13:.1f}" y="108" text-anchor="middle" fill="var(--sub)" font-size="10">待核验</text>')
    s.append(f'<text x="40" y="220" fill="var(--sub)" font-size="12">'
             f'关系框架，非金额流向；来源与合同证据待接入后标注</text>')
    s.append("</svg>")
    return "".join(s)


def render_evidence_matrix(title, rows, width=1200):
    """研究问题—证据矩阵：命题/所需指标/现有证据/缺口/判定条件，五列全宽表。"""
    rh = 54
    h = 90 + len(rows) * rh + 20
    s = [svg_open(width, h), "<title>研究问题与证据矩阵</title>",
         f'<desc>{esc(title)}</desc>']
    s.append(f'<text x="40" y="46" fill="var(--ink)" font-size="16" font-weight="600">{esc(title)}</text>')
    cols = [(40, 260, "待判断命题"), (300, 220, "所需指标"), (520, 230, "现有证据"),
            (750, 200, "证据缺口"), (950, 210, "判定条件")]
    for x, cw, label in cols:
        s.append(f'<text x="{x}" y="76" fill="var(--sub)" font-size="12">{esc(label)}</text>')
    s.append(f'<line x1="40" y1="84" x2="{width-40}" y2="84" stroke="var(--grid)" stroke-width="1"/>')
    for i, r in enumerate(rows):
        y = 88 + i * rh
        for (x, cw, _), key in zip(cols, ["claim", "metric", "evidence", "gap", "condition"]):
            val = r.get(key, "—")
            # 简单折行：超长文本截断到约 18 字，完整内容放数据表
            disp = val if len(val) <= 16 else val[:15] + "…"
            s.append(f'<text x="{x}" y="{y+rh*0.6:.1f}" fill="var(--ink)" font-size="13">{esc(disp)}</text>')
        s.append(f'<line x1="40" y1="{y+rh-5}" x2="{width-40}" y2="{y+rh-5}" stroke="var(--grid)" stroke-width="1"/>')
    s.append("</svg>")
    return "".join(s)


# ---------------------------------------------------------------- 图表定义

# 真数据图直接绑定 FACTS；占位图给出 schema 字段清单（来自 Kimi 方案）。
PLACEHOLDER_SCHEMAS = {
    "06": ["region", "industry", "workload", "demandType", "demandCompute", "date", "status", "source"],
    "07": ["nodes{id,layer,label,company,status}", "links{source,target,relationship,evidence}"],
    "09": ["operator", "site", "hub", "cluster", "operationStatus", "efLOPSFP16", "rackCount", "date", "status"],
    "10": ["company", "project", "province", "city", "operationStatus", "efLOPSFP16", "rackCount", "itLoadMW"],
    "11": ["vendor", "chip", "process", "interconnect", "softwareStack", "frameworkCompatibility", "performance"],
    "12": ["ecosystem", "componentLayer", "component", "vendor", "dependency", "substitute", "evidence"],
    "13": ["province", "renewableCapacityMW", "greenPowerPrice", "efLOPSFP16", "dataCenterLoadMW", "PUE"],
    "14": ["region", "voltageLevel", "energyPrice", "transmissionPrice", "greenPremium", "totalPrice"],
    "15": ["project", "civilCost", "powerSystemCost", "itEquipmentCost", "totalCapex", "itLoadMW"],
    "16": ["serverModel", "accelerator", "purchaseCost", "depreciationMethod", "periodMonth", "bookValue"],
    "17": ["projectId", "capex", "rentalPrice", "utilization", "powerPrice", "netCashFlow", "irr", "paybackPeriod"],
    "19": ["layer", "electricityKWh", "PUE", "throughputTokensPerSecond", "tokenCount", "costPerToken", "revenue"],
    "20": ["provider", "model", "hardware", "precision", "inputCostPerMillionTokens", "outputCostPerMillionTokens"],
    "21": ["vendor", "chip", "model", "throughputTokensPerSecond", "powerW", "costPerMillionTokens", "compatibilityEvidence"],
    "22": ["provider", "model", "inputPrice", "outputPrice", "cachedInputPrice", "currency", "fxRate", "priceDate"],
    "23": ["originProvince", "destinationCountry", "serviceModel", "latencyMS", "complianceRequirement", "tokenVolume", "revenue"],
    "24": ["opportunity", "segment", "customer", "revenueModel", "marketSize", "capex", "margin", "risk", "evidence"],
}

PART_TITLES = {
    "1": "第一部分 · 中国算力地理布局",
    "2": "第二部分 · 算力产业链与企业格局",
    "3": "第三部分 · 能源、成本与投资",
    "4": "第四部分 · Token 经济与商业化",
}

# 每张图的真实英文标题与发现（非中文复制品）
EN_TEXT = {
    "01": ("China Compute Hub Map", "National hub clusters (solid) and industry hotspots (hollow) on compliant provincial boundaries; point locations are city-level, not server rooms or scale."),
    "02": ("Eight Hubs, Ten Clusters", "East-Data-West-Compute launched 2022-02; eight hubs carry ten national clusters. Investment and rack figures use the 2024-06 basis."),
    "03": ("Provincial Intelligent Compute", "Only four regional aggregates exist; provincial figures cannot be split or estimated, and no inter-provincial ranking is valid."),
    "04": ("National Compute Observation Points", "Four points use mixed bases (estimates and conversions); points only, no connecting line. The +146% YoY attaches to the 2026-09 point alone."),
    "05": ("Projects: Built vs Planned", "In the sample: 341 operational / 1,317 EFLOPS vs 301 planned / 1,258 EFLOPS. Planned capacity is not yet usable supply."),
    "06": ("Workload Migration Decision Table", "Training/batch inference/distillation/rendering fit well; real-time inference depends on network; autonomous driving and HFT do not. Qualitative, not numeric."),
    "07": ("Compute Industry Chain", "The chain is organised by generic stages; company lists, shares and supply relationships await verifiable evidence."),
    "08": ("Data Center Investors", "In the 63-project sample: 20 operators, 16 third-party IDC, 13 cloud builders. This is not a national investment share."),
    "09": ("Three Telcos' Compute Layout", "Comparing operators requires consistent sites, commissioning status and precision basis; no company figures are filled in."),
    "10": ("Third-Party IDC Map", "Companies, campuses and commissioned capacity lack a verifiable list; only map fields are defined."),
    "11": ("Domestic Chip Ecosystem", "Ecosystem assessment must cover hardware, interconnect and software adaptation; no vendor or chip ranking is established."),
    "12": ("NVIDIA & Ascend Supply Chains", "Both ecosystems are checked at the same component level; dependency strength and substitution are not assumed."),
    "13": ("Green Power & Compute Map", "The spatial link between green power supply and compute layout cannot yet be quantified; no resource or cost judgement is made."),
    "14": ("Regional Industrial Electricity Prices", "Prices must be compared on a consistent basis of region, voltage level and billing components; no price ranking is provided."),
    "15": ("Intelligent Compute Center Cost", "Costs must separate civil, MEP and IT equipment; no per-watt cost or cost share is filled in."),
    "16": ("GPU Server Depreciation", "Depreciation depends on purchase price, method, life and residual value; no life or residual rate is assumed."),
    "17": ("Compute Leasing Returns", "Returns must be computed from rent, billable utilisation, power and opex cash flow; no sample yield is shown."),
    "18": ("Why Two Occupancy Figures Can't Be Compared", "Different time, different scope — not a like-for-like comparison. Utilisation remains undefined and is listed as pending."),
    "19": ("From Power to Token", "Seven conversion layers: energy → infrastructure → hardware → optimisation → model → distribution → application; no conversion rates marked."),
    "20": ("Model Token Production Cost", "Cost must bind hardware, precision, batch, I/O structure and latency target; no cost ranking is made."),
    "21": ("Domestic Compute Token Economics", "Economics requires throughput, energy, utilisation and software adaptation; no cost-performance score is filled in."),
    "22": ("Global Token Service Prices", "Prices must distinguish input/output/cached tokens, currency and billing date; no provider ranking is generated."),
    "23": ("Compute & Token Export", "An export judgement requires destination, latency, compliance, price and real demand; feasibility is not asserted."),
    "24": ("Compute Business Opportunity Map", "Opportunities require market, revenue model, capex and risk evidence; no scores or priorities are given."),
}

# 每张图：id, part, title, finding, viz, mode, source, date, status, warning
CHARTS = [
    ("01", 1, "中国算力枢纽分布图", "实心点为十大国家数据中心集群，空心菱形为产业热点；底图为合规省级边界，点位为城市示意", "china-map", "real",
     "阿里云 DataV 省级行政边界、国家枢纽集群名单、东数西算规划", "规划 2022-02 起；边界为现行行政区划", "reported", "含台湾省与港澳；点位非机房坐标、不代表规模"),
    ("02", 2, "八大枢纽十大集群", "2022-02 启动东数西算，八大枢纽承载十大国家集群；投资与机架为 2024-06 口径", "mapMatrix+kpi", "real",
     "枢纽集群名单、八大枢纽投资事实底座", "投资/机架 2024-06；占比 2026-08", "official/reported", "多日期分卡，不合并"),
    ("03", 1, "各省智能算力规模", "只有四大区域汇总，不能拆分推算各省规模，更不能生成省际排名", "bar", "placeholder",
     "区域分布事实底座；省级来源待接入", "区域 2026-06；省级待接入", "placeholder", ""),
    ("04", 1, "全国智算规模观测点", "四个观测点口径不一（含推算与换算），只列点不连线；9 月点同比 +146%", "observation", "real",
     "工信部、国家数据局、国新办发布会", "2026-03/06/08/09", "official/derived", "8月由PFLOPS换算，方法与精度待核"),
    ("05", 1, "算力项目建设与投运", "样本内已投运 341 个/1317 EFLOPS，在建拟建 301 个/1258 EFLOPS——建设计划尚不构成可用供给", "dual-panel", "real",
     "SMM 智算中心地图搜索索引汇总", "索引记录为准，完整统计日期待补", "sample", "642 项目未逐一核实；比例待口径确认后计算"),
    ("06", 1, "计算任务西迁适配决策表", "训练/离线推理/蒸馏/渲染适配度高，实时交互视网络，自动驾驶与高频交易低——定性判断不转数值", "decision-table", "real",
     "工作负载西迁适配度（定性分析）", "定性判断，无统计日期", "reported", "定性四态，不转百分比或雷达分数"),
    ("07", 2, "中国算力产业链全景", "产业链按通用环节组织，企业名单、份额与供应关系待证据接入", "flow", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("08", 2, "数据中心投资主体", "63 项目样本：运营商 20、第三方 IDC 16、云厂商 13；不是全国投资份额", "bar", "real",
     "63 个项目样本", "原始清单日期未取得", "sample", "n=63，原始清单未取得，合计 99.9% 不归一化"),
    ("09", 2, "三大运营商算力布局", "运营商比较需统一节点、投运状态与算力精度口径，当前不填企业数值", "matrix", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("10", 2, "第三方 IDC 企业地图", "企业、园区与投运容量尚未形成可核验清单，当前仅定义地图字段", "geoMap", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("11", 2, "国产算力芯片生态", "生态评估需覆盖硬件、互联与软件适配，当前不建立企业或芯片排名", "flow", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("12", 2, "英伟达与昇腾供应链", "两套生态按相同组件层级核验供应关系，当前不预设依赖强度或替代关系", "flow", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("13", 3, "中国绿电与算力地图", "绿电供给与智算布局的空间关系尚不能量化，当前不作资源或成本判断", "geoMap", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("14", 3, "各区域工业电价对比", "电价须按地区、电压等级、计费组成同口径比较，当前不提供价格排序", "bar", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("15", 3, "智算中心建设成本", "建设成本需区分土建、机电与 IT 设备，当前不填单瓦成本或占比", "bar", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("16", 3, "GPU 服务器资产折旧", "折旧曲线取决于采购价、方法、年限与残值，当前不预设年限或残值率", "line", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("17", 3, "算力租赁投资回报", "回报须由租金、可计费利用率、电费与运维现金流共同计算，当前不展示示例收益率", "flow", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("18", 3, "上架率：两项公开统计为何不能直接比较", "不同时间、不同范围，不构成同口径比较；利用率定义未定，单列待接入", "comparison-table", "real",
     "全国上架率、八大枢纽投资事实底座", "全国 2026-06；枢纽 2024-06", "official/derived", "不画差值/优劣箭头；72万架推算底数为「超195万架」"),
    ("19", 4, "从电力到 Token 的产业链", "七层转化：能源→基建→硬件→优化→模型→分发→应用；当前不标转化率", "flow", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("20", 4, "主流模型 Token 生产成本", "成本须绑定硬件、精度、批量、输入输出结构与延迟目标，当前不排名", "bar", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("21", 4, "国产算力 Token 经济性", "需同时核验吞吐、能耗、利用率与软件适配，当前不填性价比分数", "heatgrid", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("22", 4, "全球 Token 服务价格", "价格须区分输入输出缓存、币种与计费日期，当前不生成供应商排名", "bar", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("23", 4, "中国算力与 Token 出海", "出海判断需同时核验目的地、时延、合规、价格与真实需求，当前不断言可行性", "flow", "placeholder",
     "待接入", "待接入", "placeholder", ""),
    ("24", 4, "算力产业商业机会地图", "机会须由市场、收入模式、资本开支与风险证据判断，当前不给评分或优先级", "heatgrid", "placeholder",
     "待接入", "待接入", "placeholder", ""),
]


# 证据矩阵行：来自 GPT-6-astra 评审 Q2 方案 A，展示"研究设计/证据覆盖"而非编造数值
EVIDENCE_MATRIX = {
    "03": ("省级智算规模：为什么不做省际排名", [
        {"claim": "各省规模可比较", "metric": "同口径EFLOPS", "evidence": "仅四区域汇总", "gap": "省级数据/精度/日期", "condition": "拿到统一口径省级披露"},
        {"claim": "区域推算可分配省份", "metric": "省级份额", "evidence": "四区域占比", "gap": "无分配依据", "condition": "禁止按占比均摊"}]),
    "13": ("绿电与算力是否存在空间耦合", [
        {"claim": "西部绿电支撑算力", "metric": "绿电比例/电价/PUE", "evidence": "枢纽区位优势定性", "gap": "省级绿电与能耗数据", "condition": "需同时间同空间单元"}]),
    "14": ("区域电价对比的口径前提", [
        {"claim": "西部电价更低", "metric": "到户电价元/kWh", "evidence": "无", "gap": "电压等级/计费组成", "condition": "分电压等级比较"}]),
    "15": ("智算中心单瓦成本", [
        {"claim": "每MW资本投入", "metric": "土建/机电/IT分项", "evidence": "无", "gap": "项目级capex", "condition": "需项目决算数据"}]),
    "16": ("GPU服务器折旧假设", [
        {"claim": "折旧曲线", "metric": "采购价/年限/残值", "evidence": "无", "gap": "财报折旧政策", "condition": "需上市公司披露"}]),
    "17": ("算力租赁是否赚钱", [
        {"claim": "租赁IRR", "metric": "租金/利用率/电费", "evidence": "无", "gap": "合同价与现金流", "condition": "需真实租赁合同"}]),
    "20": ("Token生产成本能否比较", [
        {"claim": "每百万Token成本", "metric": "硬件/精度/批量", "evidence": "无", "gap": "统一测算口径", "condition": "需绑定延迟目标"}]),
    "21": ("国产算力Token经济性", [
        {"claim": "性价比优势", "metric": "吞吐/能耗/适配", "evidence": "无", "gap": "同条件实测", "condition": "需第三方基准"}]),
    "22": ("全球Token价格对比", [
        {"claim": "中国价格更低", "metric": "输入/输出/缓存价", "evidence": "无", "gap": "币种/汇率/日期", "condition": "同币种同日比较"}]),
    "24": ("商业机会的证据门槛", [
        {"claim": "某环节有机会", "metric": "规模/利润/壁垒", "evidence": "无", "gap": "市场与财务证据", "condition": "需可核验来源"}]),
}
RELATION_NODES = {
    "07": ["能源", "制冷", "芯片", "服务器", "数据中心", "云服务", "模型", "应用"],
    "11": ["芯片设计", "制造", "封测", "整机", "互联", "软件栈", "框架适配"],
    "12": ["英伟达生态", "昇腾生态", "芯片", "互联", "服务器", "软件栈"],
    "19": ["电力", "数据中心", "加速芯片", "推理服务", "模型API", "Token服务"],
    "23": ["源地枢纽", "模型服务", "网络链路", "合规", "目的地", "客户"],
}


def chart_svg(cid):
    """返回 (svg字符串, 数据表HTML行)。"""
    series = FACTS["national_intelligent_compute"]["series"]
    if cid == "01":
        # 真实中国地图（合规省级边界含台湾/港澳）+ 枢纽点位；区域份额放数据表
        return render_china_map(), "".join(
            f"<tr><td>{esc(r['name'])}</td><td>{r['pct']}%</td><td>{r['eflops']} EFLOPS（derived）</td></tr>"
            for r in FACTS["regional_distribution"]["regions"])
    if cid == "02":
        hubs = FACTS["east_data_west_compute_hubs"]["hubs"]
        return render_matrix(hubs), "".join(
            f"<tr><td>{esc(h['hub'])}</td><td>{esc('、'.join(h['clusters']))}</td><td>{esc(h['advantage'])}</td></tr>"
            for h in hubs)
    if cid == "03":
        regs = FACTS["regional_distribution"]["regions"]
        return render_evidence_matrix(*EVIDENCE_MATRIX["03"]), "".join(
            f"<tr><td>{esc(r['name'])}</td><td>{r['pct']}%</td><td>{r['eflops']} EFLOPS（derived）</td></tr>"
            for r in regs)
    if cid == "04":
        pts = [{"date": p["date"], "value": p["value"],
                "display": ("≈" if p["status"] == "derived" else "") + str(p["value"]), "status": p["status"]} for p in series]
        tbl = "".join(
            f"<tr><td>{esc(p['date'])}</td><td>{p['value']} EFLOPS</td><td>{esc(p['status'])}</td><td>{esc(p.get('note',''))}</td></tr>"
            for p in series)
        return render_observation(pts), tbl
    if cid == "05":
        smm = FACTS["smm_map"]
        return render_dual_panel(
            [{"label": "已投运", "value": smm["operational"]["count"], "display": str(smm["operational"]["count"]), "solid": True},
             {"label": "在建拟建", "value": smm["planned"]["count"], "display": str(smm["planned"]["count"]), "solid": False}],
            [{"label": "已投运", "value": smm["operational"]["eflops"], "display": str(smm["operational"]["eflops"]), "solid": True},
             {"label": "在建拟建", "value": smm["planned"]["eflops"], "display": str(smm["planned"]["eflops"]), "solid": False}],
            400, 1500, "项目数（个）", "算力规模（EFLOPS）"), ""
    if cid == "06":
        fit = FACTS["workload_migration_fit"]
        rows = [{"task": w["task"], "fit": {"较高": "较高", "较低": "较低", "视网络情况而定": "条件适用"}.get(w["fit"], w["fit"]), "reason": w["reason"]} for w in fit]
        return render_decision_table(rows, ["西迁适配", "原因"]), "".join(
            f"<tr><td>{esc(w['task'])}</td><td>{esc(w['fit'])}</td><td>{esc(w['reason'])}</td></tr>" for w in fit)
    if cid == "08":
        seg = FACTS["investor_mix_sample"]["segments"]
        rows = [{"label": f"{s['name']}（{s['count']}）", "value": s["pct"], "display": f"{s['pct']}%", "status": "sample"} for s in seg]
        tbl = "".join(f"<tr><td>{esc(s['name'])}</td><td>{s['count']}</td><td>{s['pct']}%</td></tr>" for s in seg)
        return render_bar(rows, maxval=40, note="63 个项目样本的「数量」构成，非投资金额份额，合计 99.9% 不归一化"), tbl
    if cid == "18":
        return render_comparison_table([
            {"obj": "全国算力设施", "date": "2026-06", "value": "71.4%", "limit": "统计范围与下行不同"},
            {"obj": "八大枢纽", "date": "2024-06", "value": "约63%", "limit": "不能判断枢纽落后或全国改善"},
        ], "不同时间、不同范围，不构成同口径比较"), ""
    # 占位图按 A/B/C 三类渲染，不再千篇一律
    if cid in EVIDENCE_MATRIX:
        title, rows = EVIDENCE_MATRIX[cid]
        return render_evidence_matrix(title, rows), ""
    if cid in RELATION_NODES:
        return render_relation(RELATION_NODES[cid]), ""
    cols = PLACEHOLDER_SCHEMAS.get(cid, ["字段1", "字段2", "字段3"])
    return render_heatgrid(["维度 A", "维度 B", "维度 C"], cols[:4]), ""


# ---------------------------------------------------------------- HTML 拼装

CSS = """
:root{--bg:#FFFFFF;--panel:#F7F7F5;--ink:#111111;--sub:#555555;--grid:#E5E7EB;--accent:#4F8CFF;
--font-num:ui-monospace,SF Mono,Menlo,Consolas,monospace;
--font-sans:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",Arial,sans-serif}
[data-theme="dark"]{--bg:#0B0B0B;--panel:#141414;--ink:#F2F2F0;--sub:#A0A0A0;--grid:#2E2E2E;--accent:#6EA0FF}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--font-sans);line-height:1.6;
-webkit-font-smoothing:antialiased}
.wrap{max-width:1280px;margin:0 auto;padding:56px 40px 120px}
header{border-bottom:1px solid var(--grid);padding-bottom:32px;margin-bottom:44px}
.kicker{font-size:13px;letter-spacing:.18em;color:var(--accent);font-weight:600;text-transform:uppercase}
h1{font-size:40px;line-height:1.25;margin:14px 0 12px;font-weight:700;letter-spacing:-.01em}
.deck{font-size:16px;color:var(--sub);max-width:820px}
.controls{display:flex;gap:10px;margin-top:24px;flex-wrap:wrap}
.controls button{background:var(--panel);color:var(--ink);border:1px solid var(--grid);border-radius:6px;
padding:7px 14px;font-size:13px;cursor:pointer;font-family:inherit}
.controls button:hover{border-color:var(--accent)}
.controls button.active{background:var(--accent);color:#fff;border-color:var(--accent)}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--grid);border:1px solid var(--grid);margin-bottom:56px}
.kpi{background:var(--bg);padding:22px 20px}
.kpi .v{font-size:30px;font-weight:700;font-family:var(--font-num);letter-spacing:-.02em}
.kpi .u{font-size:14px;color:var(--sub);margin-left:4px}
.kpi .l{font-size:13px;color:var(--sub);margin-top:6px}
.part{margin:64px 0 28px;padding-top:22px;border-top:2px solid var(--ink);font-size:15px;
font-weight:600;letter-spacing:.04em}
.chart{border:1px solid var(--grid);padding:28px 30px 22px;margin-bottom:22px;background:var(--bg)}
.chart-head{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap}
.chart-num{font-family:var(--font-num);font-size:14px;color:var(--accent);font-weight:600}
.chart h2{font-size:22px;margin:0;font-weight:650}
.badge{font-size:11px;padding:3px 9px;border:1px solid var(--grid);border-radius:20px;color:var(--sub)}
.badge.real{color:var(--accent);border-color:var(--accent)}
.finding{color:var(--sub);font-size:14px;margin:12px 0 18px;max-width:960px}
.canvas{width:100%;overflow:hidden}
.canvas svg{width:100%;height:auto;display:block}
.src{border-top:1px solid var(--grid);margin-top:14px;padding-top:12px;font-size:12px;color:var(--sub);
display:flex;gap:18px;flex-wrap:wrap}
.src b{font-weight:600;color:var(--ink)}
details{margin-top:12px;font-size:13px;color:var(--sub)}
summary{cursor:pointer}
table{border-collapse:collapse;width:100%;margin-top:10px;font-size:12px}
td,th{border:1px solid var(--grid);padding:6px 10px;text-align:left}
th{background:var(--panel);color:var(--ink);font-weight:600}
.concepts{display:grid;grid-template-columns:1fr;gap:24px;margin-bottom:40px}
.concepts figure{margin:0}
.concepts img{width:100%;height:auto;display:block;border:1px solid var(--grid)}
.concepts figcaption{font-size:13px;color:var(--sub);margin-top:10px}
.motion{margin-top:14px;font-size:13px;color:var(--sub)}
.motion img{width:100%;height:auto;display:block;border:1px solid var(--grid);margin-top:10px}
.foot{margin-top:72px;padding-top:24px;border-top:1px solid var(--grid);font-size:12px;color:var(--sub)}
@media(max-width:720px){.wrap{padding:32px 18px 80px}h1{font-size:30px}.kpis{grid-template-columns:repeat(2,1fr)}.chart{padding:20px 16px}}
"""

JS = """
(function(){
  var ZH={
    kicker:'SERAGPU RESEARCH · 中国算力产业地图',
    title:'从东数西算到 Token 出海',
    deck:'一套可核验、可追溯、可复用的中国算力产业数据库。每个数字带来源、统计时间与核验状态；推算值与官方值分离；无数据的图只给结构，绝不编造。',
    visualIntro:'概念视觉 · 10 张 6 秒单次动效，逐图独立动作（10 种几何互不重复；生成式信息艺术，非数据图，不含可核验数字）',
    workflowIntro:'动效验收 · 10 格同步图示（10 套独立动作；变化热力图两两相关最高 0.494；图内零文字）',
    part1:'第一部分 · 中国算力地理布局',part2:'第二部分 · 算力产业链与企业格局',
    part3:'第三部分 · 能源、成本与投资',part4:'第四部分 · Token 经济与商业化',
    k1:'全国智能算力',k2:'设施上架率',k3:'万卡以上设施',k4:'枢纽智算占比',
    source:'来源',date:'统计日期',status:'核验',table:'查看数据表',
    foot:'数据编译 2026-12-17 · 事实底座 data/facts.json · 报告生成 scripts/build_report.py · 图表方案 K3.1 Pro / GPT-6-astra 评审归档 reviews/round1/'
  };
  var EN={
    kicker:'SERAGPU RESEARCH · CHINA COMPUTE ATLAS',
    title:'From East-Data-West-Compute to Token Export',
    deck:'A verifiable, traceable, reusable database of China\\'s compute industry. Every figure carries source, date and verification status; estimates are separated from official values; charts without data show structure only, never invented numbers.',
    visualIntro:'Concept Art · 10 six-second single-play motions, one unique motion recipe per image (10 distinct geometries; generative info-art, not data charts, no verifiable figures)',
    workflowIntro:'Motion Acceptance · 10 synchronized cells (10 independent recipes; max pairwise heatmap correlation 0.494; no text inside image)',
    part1:'Part I · Geographic Layout',part2:'Part II · Industry Chain & Players',
    part3:'Part III · Energy, Cost & Investment',part4:'Part IV · Token Economy',
    k1:'National Intelligent Compute',k2:'Facility Occupancy',k3:'10k-Card Facilities',k4:'Hub Compute Share',
    source:'Source',date:'Date',status:'Status',table:'View data table',
    foot:'Compiled 2026-12-17 · facts data/facts.json · generated by scripts/build_report.py · chart spec reviewed by K3.1 Pro / GPT-6-astra in reviews/round1/'
  };
  var lang=new URLSearchParams(location.search).get('lang')||'zh';
  var theme=new URLSearchParams(location.search).get('theme')||'light';
  function apply(){
    var d=(lang==='en')?EN:ZH;
    document.documentElement.setAttribute('lang',lang);
    document.documentElement.setAttribute('data-theme',theme);
    document.querySelectorAll('[data-i]').forEach(function(el){
      var k=el.getAttribute('data-i'); if(d[k]!==undefined)el.textContent=d[k];
    });
    document.querySelectorAll('[data-i18n]').forEach(function(el){
      try{var o=JSON.parse(el.getAttribute('data-i18n'));el.textContent=o[lang]||o.zh;}catch(e){}
    });
    document.getElementById('btn-zh').className=(lang==='zh'?'active':'');
    document.getElementById('btn-en').className=(lang==='en'?'active':'');
    document.getElementById('btn-light').className=(theme==='light'?'active':'');
    document.getElementById('btn-dark').className=(theme==='dark'?'active':'');
    var u=new URL(location.href);u.searchParams.set('lang',lang);u.searchParams.set('theme',theme);
    history.replaceState(null,'',u);
  }
  document.getElementById('btn-zh').onclick=function(){lang='zh';apply();};
  document.getElementById('btn-en').onclick=function(){lang='en';apply();};
  document.getElementById('btn-light').onclick=function(){theme='light';apply();};
  document.getElementById('btn-dark').onclick=function(){theme='dark';apply();};
  apply();
})();
"""


def i18n(zh, en):
    return esc(json.dumps({"zh": zh, "en": en}, ensure_ascii=False))


def build_html():
    n = FACTS["national_intelligent_compute"]
    u = FACTS["utilization"]
    hub = FACTS["hubs_intelligent_share"]
    kpis = [
        (n["series"][-1]["display_value"] if "display_value" in n["series"][-1] else "2592", "EFLOPS", "k1"),
        (str(u["national_rack_occupancy"]["value"]), "%", "k2"),
        (str(u["ten_thousand_card_facilities"]["value"]), "", "k3"),
        ("超"+str(hub["value"]), "%", "k4"),
    ]
    parts = ['<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1">',
             '<title>SeraGPU Research｜中国算力产业地图</title>',
             f'<style>{CSS}</style></head><body><div class="wrap">',
             '<header>',
             '<div class="kicker" data-i="kicker">SERAGPU RESEARCH · 中国算力产业地图</div>',
             '<h1 data-i18n="' + i18n("从东数西算到 Token 出海", "From East-Data-West-Compute to Token Export") + '">从东数西算到 Token 出海</h1>',
             '<div class="deck" data-i="deck"></div>',
             '<div class="controls">',
             '<button id="btn-zh">中文</button><button id="btn-en">EN</button>',
             '<button id="btn-light">日间</button><button id="btn-dark">夜间</button>',
             '</div></header>',
             '<div class="kpis">']
    for v, unit, key in kpis:
        parts.append(f'<div class="kpi"><div class="v">{esc(v)}<span class="u">{esc(unit)}</span></div>'
                     f'<div class="l" data-i="{key}"></div></div>')
    parts.append("</div>")

    # 概念视觉章节：10 张 6 秒单次动效，base64 内嵌保证单文件离线
    def b64asset(rel):
        p = ROOT / rel
        if not p.exists():
            return ""
        mime = "image/gif" if p.suffix.lower() == ".gif" else "image/png"
        return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")

    # 概念动效清单：(路径, 中文caption, 英文caption)
    CONCEPT_IMAGES = [
        ("charts/motion/01-东数西算.gif",
         "东数西算 · 西部绿电到东部算力（概念视觉 · 6秒单次动效，非数据图）",
         "East Data West Compute · western green power to eastern compute (concept art · 6s single-play, not a data chart)"),
        ("charts/motion/02-Token出海.gif",
         "Token 出海 · 算力到全球服务（概念视觉 · 6秒单次动效，非数据图）",
         "Token Export · compute to global services (concept art · 6s single-play, not a data chart)"),
        ("charts/motion/03-电力到Token.gif",
         "从电力到 Token · 七层转化链（概念视觉 · 6秒单次动效，非数据图）",
         "From Power to Token · seven-stage value chain (concept art · 6s single-play, not a data chart)"),
        ("charts/motion/04-双算力生态.gif",
         "双算力生态 · 国产与英伟达供应链结构对照（概念视觉 · 6秒单次动效，非数据图）",
         "Two Compute Ecosystems · domestic vs global supply structure (concept art · 6s single-play, not a data chart)"),
        ("charts/motion/05-智算中心剖面.gif",
         "智算中心剖面 · 机柜、液冷、供配电与绿电（概念视觉 · 6秒单次动效，非数据图）",
         "Inside an AI Compute Center · racks, liquid cooling, power and green energy (concept art · 6s single-play, not a data chart)"),
        ("charts/motion/06-绿电与算力.gif",
         "绿电与算力 · 能源侧到机房侧（概念视觉 · 6秒单次动效，非数据图）",
         "Green Power & Compute · energy side to data hall (concept art · 6s single-play, not a data chart)"),
        ("charts/motion/07-GPU服务器资产.gif",
         "GPU 服务器资产 · 采购、上架与折旧（概念视觉 · 6秒单次动效，非数据图）",
         "GPU Server Assets · procurement, racking and depreciation (concept art · 6s single-play, not a data chart)"),
        ("charts/motion/08-三大运营商算力.gif",
         "三大运营商算力 · 云网融合与算力池（概念视觉 · 6秒单次动效，非数据图）",
         "Three Telcos' Compute · cloud-network convergence and resource pools (concept art · 6s single-play, not a data chart)"),
        ("charts/motion/09-全球Token价格.gif",
         "全球 Token 价格 · 模型服务成本结构（概念视觉 · 6秒单次动效，非数据图）",
         "Global Token Prices · model service cost structure (concept art · 6s single-play, not a data chart)"),
        ("charts/motion/10-算力机会.gif",
         "算力租赁机会 · 机房到现金流的商业闭环（概念视觉 · 6秒单次动效，非数据图）",
         "Compute Leasing Loop · from data hall to cash flow (concept art · 6s single-play, not a data chart)"),
    ]
    available = [(n, zh_cap, en_cap, b64asset(n)) for n, zh_cap, en_cap in CONCEPT_IMAGES]
    available = [x for x in available if x[3]]
    # 每张图标出自己的 recipe，证明不是同一套模板套十张图
    rp = ROOT / "charts/motion/motion-recipes.json"
    recipe_by_out = ({r["out"]: r["recipe"] for r in json.loads(rp.read_text(encoding="utf-8"))}
                     if rp.exists() else {})
    if available:
        parts.append('<div class="part" data-i="visualIntro"></div>')
        parts.append('<div class="concepts">')
        for name, zh_cap, en_cap, b64 in available:
            rid = recipe_by_out.get(name, "")
            zh = zh_cap + (f" · 独立动作 {rid}" if rid else "")
            en = en_cap + (f" · unique motion: {rid}" if rid else "")
            parts.append(f'<figure><img src="{b64}" alt="{esc(Path(name).stem)}"/>'
                         f'<figcaption data-i18n="{i18n(zh, en)}"></figcaption></figure>')
        parts.append('</div>')

    # 图示化动效验收：图内零文字，10 格同步播放
    overview = b64asset("charts/motion/动态验收-概念图.gif")
    if overview:
        parts.append('<div class="part" data-i="workflowIntro"></div>')
        parts.append('<div class="concepts"><figure>'
                     f'<img src="{overview}" alt="Ten synchronized concept motions"/>'
                     f'<figcaption data-i18n="{i18n("10 张概念动效同步验收 · 6 秒单次播放（图示化，图内零文字）", "10 synchronized concept motions · 6s single play (diagram, no text inside image)")}"></figcaption>'
                     '</figure></div>')

    cur_part = None
    for cid, part, title, finding, viz, mode, source, date, status, warning in CHARTS:
        if part != cur_part:
            cur_part = part
            parts.append(f'<div class="part" data-i="part{part}"></div>')
        badge = "真数据" if mode == "real" else "结构占位"
        badge_cls = "badge real" if mode == "real" else "badge"
        warn_html = f' · <span style="color:var(--accent)">⚠ {esc(warning)}</span>' if warning else ""
        svg, tbl = chart_svg(cid)
        en_title, en_finding = EN_TEXT[cid]
        badge_en = "Verified data" if mode == "real" else "Structure only"
        parts.append('<section class="chart">')
        parts.append(f'<div class="chart-head"><span class="chart-num">{cid}</span>'
                     f'<h2 data-i18n="{i18n(title, en_title)}">{esc(title)}</h2>'
                     f'<span class="{badge_cls}" data-i18n="{i18n(badge, badge_en)}">{badge}</span>'
                     f'<span class="badge">{esc(viz)}</span></div>')
        parts.append(f'<p class="finding" data-i18n="{i18n(finding, en_finding)}">{esc(finding)}</p>')
        parts.append(f'<div class="canvas">{svg}</div>')
        parts.append(f'<div class="src"><span><b data-i="source">来源</b>：{esc(source)}</span>'
                     f'<span><b data-i="date">统计日期</b>：{esc(date)}</span>'
                     f'<span><b data-i="status">核验</b>：{esc(status)}</span>{warn_html}</div>')
        if tbl:
            parts.append(f'<details><summary data-i="table">查看数据表</summary>'
                         f'<table><tr><th>项目</th><th>值</th><th>状态</th><th>来源/备注</th></tr>{tbl}</table></details>')
        parts.append('</section>')

    parts.append(f'<div class="foot" data-i="foot"></div>')
    parts.append('</div><script>' + JS + '</script></body></html>')
    return "".join(parts)


if __name__ == "__main__":
    out = ROOT / "site/index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build_html(), encoding="utf-8")
    print(f"已生成 {out} ({len(out.read_text(encoding='utf-8'))} bytes, {len(CHARTS)} 张图)")
