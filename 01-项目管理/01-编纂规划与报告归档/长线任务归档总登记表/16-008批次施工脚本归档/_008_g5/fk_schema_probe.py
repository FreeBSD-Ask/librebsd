"""【只读】查 claim_evidence 精确列定义/行数/反向引用，评估整表重建 FK 手术可行性。"""
import duckdb

CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
con = duckdb.connect(CLAIM_DB, read_only=True)

print("== claim_evidence 列 ==")
for r in con.execute("SELECT column_name,data_type,is_nullable,column_default FROM duckdb_columns() WHERE table_name='claim_evidence' ORDER BY column_index").fetchall():
    print("  ", r)

print("\n== 行数 ==")
print("  claim_evidence:", con.execute("SELECT count(*) FROM claim_evidence").fetchone()[0])
print("  evidence:", con.execute("SELECT count(*) FROM evidence").fetchone()[0])
print("  claim:", con.execute("SELECT count(*) FROM claim").fetchone()[0])

print("\n== 是否有表以 FK 引用 claim_evidence（反向引用，DROP 前须确认） ==")
ref = con.execute("""
  SELECT database_name,schema_name,table_name,constraint_text FROM duckdb_constraints()
  WHERE constraint_type='FOREIGN KEY' AND constraint_text LIKE '%claim_evidence%'
""").fetchall()
print("  反向引用:", ref if ref else "无")

print("\n== evidence 入向 FK 计数（应仅 claim_evidence 1 条） ==")
inc = con.execute("""
  SELECT table_name,constraint_text FROM duckdb_constraints()
  WHERE constraint_type='FOREIGN KEY' AND constraint_text LIKE '%REFERENCES evidence%'
""").fetchall()
for r in inc:
    print("  ", r)
con.close()
