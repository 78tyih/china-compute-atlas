#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
render_chart_svg.py — 把 build_report.py 的 24 张内联 SVG 渲染成 PNG 源帧。

SVG 依赖报告 CSS 变量与系统字体，因此不用 cairosvg，改用本机 headless Chrome，
保证中文、变量颜色与报告内显示一致。

用法：
  python3 scripts/render_chart_svg.py --cid 04
  python3 scripts/render_chart_svg.py --all
"""
import argparse
import importlib.util
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = Path("/Users/a1234/Library/Caches/ms-playwright/chromium_headless_shell-1234/"
              "chrome-headless-shell-mac-arm64/chrome-headless-shell")
OUT = ROOT / "charts/chart-stills"

CSS_VARS = """
:root{--bg:#FFFFFF;--panel:#F7F7F5;--ink:#111111;--sub:#555555;--grid:#E5E7EB;--accent:#4F8CFF;
--font-num:ui-monospace,SF Mono,Menlo,Consolas,monospace;
--font-sans:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",Arial,sans-serif}
html,body{margin:0;padding:0;background:#fff}
svg{display:block;font-family:var(--font-sans)}
"""


def load_report_module():
    spec = importlib.util.spec_from_file_location("build_report", ROOT / "scripts/build_report.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def viewbox(svg):
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    if not m:
        raise ValueError("SVG 缺少 viewBox")
    return float(m.group(1)), float(m.group(2))


def render_one(mod, cid, width=1200):
    svg, _ = mod.chart_svg(cid)
    vw, vh = viewbox(svg)
    height = round(width * vh / vw)
    html = ('<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">'
            f'<style>{CSS_VARS}</style></head><body>'
            f'<div style="width:{width}px;height:{height}px">{svg}</div>'
            '</body></html>')
    svg = svg.replace("<svg ", f'<svg width="{width}" height="{height}" ', 1)
    html = ('<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">'
            f'<style>{CSS_VARS}</style></head><body>{svg}</body></html>')

    tmp = OUT / f"_render_{cid}.html"
    png = OUT / f"chart-{cid}.png"
    OUT.mkdir(parents=True, exist_ok=True)
    tmp.write_text(html, encoding="utf-8")
    subprocess.run([
        str(CHROME), "--headless", "--disable-gpu", "--no-sandbox",
        f"--window-size={width},{height}", "--virtual-time-budget=1500",
        f"--screenshot={png}", tmp.as_uri(),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    tmp.unlink()
    return png, (width, height)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cid")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--width", type=int, default=1200)
    a = ap.parse_args()
    mod = load_report_module()
    cids = [x[0] for x in mod.CHARTS] if a.all else [a.cid]
    if not all(cids):
        ap.error("需要 --cid 或 --all")
    for cid in cids:
        png, size = render_one(mod, cid, a.width)
        print(f"{cid} -> {png.relative_to(ROOT)} {size[0]}x{size[1]} {png.stat().st_size} bytes")


if __name__ == "__main__":
    main()
