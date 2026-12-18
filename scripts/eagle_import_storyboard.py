#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
eagle_import_storyboard.py — 把 3 张分镜动效小样 + 1 张零文字同步验收总览导入 Eagle 专用文件夹。

与 eagle_import_motion.py 完全隔离：不 reset、不改动 v3.6 的 11 项验收集合。
沿用实测结论：写用 V2（add 的 folderId 不生效，必须 /api/v2/item/update 补），读用 V1 回读校验。

用法：
  python3 scripts/eagle_import_storyboard.py --dry-run
  python3 scripts/eagle_import_storyboard.py
"""
import argparse
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEM = ROOT / "charts/motion/semantic"
API = "http://localhost:41595"
FOLDER_NAME = "动态GIF · 算力产业分镜动效验收（3 张）"
TAGS = ["中国算力产业地图", "分镜动效", "beat编排", "6秒单次", "GIF"]
RESULT = SEM / "eagle-storyboard-result.json"


def req(method, path, payload=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    r = urllib.request.Request(API + path, data=data,
                               headers={"Content-Type": "application/json"}, method=method)
    with urllib.request.urlopen(r, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def folder_list():
    return req("GET", "/api/folder/list").get("data", [])


def ensure_folder():
    for f in folder_list():
        if f.get("name") == FOLDER_NAME:
            return f["id"]
    r = req("POST", "/api/folder/create", {"folderName": FOLDER_NAME})
    if r.get("status") != "success":
        raise RuntimeError(f"建文件夹失败: {r}")
    fid = (r.get("data") or {}).get("id")
    time.sleep(0.5)
    if not any(f.get("id") == fid for f in folder_list()):
        raise RuntimeError("新建文件夹回读失败")
    return fid


def attach(item_id, folder_id):
    for _ in range(3):
        req("POST", "/api/v2/item/update", {"id": item_id, "folders": [folder_id]})
        time.sleep(0.4)
        d = (req("GET", f"/api/item/info?id={item_id}").get("data") or {})
        if folder_id in (d.get("folders") or []):
            return True
    return False


def collect():
    return [
        ("01-分镜小样.gif", "分镜小样 01 · 水平开放路径（6秒）",
         "西段→东段→底部电路线→城市响应", "01"),
        ("05-分镜小样.gif", "分镜小样 05 · 垂直分支路径（6秒）",
         "顶桥→竖管→地面分配→机柜响应", "05"),
        ("10-分镜小样.gif", "分镜小样 10 · 外圈闭环（6秒）",
         "主箭头→外圈点线闭环一圈只走一次→图标响应", "10"),
        ("动态验收-分镜小样.gif", "动态验收总览 · 3 套分镜同步播放",
         "零文字图示 · 3 格同步 6 秒 · 三种路径编排", None),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    lib = req("GET", "/api/library/info")["data"]["library"]
    print("资源库:", lib["name"])
    files = [(SEM / fn, name, note, iid) for fn, name, note, iid in collect()]
    missing = [str(p) for p, *_ in files if not p.exists()]
    if missing:
        raise SystemExit("缺文件: " + ", ".join(missing))
    prior = []
    if RESULT.exists():
        prior = [x for x in json.loads(RESULT.read_text(encoding="utf-8")).get("items", []) if x.get("ok")]
    done = {x["file"] for x in prior}
    files = [x for x in files if x[0].name not in done]
    print(f"待导入 {len(files)} 个（已入库 {len(prior)} 个，跳过）")
    if a.dry_run:
        for p, name, *_ in files:
            print(" -", name, "|", p.name)
        return
    fid = ensure_folder()
    print(f"目标文件夹: {FOLDER_NAME} ({fid})")
    results = []
    for i, (p, name, note, iid) in enumerate(files, 1):
        report = {}
        if iid:
            rp = SEM / (f"分镜小样验收-{iid}.json" if iid != "01" else "分镜小样验收.json")
            report = json.loads(rp.read_text(encoding="utf-8"))
        ann = (f"零文字图示 · {note}\n"
               f"规格：6.07 秒 / 91 帧 / 15fps / 720×405 / 单次播放不循环\n")
        if report:
            ann += (f"验收：规划区域参与 {report['participation_rate']*100:.0f}% · "
                    f"onset 顺序 {'通过' if report['onset_order_ok'] else '未通过'} · "
                    f"路径外新增蓝 {report['off_path_growth_new_blue']:.5f} · "
                    f"末段冻结 {report['terminal_hold']['mean_frame_diff']:.3f}\n")
            if iid in ("05", "10"):
                ann += "注意：生成式主体层动作偏弱，主动作为代码电力层的多事件因果编排。\n"
        ann += f"来源：china-compute-atlas · {p.name}"
        r = req("POST", "/api/v2/item/add",
                {"path": str(p), "name": name, "tags": TAGS, "annotation": ann})
        if r.get("status") != "success":
            results.append({"file": p.name, "ok": False, "error": r})
            print(f"[{i}/{len(files)}] ✗ {name}: {r}")
            continue
        item_id = (r.get("data") or {}).get("id")
        ok = attach(item_id, fid)
        results.append({"file": p.name, "name": name, "eagle_item_id": item_id,
                        "folder_ok": ok, "ok": ok})
        print(f"[{i}/{len(files)}] {'✓' if ok else '✗'} {name} -> {item_id}")
        time.sleep(0.4)
    all_items = prior + results
    RESULT.write_text(json.dumps({"library": lib["name"], "folder": FOLDER_NAME,
                                  "folder_id": fid, "tags": TAGS, "items": all_items},
                                 ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    good = sum(1 for x in results if x.get("ok"))
    print(f"完成: 本轮 {good}/{len(results)} 成功；记录 {RESULT.relative_to(ROOT)}")
    if good != len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
