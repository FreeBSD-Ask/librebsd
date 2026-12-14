"""E-3 四库验收：视图列集、FTS 命中、存储版本、约束（2026-12-02）。"""
from __future__ import annotations

import pathlib

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAIL = ROOT / "03-原始史料库" / "11-邮件列表史料"
DBS = {
    "openbsd": (MAIL / "03-openbsd" / "duckdb" / "openbsd_mail.duckdb", "openbsd"),
    "dragonfly": (MAIL / "04-dragonfly" / "duckdb" / "dragonfly_mail.duckdb", "dragonfly"),
    "other-bsd": (MAIL / "06-other-bsd" / "duckdb" / "other-bsd_mail.duckdb", "bsd"),
    "usenet": (MAIL / "07-usenet" / "duckdb" / "usenet_mail.duckdb", "unix"),
}
views = {}
for fam, (db, term) in DBS.items():
    con = duckdb.connect(str(db), read_only=True)
    cols = con.execute(
        "SELECT column_name, data_type FROM duckdb_columns() WHERE table_name='v_mail_unified' ORDER BY column_index"
    ).fetchall()
    views[fam] = cols
    n = con.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    dup = con.execute(
        "SELECT COUNT(*) FROM (SELECT message_id, list_id FROM messages GROUP BY 1,2 HAVING COUNT(*)>1)"
    ).fetchone()[0]
    fts = con.execute(
        f"SELECT COUNT(*) FROM messages WHERE fts_main_messages.match_bm25(id, '{term}') > 0"
    ).fetchone()[0]
    tags = con.execute("SELECT tags FROM duckdb_databases() LIMIT 1").fetchone()[0]
    stor = next((x.split("=")[1] for x in tags if x.startswith("storage_version=")), tags)
    vn = con.execute("SELECT COUNT(*) FROM v_mail_unified").fetchone()[0]
    print(f"[{fam}] messages={n} 视图行={vn} (mid,lid)重复={dup} FTS('{term}')={fts} storage={stor}")
    con.close()
base = views["openbsd"]
print(f"\nv_mail_unified 列数：{ {k: len(v) for k, v in views.items()} }")
same = all(v == base for v in views.values())
print("视图列集与类型四库一致：", "PASS" if same else "FAIL")
if not same:
    for fam, v in views.items():
        if v != base:
            print(f"  {fam} 差异：", [(a[0], a[1], b[1]) for a, b in zip(base, v) if a != b][:5])