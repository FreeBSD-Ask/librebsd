# -*- coding: utf-8 -*-
"""007 已完成部分全量复核｜数据库重构 T1-T17 产物（只读、串行低内存）。临时脚本不入库。"""
import duckdb, os

ROOT = r"D:\librebsd"
C = duckdb.connect

def q(sql, path):
    con = C(path, read_only=True)
    try:
        con.execute("SET memory_limit='4GB'")
        return con.execute(sql).fetchall()
    finally:
        con.close()

def one(sql, path):
    r = q(sql, path)
    return r[0][0] if r else None

hc = os.path.join(ROOT, "04-现代研究文献/historical_claims.duckdb")
print("== A. historical_claims ==")
for t in ["raw_source", "evidence", "claim_evidence", "claim"]:
    print(f"  {t}:", one(f"SELECT count(*) FROM {t}", hc))
print("  claim missing:", one("SELECT count(*) FROM claim WHERE evidence_link_status='missing'", hc))
print("  evidence missing:", one("SELECT count(*) FROM evidence WHERE link_status='missing'", hc))
# PK/FK
cons = q("SELECT table_name, constraint_type, constraint_text FROM duckdb_constraints() WHERE constraint_type IN ('PRIMARY KEY','FOREIGN KEY') ORDER BY table_name", hc)
for row in cons:
    print("  cons:", row)

ft = os.path.join(ROOT, "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb")
print("\n== B. references_fulltext ==")
print("  fulltext_blocks:", one("SELECT count(*) FROM fulltext_blocks", ft))
print("  dup(ref,block):", one("SELECT count(*) FROM (SELECT reference_id,block_index FROM fulltext_blocks GROUP BY 1,2 HAVING count(*)>1) t", ft))
consft = q("SELECT table_name,constraint_type FROM duckdb_constraints() WHERE table_name='fulltext_blocks' AND constraint_type='PRIMARY KEY'", ft)
print("  fulltext_blocks PK:", consft)

db = os.path.join(ROOT, "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb")
print("\n== C. doubts_standalone ==")
print("  doubts_to_resolve:", q("SELECT count(*), count(DISTINCT id) FROM doubts_to_resolve", db))
print("  archive:", one("SELECT count(*) FROM doubts_archive_20260924", db))

print("\n== D. 代码库抽样（3 库）==")
code = {
    "freebsd": "03-原始史料库/01-代码仓库史料/02-FreeBSD/db/duckdb/freebsd.duckdb",
    "netbsd": "03-原始史料库/01-代码仓库史料/03-NetBSD/db/duckdb/netbsd.duckdb",
    "openbsd": "03-原始史料库/01-代码仓库史料/04-OpenBSD/db/duckdb/openbsd.duckdb",
}
for name, rel in code.items():
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print(f"  {name}: 库缺失")
        continue
    try:
        n = one("SELECT count(*) FROM commits", p)
        pk = one("SELECT count(*) FROM duckdb_constraints() WHERE table_name='commits' AND constraint_type='PRIMARY KEY'", p)
        uq = one("SELECT count(*) FROM duckdb_constraints() WHERE table_name='commit_files' AND constraint_type IN ('UNIQUE','PRIMARY KEY')", p)
        fk = one("SELECT count(*) FROM duckdb_constraints() WHERE table_name='commit_files' AND constraint_type='FOREIGN KEY'", p)
        print(f"  {name}: commits={n} commitsPK={pk} commit_files_uniq={uq} commit_files_fk={fk}")
    except Exception as e:
        print(f"  {name}: 查询异常 {e}")

print("\n== E. 存储版本 ==")
for name, rel in code.items():
    p = os.path.join(ROOT, rel)
    if os.path.exists(p):
        try:
            sv = one(f"SELECT tags FROM duckdb_databases() WHERE database_name='{name}'", p)
            print(f"  {name}:", sv)
        except Exception as e:
            print(f"  {name}: sv异常 {e}")
print("  historical_claims sv:", one("SELECT tags FROM duckdb_databases()", hc))