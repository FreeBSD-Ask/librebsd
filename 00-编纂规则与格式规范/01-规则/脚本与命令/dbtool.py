# -*- coding: utf-8 -*-
"""dbtool v0：数据库登记、契约、审计、备份与迁移的唯一入口。

用法：
  python dbtool.py registry [--write]
  python dbtool.py contract --all|--db NAME [--write]
  python dbtool.py audit naming|types|metadata|orphans|all [--json]
  python dbtool.py backup --db NAME
  python dbtool.py version
"""
import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile
from datetime import datetime
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[3]
SCRIPT_DIR = Path(__file__).resolve().parent
BASELINE = SCRIPT_DIR / "duckdb-version-baseline.txt"
REGISTRY = SCRIPT_DIR / "db_registry.tsv"
CONTRACTS = SCRIPT_DIR / "contracts"
BACKUP_ROOT = ROOT / "12-数据库备份"

SKIP_PARTS = {"12-数据库备份", "script", "dvd6", ".git"}
RESERVED = {
    "all","and","any","as","asc","between","by","case","cast","check","column","constraint",
    "create","cross","current","default","delete","desc","distinct","drop","else","end","except",
    "exists","false","from","full","group","having","in","inner","insert","intersect","into","is",
    "join","left","like","limit","natural","not","null","offset","on","or","order","outer","primary",
    "references","right","select","set","table","then","to","true","union","unique","update","using",
    "values","when","where","with",
}
DATE_RE = re.compile(r"(^|_)(date|time|year|month|day|timestamp|at)($|_)", re.I)
NUM_RE = re.compile(r"(duration|size|count|score|offset|page|length|bytes|number|index|seconds|minutes|amount|total|sum|avg)", re.I)
BOOL_RE = re.compile(r"^(is_|has_|can_|allow_|banned|first_hand|contemporary|active|deleted|enabled|verified|reviewed)", re.I)
SNAKE = re.compile(r"^[a-z][a-z0-9_]*$")


def expected_version():
    try:
        for line in BASELINE.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s.startswith("版本锁定") and "duckdb==" in s:
                return s.split("duckdb==", 1)[1].strip()
    except OSError:
        pass
    return None


def check_version():
    exp = expected_version()
    act = getattr(duckdb, "__version__", "unknown")
    if not exp:
        print(f"[FAIL] 版本基线不可读：{BASELINE}", file=sys.stderr)
        return 2
    if act != exp:
        print(f"[FAIL] duckdb 版本不一致：实际 {act}／期望 {exp}", file=sys.stderr)
        return 2
    return 0


def iter_dbs():
    for root, dirs, files in os.walk(ROOT):
        rel = os.path.relpath(root, ROOT)
        parts = [] if rel == "." else rel.split(os.sep)
        if any(p in SKIP_PARTS for p in parts[:2]):
            dirs[:] = []
            continue
        for f in files:
            if f.lower().endswith(".duckdb"):
                yield Path(root) / f


def db_name(p):
    return Path(p).stem


def connect(p, write=False):
    return duckdb.connect(str(p), read_only=not write)


def storage_version(con):
    try:
        tags = con.execute(
            "SELECT tags FROM duckdb_databases() WHERE database_name=current_database()"
        ).fetchone()[0]
        return dict(tags).get("storage_version")
    except Exception:
        return None


def cmd_version(_args):
    rc = check_version()
    if rc:
        return rc
    print(f"duckdb {duckdb.__version__}（基线 {expected_version()}）")
    return 0


def collect_db(p):
    con = connect(p)
    try:
        tables = con.execute(
            "SELECT table_name, estimated_size, column_count, index_count, has_primary_key, comment "
            "FROM duckdb_tables() WHERE schema_name='main' ORDER BY table_name"
        ).fetchall()
        cols = con.execute(
            """
            SELECT c.table_name, c.column_name, c.data_type, c.is_nullable,
                   c.column_default, c.comment
            FROM duckdb_columns() c
            WHERE c.schema_name='main'
              AND (c.table_name IN (SELECT table_name FROM duckdb_tables() WHERE schema_name='main')
                OR c.table_name IN (SELECT view_name FROM duckdb_views() WHERE schema_name='main' AND NOT internal))
            ORDER BY c.table_name, c.column_index
            """
        ).fetchall()
        cons = con.execute(
            "SELECT table_name, constraint_type, constraint_text FROM duckdb_constraints() WHERE schema_name='main'"
        ).fetchall()
        idx = con.execute(
            "SELECT table_name, index_name, is_unique FROM duckdb_indexes() WHERE schema_name='main'"
        ).fetchall()
        sv = storage_version(con)
    finally:
        con.close()
    return {"tables": tables, "cols": cols, "cons": cons, "idx": idx, "storage_version": sv}


