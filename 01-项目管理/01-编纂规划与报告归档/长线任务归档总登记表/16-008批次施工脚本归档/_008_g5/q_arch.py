# -*- coding: utf-8 -*-
import duckdb
con = duckdb.connect("03-原始史料库/11-邮件列表史料/03-openbsd/duckdb/openbsd_mail.duckdb", read_only=True)
# any non-null archive_url at all?
n = con.execute("SELECT count(*) FROM messages WHERE archive_url IS NOT NULL AND archive_url <> ''").fetchone()[0]
print("messages with archive_url:", n)
if n:
    for r in con.execute("SELECT id,archive_url FROM messages WHERE archive_url IS NOT NULL AND archive_url<>'' LIMIT 5").fetchall():
        print(" ", r[0], r[1][:100])
# source_file for 230216
r = con.execute("SELECT source_file,source_offset,msg_hash FROM messages WHERE id=230216").fetchone()
print("230216 source_file:", r[0])
print("  offset:", r[1], "hash:", (r[2] or "")[:20])
con.close()
