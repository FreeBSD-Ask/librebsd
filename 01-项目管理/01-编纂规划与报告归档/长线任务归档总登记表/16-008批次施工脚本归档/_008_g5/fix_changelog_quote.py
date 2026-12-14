# -*- coding: utf-8 -*-
import duckdb
DB="01-项目管理/00-变更记录/changelog.duckdb"
c=duckdb.connect(DB)
row=c.execute("SELECT content FROM entries WHERE id=4024").fetchone()
if not row: print("no 4024"); c.close(); raise SystemExit
txt=row[0]
n=txt.count("\u300c")+txt.count("\u300d")+txt.count("\u300e")+txt.count("\u300f")
print("直角引号 in changelog 4024:", n)
if n:
    new=txt.replace("\u300c","\u201c").replace("\u300d","\u201d").replace("\u300e","\u2018").replace("\u300f","\u2019")
    c.execute("UPDATE entries SET content=? WHERE id=4024", [new])
    print("updated, residual:", new.count("\u300c")+new.count("\u300d"))
c.close()