def cmd_registry(args):
    rows = []
    for p in sorted(iter_dbs()):
        rel = p.relative_to(ROOT).as_posix()
        try:
            d = collect_db(p)
            nrows = 0
            con = connect(p)
            for (t, est, *_rest) in d["tables"]:
                try:
                    nrows += con.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
                except Exception:
                    nrows += int(est or 0)
            con.close()
            rows.append([db_name(p), rel, len(d["tables"]), nrows, d["storage_version"],
                         p.stat().st_size, ""])
        except Exception as e:
            rows.append([db_name(p), rel, "ERR", "", "", p.stat().st_size, str(e)[:120]])
    with open(REGISTRY, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["db_name", "path", "tables", "rows", "storage_version", "bytes", "note"])
        w.writerows(rows)
    print(f"[OK] {len(rows)} 库 -> {REGISTRY}")
    return 0


def cmd_contract(args):
    CONTRACTS.mkdir(exist_ok=True)
    targets = []
    if args.all:
        targets = sorted(iter_dbs())
    elif args.db:
        targets = [p for p in iter_dbs() if db_name(p) == args.db]
    else:
        print("[FAIL] 需 --all 或 --db NAME", file=sys.stderr)
        return 2
    n = 0
    all_dbs = sorted(iter_dbs())
    name_count = {}
    for p in all_dbs:
        name_count[db_name(p)] = name_count.get(db_name(p), 0) + 1
    for p in targets:
        try:
            d = collect_db(p)
        except Exception as e:
            print(f"[WARN] {p}: {e}", file=sys.stderr)
            continue
        cols = {}
        for t, c, dt, nullable, default, comment in d["cols"]:
            cols.setdefault(t, []).append({
                "name": c, "type": dt, "nullable": nullable == "YES",
                "default": default, "comment": comment,
            })
        cons = {}
        for t, ct, txt in d["cons"]:
            cons.setdefault(t, []).append({"type": ct, "text": txt})
        idx = {}
        for t, nm, uq in d["idx"]:
            idx.setdefault(t, []).append({"name": nm, "unique": bool(uq)})
        doc = {
            "db": db_name(p),
            "path": p.relative_to(ROOT).as_posix(),
            "storage_version": d["storage_version"],
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "tables": [
                {"name": t, "estimated_rows": est, "columns": cols.get(t, []),
                 "constraints": cons.get(t, []), "indexes": idx.get(t, [])}
                for (t, est, _cc, _ic, _pk, *_rest) in d["tables"]
            ],
        }
        stem = db_name(p)
        if name_count.get(stem, 0) > 1:
            suffix = hashlib.sha1(p.relative_to(ROOT).as_posix().encode("utf-8")).hexdigest()[:8]
            stem = f"{stem}__{suffix}"
        out = CONTRACTS / f"{stem}.json"
        out.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        n += 1
    print(f"[OK] {n} 份契约 -> {CONTRACTS}")
    return 0


def finding(level, db, table, column, code, detail):
    return {"level": level, "db": db, "table": table, "column": column, "code": code, "detail": detail}


def audit_naming(p):
    out = []
    d = collect_db(p)
    for (t, *_rest) in d["tables"]:
        if not SNAKE.match(t):
            out.append(finding("FAIL", db_name(p), t, "", "NAME_TABLE", t))
        if t.lower() in RESERVED:
            out.append(finding("FAIL", db_name(p), t, "", "RESERVED_TABLE", t))
    for (t, c, _dt, *_rest) in d["cols"]:
        if not SNAKE.match(c):
            out.append(finding("FAIL", db_name(p), t, c, "NAME_COLUMN", c))
        if c.lower() in RESERVED:
            out.append(finding("FAIL", db_name(p), t, c, "RESERVED_COLUMN", c))
    return out


