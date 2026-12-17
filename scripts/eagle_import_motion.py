#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
eagle_import_motion.py — 把算力产业地图的动效资产导入 Eagle「Sera 资源库」专用文件夹。

遵循 propfirm-eagle-import skill 的实测结论：
- 写用 V2：/api/v2/item/add + /api/v2/item/update（add 的 folderId 不生效，必须 update 补）
- 读用 V1：/api/item/info 回读校验 folders
- 不加 propfirm.tv 基础标签（非 PropFirm 项目）

用法：
  python3 scripts/eagle_import_motion.py --dry-run
  python3 scripts/eagle_import_motion.py --limit 1
  python3 scripts/eagle_import_motion.py
"""
import argparse
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "http://localhost:41595"
FOLDER_NAME = "动态GIF · 中国算力产业地图 v3.3 验收"
TAGS = ["中国算力产业地图", "动效验收", "6秒单次", "GIF"]


def req(method, path, payload=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    r = urllib.request.Request(API + path, data=data,
                               headers={"Content-Type": "application/json"}, method=method)
    with urllib.request.urlopen(r, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def folder_list():
    d = req("GET", "/api/folder/list").get("data", [])
    # Eagle 4.0.0：/api/folder/list 的 data 是文件夹数组；/api/library/info 才是 dict
    return d if isinstance(d, list) else d.get("folders", [])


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


def collect_files():
    """只交付图内零文字的资产：10 张逐图独立动效 + 1 张图示化动态验收总览。"""
    mdir = ROOT / "charts/motion"
    files = []
    concept = json.loads((mdir / "manifest.json").read_text(encoding="utf-8"))
    for x in concept:
        files.append((mdir / Path(x["out"]).name,
                      f"概念动效 {x['id']} · {x['out'].split('/')[-1].split('-',1)[-1].removesuffix('.gif')}（6秒）",
                      f"零文字图示 · 独立 recipe {x['recipe']} / {x['engine']}"))
    files.append((mdir / "动态验收-概念图.gif",
                  "动态验收总览 · 10 套独立动效同步播放",
                  "零文字图示 · 10 格同步 6 秒 · 10 种几何互不重复"))
    return [(p, n, note) for p, n, note in files if p.exists()]


def reset_folder(folder_id):
    """把文件夹内现有条目移入 Eagle 回收站（可恢复），并写审计清单。"""
    r = req("GET", f"/api/item/list?limit=1000&folders={folder_id}")
    items = r.get("data", [])
    audit = ROOT / "charts/motion/eagle-retired.json"
    audit.write_text(json.dumps({"folder": FOLDER_NAME, "folder_id": folder_id,
                                 "retired_count": len(items),
                                 "items": [{"id": x.get("id"), "name": x.get("name"),
                                            "ext": x.get("ext")} for x in items]},
                                ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ids = [x["id"] for x in items if x.get("id")]
    for i in range(0, len(ids), 20):
        req("POST", "/api/item/moveToTrash", {"itemIds": ids[i:i + 20]})
        time.sleep(0.4)
    left = req("GET", f"/api/item/list?limit=1000&folders={folder_id}").get("data", [])
    print(f"已移入回收站 {len(ids)} 项，文件夹剩余 {len(left)} 项；审计 {audit.relative_to(ROOT)}")
    return len(left) == 0


def attach(item_id, folder_id):
    for attempt in range(3):
        req("POST", "/api/v2/item/update", {"id": item_id, "folders": [folder_id]})
        time.sleep(0.4)
        info = req("GET", f"/api/item/info?id={item_id}")
        data = info.get("data") or {}
        if folder_id in (data.get("folders") or []):
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--reset", action="store_true",
                    help="先清空验收集合（移入 Eagle 回收站）再全量重导")
    a = ap.parse_args()

    lib = req("GET", "/api/library/info")["data"]["library"]
    print(f"资源库: {lib['name']}")
    files = collect_files()
    # 幂等：已成功导入的文件不再重复写入（Eagle 重复导入会造孤儿项）
    out = ROOT / "charts/motion/eagle-import-result.json"
    prior = []
    if out.exists() and not a.reset:
        try:
            prior = [x for x in json.loads(out.read_text(encoding="utf-8")).get("items", [])
                     if x.get("ok")]
        except (json.JSONDecodeError, OSError):
            prior = []
    done = {x.get("file") for x in prior}
    files = [x for x in files if x[0].name not in done]
    if a.limit:
        files = files[:a.limit]
    print(f"待导入: {len(files)} 个（已入库 {len(prior)} 个，跳过）")
    if a.dry_run:
        for p, n, _ in files:
            print(" -", n, "|", p.name)
        return

    fid = ensure_folder()
    print(f"目标文件夹: {FOLDER_NAME} ({fid})")
    if a.reset and not reset_folder(fid):
        raise SystemExit("文件夹清空失败，停止导入")
    results = []
    for i, (p, name, note) in enumerate(files, 1):
        ann = f"{note}\n规格：6.0 秒 / 90 帧 / 15fps / 单次播放不循环\n来源：china-compute-atlas · {p.name}"
        payload = {"path": str(p), "name": name, "tags": TAGS, "annotation": ann}
        r = req("POST", "/api/v2/item/add", payload)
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
    out.write_text(json.dumps({"library": lib["name"], "folder": FOLDER_NAME,
                               "folder_id": fid, "tags": TAGS,
                               "items": all_items}, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    good = sum(1 for x in results if x.get("ok"))
    print(f"完成: 本轮 {good}/{len(results)} 成功，累计 {len(prior) + good} 项；记录 {out.relative_to(ROOT)}")
    if good != len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
