# -*- coding: utf-8 -*-
"""诊断 FTS 字段限定语义（当前 3 列）。"""
import duckdb

DB = r"D:\librebsd\03-原始史料库\11-邮件列表史料\05-linux-kernel\linux_mail_core.duckdb"
con = duckdb.connect(DB, read_only=True)

def c(label, q):
    try:
        n = con.execute(q).fetchone()[0]
        print(f"{label}: {n}")
    except Exception as e:
        print(f"{label}: ERR {type(e).__name__}: {e}")

print("plain spinlock")
c("  spinlock", "SELECT count(*) FROM messages WHERE fts_main_messages.match_bm25(id,'spinlock') IS NOT NULL")
print("subject:spinlock")
c("  subject:spinlock", "SELECT count(*) FROM messages WHERE fts_main_messages.match_bm25(id,'subject:spinlock') IS NOT NULL")
print("bogus field")
c("  xyzzy:spinlock", "SELECT count(*) FROM messages WHERE fts_main_messages.match_bm25(id,'xyzzy:spinlock') IS NOT NULL")
print("subject:scheduler")
c("  subject:scheduler", "SELECT count(*) FROM messages WHERE fts_main_messages.match_bm25(id,'subject:scheduler') IS NOT NULL")
print("plain scheduler")
c("  scheduler", "SELECT count(*) FROM messages WHERE fts_main_messages.match_bm25(id,'scheduler') IS NOT NULL")
con.close()