def audit_types(p):
    out = []
    d = collect_db(p)
    for (t, c, dt, *_rest) in d["cols"]:
        if dt == "VARCHAR" and DATE_RE.search(c):
            out.append(finding("WARN", db_name(p), t, c, "TEXT_DATE", c))
        if dt == "VARCHAR" and NUM_RE.search(c) and not c.endswith("_id"):
            out.append(finding("WARN", db_name(p), t, c, "TEXT_NUM", c))
        if dt in ("BIGINT", "INTEGER", "SMALLINT") and BOOL_RE.search(c):
            out.append(finding("WARN", db_name(p), t, c, "BOOL_INT", c))
    return out


def audit_metadata(p):
    out = []
    d = collect_db(p)
    for (t, _est, _cc, _ic, _pk, comment) in d["tables"]:
        if not comment:
            out.append(finding("WARN", db_name(p), t, "", "NO_TABLE_COMMENT", ""))
    for (t, c, _dt, _n, _d, comment) in d["cols"]:
        if not comment:
            out.append(finding("WARN", db_name(p), t, c, "NO_COLUMN_COMMENT", ""))
    return out


def cmd_audit(args):
    check_version()
    what = args.what
    findings = []
    for p in sorted(iter_dbs()):
        if args.db and db_name(p) != args.db:
            continue
        try:
            if what in ("naming", "all"):
                findings += audit_naming(p)
            if what in ("types", "all"):
                findings += audit_types(p)
            if what in ("metadata", "all"):
                findings += audit_metadata(p)
        except Exception as e:
            print(f"[WARN] {p}: {e}", file=sys.stderr)
    if args.json:
        print(json.dumps(findings, ensure_ascii=False, indent=1))
    else:
        for f in findings:
            print(f"{f['level']}\t{f['db']}\t{f['table']}\t{f['column']}\t{f['code']}\t{f['detail']}")
        print(f"[SUMMARY] {len(findings)} 项")
    return 1 if any(f["level"] == "FAIL" for f in findings) else 0


def cmd_backup(args):
    p = next((x for x in iter_dbs() if db_name(x) == args.db), None)
    if not p:
        print(f"[FAIL] 未找到库 {args.db}", file=sys.stderr)
        return 2
    name = db_name(p)
    dest = BACKUP_ROOT / name
    dest.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    tmp = Path(tempfile.mkdtemp(prefix=f"_export_{name}_", dir=str(dest)))
    try:
        con = connect(p)
        con.execute(f"EXPORT DATABASE '{tmp.as_posix()}' (FORMAT PARQUET)")
        con.close()
        tar_path = dest / f"{ts}.tar.gz"
        with tarfile.open(tar_path, "w:gz") as tf:
            for f in sorted(tmp.iterdir()):
                tf.add(f, arcname=f.name)
        h = hashlib.sha256()
        with open(tar_path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        manifest = {
            "db": name, "source": p.relative_to(ROOT).as_posix(), "created_at": ts,
            "archive": tar_path.name, "bytes": tar_path.stat().st_size,
            "sha256": h.hexdigest(), "duckdb": duckdb.__version__,
            "note": "dbtool backup：EXPORT DATABASE (FORMAT PARQUET) -> tar.gz",
        }
        (dest / f"{ts}.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[OK] {tar_path}  {manifest['bytes']/1048576:.1f} MB  sha256={manifest['sha256'][:16]}…")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(prog="dbtool")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("version"); s.set_defaults(func=cmd_version)
    s = sub.add_parser("registry"); s.add_argument("--write", action="store_true"); s.set_defaults(func=cmd_registry)
    s = sub.add_parser("contract"); s.add_argument("--all", action="store_true"); s.add_argument("--db"); s.set_defaults(func=cmd_contract)
    s = sub.add_parser("audit"); s.add_argument("what", choices=["naming", "types", "metadata", "all"]); s.add_argument("--db"); s.add_argument("--json", action="store_true"); s.set_defaults(func=cmd_audit)
    s = sub.add_parser("backup"); s.add_argument("--db", required=True); s.set_defaults(func=cmd_backup)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
