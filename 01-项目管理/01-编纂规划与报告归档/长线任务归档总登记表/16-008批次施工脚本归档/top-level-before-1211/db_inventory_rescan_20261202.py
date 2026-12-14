"""E-1 W1-1：Python DB 入口重扫（2026-12-02）。

用途：复扫固定脚本目录，复现 `python-db-inventory-20261130.tsv` 的
import duckdb／duckdb.connect 判据，输出 TSV 并与既有 inventory 对账。
口径：规则正文引用的固定脚本在 `00-编纂规则与格式规范/01-规则/脚本与命令/`
（rglob），排除 `__pycache__`；connects=Y 表示命中
`import duckdb`／`from duckdb`／`duckdb.connect`。
"""
from __future__ import annotations

import io
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCAN_DIR = ROOT / "00-编纂规则与格式规范" / "01-规则" / "脚本与命令"
BASE = ROOT / "01-项目管理" / "01-编纂规划与报告归档" / "python-db-inventory-20261130.tsv"
OUT = ROOT / "01-项目管理" / "01-编纂规划与报告归档" / "007-E-1-db-inventory-rescan-20261202.tsv"

IMPORT_DUCKDB = re.compile(r"^\s*(import duckdb|from duckdb)")
CONNECT = re.compile(r"duckdb\s*\.\s*connect")
WRITE = re.compile(r"\.execute\(|\.executescript\(|COPY\s|to_parquet|from_parquet")


def main() -> None:
    rows: list[tuple[str, str, str, str, str]] = []
    for f in sorted(SCAN_DIR.rglob("*.py")):
        if "__pycache__" in f.parts:
            continue
        rel = f.relative_to(ROOT).as_posix()
        text = f.read_text(encoding="utf-8", errors="replace")
        hits_i = [m.group(0).strip() for m in IMPORT_DUCKDB.finditer(text)]
        hits_c = [m.group(0).strip() for m in CONNECT.finditer(text)]
        connects = "Y" if (hits_i or hits_c) else "N"
        write_hits = "Y" if WRITE.search(text) else "N"
        size_kb = f"{f.stat().st_size / 1024:.1f}"
        evidence = "; ".join(hits_i + hits_c)[:200]
        rows.append((rel, size_kb, connects, write_hits, evidence))
    io.open(
        OUT,
        "w",
        encoding="utf-8",
        newline="\n",
    ).write(
        "path\tsize_kb\tconnects\twrite_hits\tevidence\n"
        + "".join("\t".join(r) + "\n" for r in rows)
    )
    conn_y = sum(1 for r in rows if r[2] == "Y")
    print(f"扫描 {len(rows)} 件，connects=Y {conn_y} 件；输出 {OUT}")

    # 与既有 inventory 对账（只比对规则脚本目录的行）
    base = io.open(BASE, encoding="utf-8").read().splitlines()
    base_map: dict[str, str] = {}
    for line in base[1:]:
        parts = line.split("\t")
        if parts:
            base_map[parts[0]] = line
    new_paths = {r[0] for r in rows}
    stale = [p for p in base_map if p.startswith("00-编纂规则与格式规范/01-规则/脚本与命令/") and p not in new_paths]
    missing = [p for p in sorted(new_paths) if p not in base_map]
    conn_y_base = {p for p, l in base_map.items() if p.startswith("00-编纂规则与格式规范/01-规则/脚本与命令/") and l.split("\t")[3] == "Y"}
    conn_mismatch = sorted(
        p for p in sorted(new_paths) if p in base_map
        and (next(r[2] for r in rows if r[0] == p) == "Y") != (base_map[p].split("\t")[3] == "Y")
    )
    print(f"既有 inventory 规则目录行 {sum(1 for p in base_map if p.startswith('00-编纂规则与格式规范/01-规则/脚本与命令/'))} 件；本扫描新增 {len(missing)} 件；已删/不存在 {len(stale)} 件；connects 判定变化 {len(conn_mismatch)} 件")
    for p in missing:
        print("  新增:", p)
    for p in stale:
        print("  不存在:", p)
    for p in conn_mismatch:
        print("  判定变化:", p, "| 既有:", base_map[p].split("\t")[3], "| 重扫:", next(r[2] for r in rows if r[0] == p))
    _ = conn_y_base


if __name__ == "__main__":
    main()
