#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12-数据库备份 标准档清理（2026-12-02，ykla 明示）。

删除三类（保护清单见下）：
A. 12-数据库备份 一级 tmp* 目录（2026-10-14 selftest 残留）。
B. 任意层级 *.duckdb 且 mtime < 2026-11-02（全部为 2026-10 未压缩旧快照）。
C. 任意层级 *.gz 且 mtime < 2026-11-02（2026-10-14 播客旧槽）。

保护（绝不触碰）：*.json 清单、backup_log.jsonl、12-数据库备份 之外的路径、
所有 mtime >= 2026-11-02 的 .gz（含规范槽与 T8 前后 tar.gz）、05-卷册大纲/*.tar.gz。

用法：--dry-run 出清单；--apply 删除并写执行清单。
"""
import argparse
import hashlib
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path("12-数据库备份")
CUTOFF = datetime(2026, 11, 2).timestamp()
OUT = Path("script/backup_cleanup_20261202_deleted.tsv")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def collect():
    tmp_dirs, duckdbs, gzs = [], [], []
    for p in ROOT.iterdir():
        if p.is_dir() and p.name.startswith("tmp"):
            tmp_dirs.append(p)
    tmp_set = {d.resolve() for d in tmp_dirs}
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        # 已在 A 类目录内的文件随目录一并删除，不重复计入 B/C
        if any(parent.resolve() in tmp_set for parent in p.parents):
            continue
        mt = p.stat().st_mtime
        if p.suffix == ".duckdb" and mt < CUTOFF:
            duckdbs.append(p)
        elif p.suffix == ".gz" and mt < CUTOFF:
            gzs.append(p)
    return tmp_dirs, duckdbs, gzs


def dir_size(p: Path) -> int:
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file())


def main() -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    tmp_dirs, duckdbs, gzs = collect()
    s_tmp = sum(dir_size(d) for d in tmp_dirs)
    s_db = sum(p.stat().st_size for p in duckdbs)
    s_gz = sum(p.stat().st_size for p in gzs)
    print(f"A tmp* 目录: {len(tmp_dirs)} 个, {s_tmp/1073741824:.2f} GB")
    for d in sorted(tmp_dirs):
        print(f"  DIR  {d}")
    print(f"B 旧 .duckdb: {len(duckdbs)} 件, {s_db/1073741824:.2f} GB")
    print(f"C 旧 .gz: {len(gzs)} 件, {s_gz/1073741824:.2f} GB")
    for p in sorted(gzs)[:25]:
        print(f"  GZ   {p}")
    total = s_tmp + s_db + s_gz
    print(f"#TOTAL {len(tmp_dirs)} dirs + {len(duckdbs)+len(gzs)} files = {total/1073741824:.2f} GB")

    if args.dry_run:
        return 0

    lines = ["kind\tbytes\tsha256\tpath"]
    ok = 0
    for d in sorted(tmp_dirs):
        for f in sorted(d.rglob("*")):
            if f.is_file():
                lines.append(f"dirfile\t{f.stat().st_size}\t{sha256(f)}\t{f.as_posix()}")
        shutil.rmtree(d)
        ok += 1
    for p in sorted(duckdbs) + sorted(gzs):
        lines.append(f"file\t{p.stat().st_size}\t{sha256(p)}\t{p.as_posix()}")
        p.unlink()
        ok += 1
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"#DELETED {ok} items; manifest -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
