"""只读：取 15 条 card/stub 源的 reference 著录（title/url/file_path），判可抓性。"""
import duckdb

FT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
REF = ["6201", "2512", "10912", "11034", "2083", "2112"]
con = duckdb.connect(FT, read_only=True)
print("== reference 列 ==")
print([r[0] for r in con.execute("SELECT column_name FROM duckdb_columns() WHERE table_name='reference'").fetchall()])
for rid in REF:
    row = con.execute("SELECT * FROM reference WHERE id=?", [rid]).fetchone()
    cols = [d[0] for d in con.description]
    d = dict(zip(cols, row)) if row else {}
    print("\n---", rid)
    for k in ("title", "author", "url", "file_path", "source_type", "year", "notes"):
        if k in d:
            print("   %s: %s" % (k, str(d[k])[:180]))
con.close()