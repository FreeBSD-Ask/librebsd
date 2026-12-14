# -*- coding: utf-8 -*-
"""【受控修库】订正 SRC-ref:10032 的 source_type：academic_work（迁移投影待核默认）→ official_doc。
依据：FreeBSD 官方项目页 FreeBSD Summer of Code 2005（people.freebsd.org/~rodrigc/），tier_basis 自述
“路径与类型标待文献线核”。影响面：引用 CL-RM-498875／CL-RM-498886 的 DOC_MINE 块抬头均为“官方文档”，
修后三处（V68 1.3.2／1.6.4／5.5.5）转 PASS。事务 + 断言 + 幂等。"""
import datetime
import time

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
SID = "SRC-ref:10032"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
r = con.execute("SELECT source_type FROM raw_source WHERE source_id=?", [SID]).fetchone()
assert r, "raw_source 行不存在"
if r[0] == "official_doc":
    print("已是 official_doc，跳过")
    con.execute("COMMIT")
    con.close()
    raise SystemExit(0)
assert r[0] == "academic_work", "旧值非 academic_work: %r" % (r[0],)
n_ev = con.execute("SELECT count(*) FROM evidence WHERE source_id=?", [SID]).fetchone()[0]
con.execute("UPDATE raw_source SET source_type='official_doc', updated_at=? WHERE source_id=?", [now, SID])
chk = con.execute("SELECT source_type FROM raw_source WHERE source_id=?", [SID]).fetchone()[0]
assert chk == "official_doc"
con.execute("COMMIT")
print("source_type: academic_work -> official_doc | evidence rows=%d" % n_ev)
con.close()