# -*- coding: utf-8 -*-
"""E6 只读检查 2：fields 内容、当前 3 列样例命中、约束。"""
import duckdb

DB = r"D:\librebsd\03-原始史料库\11-邮件列表史料\05-linux-kernel\linux_mail_core.duckdb"
con = duckdb.connect(DB, read_only=True)

print("== fields ==")
for r in con.execute("SELECT * FROM fts_main_messages.fields").fetchall():
    print(r)

def try_q(label, sql):
    try:
        n = con.execute(sql).fetchone()[0]
        print(f"{label}: {n}")
    except Exception as e:
        print(f"{label}: ERR {type(e).__name__}: {e}")

print("\n== sample queries (current 3-col) ==")
try_q("subject:scheduler", "SELECT count(*) FROM messages WHERE fts_main_messages.match_bm25(id, 'subject:scheduler') IS NOT NULL")
try_q("body:spinlock", "SELECT count(*) FROM messages WHERE fts_main_messages.match_bm25(id, 'body:spinlock') IS NOT NULL")
try_q("from_email:torvalds", "SELECT count(*) FROM messages WHERE fts_main_messages.match_bm25(id, 'from_email:torvalds') IS NOT NULL")

print("\n== constraints on messages ==")
for r in con.execute("""
SELECT constraint_type, constraint_text FROM duckdb_constraints()
WHERE table_name='messages' ORDER BY constraint_type
""").fetchall():
    print(r)

con.close()
