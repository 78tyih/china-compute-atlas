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
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FACTS = json.loads((ROOT / "data/facts.json").read_text(encoding="utf-8"))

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
    "01": ("National Compute Industry Map", "Compute concentrates in the eight national hubs and the eastern coast, with 55.9% in the east; hotspot cities must be tagged separately from national cluster cities."),
    "02": ("Eight Hubs, Ten Clusters", "East-Data-West-Compute launched 2022-02; eight hubs carry ten national clusters. Investment and rack figures use the 2024-06 basis."),
    "03": ("Provincial Intelligent Compute", "Only four regional aggregates exist; provincial figures cannot be split or estimated, and no inter-provincial ranking is valid."),
    "04": ("Regional Compute Growth", "National intelligent compute rose from ~1,900 EFLOPS (2026-03) to 2,592 (2026-09); regional time series not yet connected."),
    "05": ("Project Construction & Commissioning", "The SMM index sample covers 642 projects: 341 operational, 301 planned/under construction. It cannot be extrapolated to a national total."),
    "06": ("Compute Demand Distribution", "Demand scale, industry mix and regional flows lack consistent data; only a demand matrix schema is defined for now."),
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
    "18": ("Rack Occupancy & Utilisation", "National 71.4% (2026-06) and hubs ~63% (2024-06) use different periods and scopes; they can only be disclosed separately."),
    "19": ("From Power to Token", "Seven conversion layers: energy → infrastructure → hardware → optimisation → model → distribution → application; no conversion rates marked."),
    "20": ("Model Token Production Cost", "Cost must bind hardware, precision, batch, I/O structure and latency target; no cost ranking is made."),
    "21": ("Domestic Compute Token Economics", "Economics requires throughput, energy, utilisation and software adaptation; no cost-performance score is filled in."),
    "22": ("Global Token Service Prices", "Prices must distinguish input/output/cached tokens, currency and billing date; no provider ranking is generated."),
    "23": ("Compute & Token Export", "An export judgement requires destination, latency, compliance, price and real demand; feasibility is not asserted."),
    "24": ("Compute Business Opportunity Map", "Opportunities require market, revenue model, capex and risk evidence; no scores or priorities are given."),
}

