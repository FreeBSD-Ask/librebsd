# -*- coding: utf-8 -*-
import duckdb
con = duckdb.connect("03-原始史料库/11-邮件列表史料/03-openbsd/duckdb/openbsd_mail.duckdb", read_only=True)
r = con.execute("SELECT raw_headers FROM messages WHERE id=230216").fetchone()
h = r[0] or ""
for line in h.splitlines():
    if line.lower().startswith(("date:","message-id:","from:","subject:")):
        print(line[:150])
con.close()
