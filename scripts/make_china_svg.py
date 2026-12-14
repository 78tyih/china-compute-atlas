#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把合规中国 GeoJSON（含台湾/港澳）投影为内联 SVG path 片段，供 build_report.py 内嵌。
数据源：阿里云 DataV 100000_full.json（省级行政边界，国内合规源）。
输出：data/china_svg.json —— {viewBox, paths:[{name,d}]}
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
geo = json.loads((ROOT / "data/china.geo.json").read_text(encoding="utf-8"))

W, H = 1000, 780
# 中国大致经纬度范围（含南海诸岛留白）；采用等距圆柱投影，纬度按 cos 校正宽高比
LON_MIN, LON_MAX = 73.0, 136.0
LAT_MIN, LAT_MAX = 17.0, 54.5


def project(lon, lat):
    x = (lon - LON_MIN) / (LON_MAX - LON_MIN) * W
    y = (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * H
    return x, y


def ring_to_path(ring):
    pts = [project(c[0], c[1]) for c in ring]
    if not pts:
        return ""
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    d += "".join(f"L{x:.1f},{y:.1f}" for x, y in pts[1:])
    return d + "Z"


def geom_to_path(geom):
    t = geom["type"]
    c = geom["coordinates"]
    if t == "Polygon":
        return " ".join(ring_to_path(r) for r in c)
    if t == "MultiPolygon":
        return " ".join(ring_to_path(r) for poly in c for r in poly)
    return ""


paths = []
for f in geo["features"]:
    name = f["properties"].get("name", "")
    d = geom_to_path(f["geometry"])
    if d:
        paths.append({"name": name, "d": d})

out = {"viewBox": f"0 0 {W} {H}", "width": W, "height": H, "paths": paths}
(ROOT / "data/china_svg.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
print(f"生成 {len(paths)} 个省级 path, {len(json.dumps(out))} bytes")
print("含台湾:", any(p["name"] == "台湾省" for p in paths))