# 每张图：id, part, title, finding, viz, mode, source, date, status, warning
CHARTS = [
    ("01", 1, "全国算力产业地图", "算力集中在八大枢纽与东部沿海，55.9% 在东部；热点城市与国家队集群需分开标记", "geoMap+kpi", "real",
     "国新办发布会、枢纽集群名单、城市档案", "全国 2026-06；城市 2026-05/08/12", "official/reported/derived", "非城市排行榜"),
    ("02", 2, "八大枢纽十大集群", "2022-02 启动东数西算，八大枢纽承载十大国家集群；投资与机架为 2024-06 口径", "mapMatrix+kpi", "real",
     "枢纽集群名单、八大枢纽投资事实底座", "投资/机架 2024-06；占比 2026-08", "official/reported", "多日期分卡，不合并"),
    ("03", 1, "各省智能算力规模", "只有四大区域汇总，不能拆分推算各省规模，更不能生成省际排名", "bar", "placeholder",
     "区域分布事实底座；省级来源待接入", "区域 2026-06；省级待接入", "placeholder", ""),
    ("04", 1, "各地区算力增长趋势", "全国智算从 2026-03 约 1900 升至 2026-09 的 2592 EFLOPS；区域序列未接入", "line", "real",
     "全国智算规模趋势、庆阳增长趋势", "逐点显示", "official/derived/unverified", "庆阳趋势精度待统一"),
    ("05", 1, "算力项目建设与投运", "SMM 索引样本收录 642 个项目：已投运 341、在建拟建 301；不能外推为全国总量", "bar", "real",
     "SMM 智算中心地图搜索索引汇总", "索引记录为准，完整统计日期待补", "sample", "642 项目未逐一核实"),
    ("06", 1, "中国算力需求分布", "需求规模、行业构成与区域流向缺同口径数据，当前只定义需求矩阵", "heatgrid", "placeholder",
     "待接入", "待接入", "placeholder", ""),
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
    ("18", 3, "算力上架率与利用率", "全国 71.4%（2026-06）与八大枢纽约 63%（2024-06）统计时间范围不同，只能分别披露", "kpi", "real",
     "全国上架率、八大枢纽投资事实底座", "全国 2026-06；枢纽 2024-06", "official/derived", "禁止直接横向比较"),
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


def chart_svg(cid):
    """返回 (svg字符串, 数据表HTML行)。"""
    series = FACTS["national_intelligent_compute"]["series"]
    if cid == "01":
        hubs = FACTS["east_data_west_compute_hubs"]["hubs"]
        pts = [
            {"x": 700, "y": 130, "label": "京津冀·张家口", "sub": "京津冀枢纽"},
            {"x": 800, "y": 300, "label": "长三角·芜湖", "sub": "长三角枢纽"},
            {"x": 720, "y": 400, "label": "粤港澳·韶关", "sub": "大湾区枢纽"},
            {"x": 480, "y": 150, "label": "内蒙古·和林格尔", "sub": "内蒙古枢纽"},
            {"x": 400, "y": 340, "label": "甘肃·庆阳", "sub": "甘肃枢纽"},
            {"x": 340, "y": 250, "label": "宁夏·中卫", "sub": "宁夏枢纽"},
            {"x": 430, "y": 440, "label": "成渝·天府/重庆", "sub": "成渝枢纽"},
            {"x": 520, "y": 480, "label": "贵州·贵安", "sub": "贵州枢纽"},
        ]
        return render_schematic_map(pts), ""
    if cid == "02":
        hubs = FACTS["east_data_west_compute_hubs"]["hubs"]
        return render_matrix(hubs), "".join(
            f"<tr><td>{esc(h['hub'])}</td><td>{esc('、'.join(h['clusters']))}</td><td>{esc(h['advantage'])}</td></tr>"
            for h in hubs)
    if cid == "03":
        regs = FACTS["regional_distribution"]["regions"]
        rows = [{"label": r["name"], "value": None, "status": "placeholder"} for r in regs]
        return render_bar(rows, unit="EFLOPS", note="省级数据待接入；下方仅四大区域官方占比可参考"), "".join(
            f"<tr><td>{esc(r['name'])}</td><td>{r['pct']}%</td><td>{r['eflops']} EFLOPS（derived）</td></tr>"
            for r in regs)
    if cid == "04":
        pts = [{"date": p["date"], "value": p["value"], "display": ("≈" if p["status"]=="derived" else "")+str(p["value"]), "status": p["status"]} for p in series]
        tbl = "".join(
            f"<tr><td>{esc(p['date'])}</td><td>{p['value']} EFLOPS</td><td>{esc(p['status'])}</td><td>{esc(p.get('source', p.get('note','')))}</td></tr>"
            for p in series)
        return render_line(pts, note="同比 +146%（2026-09）；8 月底由 249 万 PFLOPS 换算，方法待核"), tbl
    if cid == "05":
        smm = FACTS["smm_map"]
        return render_bar([
            {"label": "已投运项目（个）", "value": smm["operational"]["count"], "display": str(smm["operational"]["count"]), "status": "sample"},
            {"label": "在建及拟建（个）", "value": smm["planned"]["count"], "display": str(smm["planned"]["count"]), "status": "sample"},
        ], note="样本非全国统计，不与全国 2185 EFLOPS 作覆盖率比较"), ""
    if cid == "08":
        seg = FACTS["investor_mix_sample"]["segments"]
        rows = [{"label": f"{s['name']}（{s['count']}）", "value": s["pct"], "display": f"{s['pct']}%", "status": "sample"} for s in seg]
        tbl = "".join(f"<tr><td>{esc(s['name'])}</td><td>{s['count']}</td><td>{s['pct']}%</td></tr>" for s in seg)
        return render_bar(rows, maxval=40, note="n=63 样本，原始清单未取得；合计 99.9% 不归一化"), tbl
    if cid == "18":
        u = FACTS["utilization"]
        h = FACTS["hub_investment_2024"]
        cards = [
            {"label": "全国算力设施上架率", "display": u["national_rack_occupancy"]["value"], "unit": "%", "date": "2026-06", "status": "official"},
            {"label": "八大枢纽上架率", "display": h["occupancy_pct"], "unit": "%", "date": "2024-06", "status": "official"},
            {"label": "八大枢纽机架规模", "display": "超"+str(h["racks_wan"]), "unit": "万架", "date": "2024-06", "status": "official"},
            {"label": "推算未上架", "display": "约"+str(h["unoccupied_racks_wan"]["value"]), "unit": "万架", "date": "195×37%", "status": "derived"},
        ]
        return render_kpi(cards), ""
    # 占位图
    cols = PLACEHOLDER_SCHEMAS.get(cid, ["字段1", "字段2", "字段3"])
    if cid in ("07", "11", "12", "17", "19", "23"):
        return render_flow(cols[:6]), ""
    if cid in ("06", "21", "24"):
        return render_heatgrid(["行 A", "行 B", "行 C"], cols[:4]), ""
    if cid in ("09",):
        return render_matrix([{"hub": "运营商 A", "clusters": ["枢纽 1", "枢纽 2"], "advantage": "待接入"},
                              {"hub": "运营商 B", "clusters": ["枢纽 3"], "advantage": "待接入"}]), ""
    return render_bar([{"label": c, "value": None, "status": "placeholder"} for c in cols[:5]]), ""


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
.foot{margin-top:72px;padding-top:24px;border-top:1px solid var(--grid);font-size:12px;color:var(--sub)}
@media(max-width:720px){.wrap{padding:32px 18px 80px}h1{font-size:30px}.kpis{grid-template-columns:repeat(2,1fr)}.chart{padding:20px 16px}}
"""

JS = """
(function(){
  var ZH={
    kicker:'SERAGPU RESEARCH · 中国算力产业地图',
    title:'从东数西算到 Token 出海',
    deck:'一套可核验、可追溯、可复用的中国算力产业数据库。每个数字带来源、统计时间与核验状态；推算值与官方值分离；无数据的图只给结构，绝不编造。',
    part1:'第一部分 · 中国算力地理布局',part2:'第二部分 · 算力产业链与企业格局',
    part3:'第三部分 · 能源、成本与投资',part4:'第四部分 · Token 经济与商业化',
    k1:'全国智能算力',k2:'设施上架率',k3:'万卡以上设施',k4:'枢纽智算占比',
    source:'来源',date:'统计日期',status:'核验',table:'查看数据表',
    foot:'数据编译 2026-12-14 · 事实底座 data/facts.json · 报告生成 scripts/build_report.py · 图表方案 K3.1 Pro 评审归档 reviews/round1/'
  };
  var EN={
    kicker:'SERAGPU RESEARCH · CHINA COMPUTE ATLAS',
    title:'From East-Data-West-Compute to Token Export',
    deck:'A verifiable, traceable, reusable database of China\\'s compute industry. Every figure carries source, date and verification status; estimates are separated from official values; charts without data show structure only, never invented numbers.',
    part1:'Part I · Geographic Layout',part2:'Part II · Industry Chain & Players',
    part3:'Part III · Energy, Cost & Investment',part4:'Part IV · Token Economy',
    k1:'National Intelligent Compute',k2:'Facility Occupancy',k3:'10k-Card Facilities',k4:'Hub Compute Share',
    source:'Source',date:'Date',status:'Status',table:'View data table',
    foot:'Compiled 2026-12-14 · facts data/facts.json · generated by scripts/build_report.py · chart spec reviewed by K3.1 Pro in reviews/round1/'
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
