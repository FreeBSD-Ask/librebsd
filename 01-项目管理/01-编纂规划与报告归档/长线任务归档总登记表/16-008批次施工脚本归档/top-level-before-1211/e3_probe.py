"""E-3 只读基线：四合并库 schema 对比（2026-12-02）。"""
from __future__ import annotations

import pathlib

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAIL = ROOT / "03-原始史料库" / "11-邮件列表史料"
DBS = {
    "openbsd": MAIL / "03-openbsd" / "duckdb" / "openbsd_mail.duckdb",
    "dragonfly": MAIL / "04-dragonfly" / "duckdb" / "dragonfly_mail.duckdb",
    "other-bsd": MAIL / "06-other-bsd" / "duckdb" / "other-bsd_mail.duckdb",
    "usenet": MAIL / "07-usenet" / "duckdb" / "usenet_mail.duckdb",
}

con = duckdb.connect(":memory:")
cols = {}
for fam, db in DBS.items():
    con.execute("ATTACH ? AS t (READ_ONLY)", [str(db)])
    rows = con.execute(
        "SELECT column_name, data_type FROM duckdb_columns() WHERE database_name='t' AND table_name='messages' ORDER BY column_index"
    ).fetchall()
    cols[fam] = dict(rows)
    lists = con.execute(
        "SELECT column_name, data_type FROM duckdb_columns() WHERE database_name='t' AND table_name='lists' ORDER BY column_index"
    ).fetchall()
    tables = [r[0] for r in con.execute("SELECT table_name FROM duckdb_tables() WHERE database_name='t' ORDER BY 1").fetchall()]
    views = [r[0] for r in con.execute("SELECT view_name FROM duckdb_views() WHERE database_name='t' ORDER BY 1").fetchall()]
    cons = con.execute("SELECT table_name, constraint_type FROM duckdb_constraints() WHERE database_name='t' ORDER BY 1,2").fetchall()
    n = con.execute("SELECT COUNT(*) FROM t.messages").fetchone()[0]
    print(f"\n[{fam}] messages={n} lists_cols={len(lists)}")
    print("  tables:", tables)
    print("  views:", views)
    print("  constraints:", cons)
    print("  lists cols:", lists)
    con.execute("DETACH t")
names = list(cols["openbsd"].keys())
print("\n列类型差异（messages）：")
print(f"{'col':20} " + " ".join(f"{k:12}" for k in cols))
for c in names:
    vals = [cols[k].get(c, "-") for k in cols]
    flag = "" if len(set(vals)) == 1 else "  <<<"
    print(f"{c:20} " + " ".join(f"{v:12}" for v in vals) + flag)
con.close()