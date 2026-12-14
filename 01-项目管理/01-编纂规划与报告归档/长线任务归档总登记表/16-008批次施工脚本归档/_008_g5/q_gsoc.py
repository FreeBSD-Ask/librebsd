# -*- coding: utf-8 -*-
import duckdb
con = duckdb.connect("03-原始史料库/11-邮件列表史料/03-openbsd/duckdb/openbsd_mail.duckdb", read_only=True)
rows = con.execute("""SELECT id,subject,from_name,CAST(date AS VARCHAR),archive_url FROM messages 
 WHERE (subject LIKE '%Summer of Code%' OR subject LIKE '%GSoC%' OR body LIKE '%Google Summer of Code%')
   AND (CAST(date AS VARCHAR) LIKE '2014%' OR CAST(date AS VARCHAR) LIKE '2015%')
 ORDER BY date LIMIT 40""").fetchall()
print("hits:", len(rows))
for r in rows:
    print(r[0], r[3][:10], "|", r[2], "|", r[1], "|", (r[4] or "")[:55])
con.close()
