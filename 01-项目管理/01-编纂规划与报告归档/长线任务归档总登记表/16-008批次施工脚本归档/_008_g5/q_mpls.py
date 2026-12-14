# -*- coding: utf-8 -*-
import duckdb
con = duckdb.connect("03-原始史料库/11-邮件列表史料/03-openbsd/duckdb/openbsd_mail.duckdb", read_only=True)
for mid in [188521, 177973]:
    r = con.execute("SELECT id,subject,from_name,date,body,archive_url FROM messages WHERE id=?", [mid]).fetchone()
    if not r: 
        print("no", mid); continue
    print("==== id",r[0],"|",r[3],"|",r[2])
    print("subj:", r[1])
    print("url:", r[5])
    print("body:")
    print((r[4] or "")[:1800])
    print()
con.close()
