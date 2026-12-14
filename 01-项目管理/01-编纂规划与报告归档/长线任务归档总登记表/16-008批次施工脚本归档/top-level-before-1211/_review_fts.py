# -*- coding: utf-8 -*-
"""007 复核｜FTS 存在性 + §9.5 关键列类型（只读）。小库跑样例命中，linux 只查 metadata。临时脚本不入库。"""
import duckdb, os, sys

ROOT = r"D:\librebsd"
BASE = os.path.join(ROOT, "03-原始史料库/11-邮件列表史料")
LIBS = {
    "freebsd":   ("01-freebsd/freebsd_mail_core.duckdb", False),
    "netbsd":    ("02-netbsd/netbsd_mail_core.duckdb", True),
    "openbsd":   ("03-openbsd/duckdb/openbsd_mail.duckdb", True),
    "dragonfly": ("04-dragonfly/duckdb/dragonfly_mail.duckdb", True),
    "other-bsd": ("06-other-bsd/duckdb/other-bsd_mail.duckdb", True),
    "usenet":    ("07-usenet/duckdb/usenet_mail.duckdb", True),
    "linux":     ("05-linux-kernel/linux_mail_core.duckdb", False),  # 不重跑 bm25 全扫
}

def check(name):
    rel, do_sample = LIBS[name]
    p = os.path.join(BASE, rel)
    con = duckdb.connect(p, read_only=True)
    con.execute("SET memory_limit='4GB'")
    schemas = [r[0] for r in con.execute("SELECT schema_name FROM duckdb_schemas() WHERE schema_name LIKE '%fts%'").fetchall()]
    fts_tables = [r[0] for r in con.execute("SELECT table_name FROM duckdb_tables() WHERE lower(table_name) LIKE '%fts%' OR lower(table_name) LIKE '%stopword%' OR lower(table_name) LIKE '%stemmer%'").fetchall()]
    cols = con.execute("""SELECT column_name, data_type FROM information_schema.columns
        WHERE table_name='messages' AND column_name IN ('date','date_local','year','month','source_offset') ORDER BY column_name""").fetchall()
    active = con.execute("SELECT data_type FROM information_schema.columns WHERE table_name='lists' AND column_name='active'").fetchall()
    sample = ""
    if do_sample and schemas:
        fts = schemas[0]  # e.g. fts_main_messages
        try:
            n = con.execute(f"SELECT count(*) FROM messages WHERE {fts}.match_bm25(id,'kernel') IS NOT NULL").fetchone()[0]
            sample = f"kernel命中={n}"
        except Exception as e:
            sample = f"bm25异常:{str(e)[:60]}"
    con.close()
    print(f"[{name}] FTS schema={schemas} fts_tables={fts_tables}")
    print(f"    cols={cols}")
    print(f"    lists.active={active}  {sample}")
    # §9.5 判：date/date_local 不应 VARCHAR；year/month 不应 VARCHAR；source_offset 不应 VARCHAR
    d = {c: t for c, t in cols}
    bad = [c for c, t in d.items() if t == "VARCHAR"]
    print(f"    VARCHAR残留(关键列)={bad}")

for name in sys.argv[1:]:
    check(name)