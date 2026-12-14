#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T106 登记：将 historical_claims_audit 追加/更新到 folder_db_registry.csv（临时脚本，不入库）。"""
import csv
import pathlib

ROOT = pathlib.Path(r"D:\librebsd")
REG = ROOT / "11-元数据接口" / "09-文件夹数据库索引" / "folder_db_registry.csv"

ROW = [
    "historical_claims_audit",
    "04-现代研究文献/historical_claims_audit.duckdb",
    "04-现代研究文献",
    "0",          # file_count（非 folder_db，无 files 表）
    "0",          # block_count（无 blocks 表）
    "536576",     # size_bytes
    "4a2f7c1becca2a54d029f9d70fba24cbee8b4fe4123347f22b5f1e3fd3aca3f0",
    "1.0.0",      # schema_version
    "2026-12-06T05:55:16",
    "0",          # build_duration_ms
    "0",          # active_files
    "0",          # deleted_files
    "",           # source_files_status
]

rows = list(csv.reader(REG.read_text(encoding="utf-8").splitlines()))
header = rows[0]
out = [header]
found = False
for r in rows[1:]:
    if r and r[0] == ROW[0]:
        out.append(ROW)
        found = True
    else:
        out.append(r)
if not found:
    out.append(ROW)

with open(REG, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerows(out)
print(f"{'updated' if found else 'appended'}: {ROW[0]}  varastoitu {len(out)-1} 行")