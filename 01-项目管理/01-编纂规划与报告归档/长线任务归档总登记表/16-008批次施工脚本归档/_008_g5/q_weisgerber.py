# -*- coding: utf-8 -*-
import duckdb
con = duckdb.connect("03-原始史料库/11-邮件列表史料/03-openbsd/duckdb/openbsd_mail.duckdb", read_only=True)
rows = con.execute("SELECT id,message_id,subject,from_name,date FROM messages WHERE from_name LIKE '%Weisgerber%' AND (body LIKE '%MPLS%' OR body LIKE '%GSoC%' OR body LIKE '%Google%' OR body LIKE '%summer%code%') ORDER BY date LIMIT 20").fetchall()
print("Weisgerber MPLS/GSoC hits:", len(rows))
for r in rows:
    print(r[0], r[4], "|", r[3], "|", r[2])
con.close()
