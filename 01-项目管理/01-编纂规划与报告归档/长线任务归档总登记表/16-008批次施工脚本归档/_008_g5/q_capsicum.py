# -*- coding: utf-8 -*-
import duckdb
con = duckdb.connect("03-原始史料库/11-邮件列表史料/03-openbsd/duckdb/openbsd_mail.duckdb", read_only=True)
r = con.execute("SELECT body FROM messages WHERE id=230216").fetchone()
print(r[0])
con.close()
