# -*- coding: utf-8 -*-
"""只读：查邮件 829071 全文（freebsd-advocacy 库）。"""
import duckdb

con = duckdb.connect("03-原始史料库/11-邮件列表史料/freebsd-advocacy.duckdb", read_only=True)
print([r[0] for r in con.execute("DESCRIBE messages").fetchall()])
row = con.execute(
    "SELECT id, subject, author, date, body FROM messages WHERE id=829071").fetchone()
print("SUBJ:", row[1]); print("AUTHOR:", row[2]); print("DATE:", row[3])
print("BODY:")
print(row[4])
con.close()
