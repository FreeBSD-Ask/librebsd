"""只读：查 changelog.duckdb entries 结构 + 最大 id + 最近 3 条。"""
import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
con = duckdb.connect(DB, read_only=True)
print("== 表 ==")
for r in con.execute("SELECT table_name FROM duckdb_tables() ORDER BY 1").fetchall():
    print("  ", r)
print("\n== entries 列 ==")
for r in con.execute("SELECT column_name,data_type,is_nullable FROM duckdb_columns() WHERE table_name='entries' ORDER BY column_index").fetchall():
    print("  ", r)
print("\n== max(id) ==")
print("  ", con.execute("SELECT max(id) FROM entries").fetchone()[0])
print("\n== 最近 3 条 ==")
for r in con.execute("SELECT id,date,entry_order,substr(summary,1,70) FROM entries ORDER BY id DESC LIMIT 3").fetchall():
    print("  ", r)
con.close()
