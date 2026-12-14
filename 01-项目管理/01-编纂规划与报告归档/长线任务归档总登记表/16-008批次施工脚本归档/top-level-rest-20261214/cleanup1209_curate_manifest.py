#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""人工审读 cleanup_temp 清单：保护 release 产物与上一批隔离区，追加两个纯构建缓存目录。

输入  cleanup_manifest.tsv（plan 产物）
输出  cleanup_manifest.curated.tsv（apply 用）
"""
from __future__ import annotations

import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
SRC = BASE / "cleanup_manifest.tsv"
DST = BASE / "cleanup_manifest.curated.tsv"

KEEP_PREFIXES = (
    "00-编纂规则与格式规范/01-规则/脚本与命令/rust/target",
    "script/_quarantine_20261208/",
    "script/_cleanup_20261208/",
)

# 追加的整目录缓存（不可由 classify 命中：名称不是 target/build）
EXTRA_DIRS = [
    ("_tmp/rust-iso-target", "cache_dir"),
    ("00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/debug", "cache_dir"),
]

rows = list(csv.DictReader(SRC.open(encoding="utf-8", newline=""), delimiter="\t"))
kept = 0
for r in rows:
    if r["path"].startswith(KEEP_PREFIXES) and r["action"] != "keep":
        r["action"] = "keep"
        r["reason"] = "manual_keep:release/上一批隔离区"
        kept += 1

existing = {r["path"] for r in rows}
for path, cat in EXTRA_DIRS:
    if path in existing:
        continue
    rows.append({
        "path": path, "type": "dir", "size": "", "mtime": "", "sha256": "",
        "category": cat, "in_scope": "yes", "referenced": "",
        "action": "delete", "reason": "manual_add:纯构建缓存",
    })

fields = ["path", "type", "size", "mtime", "sha256", "category",
          "in_scope", "referenced", "action", "reason"]
with DST.open("w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)

dels = [r for r in rows if r["action"] == "delete"]
print(f"curated：{DST}")
print(f"  keep 改写 {kept} 行；delete 文件 {sum(1 for r in dels if r['type']=='file')} 件；delete 目录 {sum(1 for r in dels if r['type']=='dir')} 个")
for r in dels:
    if r["type"] == "dir":
        print(f"  dir-del {r['path']}")
