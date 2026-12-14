# -*- coding: utf-8 -*-
"""【受控修库·批量】订正 6 个 FreeBSD Wiki 年度项目页 ref 的 source_type：
academic_work（迁移投影待核默认，tier_basis 自述“类型标待文献线核”）→ official_doc，
tier_basis 改写为与已复核的 10162/10165/10108 同式“项目自维护 Wiki 年度项目页（source_tier=primary）”。
范围：10161（2015）／10163（2017）／10164（2018）／10203（2021）／10204（2023）／10205（2024）。
影响面：树内仅 10205 被 DOC_MINE 块引用（5.6.1，抬头“官方文档”），修后 PASS；其余 5 个无块引用。
事务 + 逐行断言 + 幂等。"""
import datetime

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
RIDS = ["10161", "10163", "10164", "10203", "10204", "10205"]
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
TB = "项目自维护 Wiki 年度项目页（source_tier=primary）"

con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
changed = 0
for rid in RIDS:
    sid = "SRC-ref:" + rid
    r = con.execute("SELECT source_type FROM raw_source WHERE source_id=?", [sid]).fetchone()
    assert r, "缺行 " + sid
    if r[0] == "official_doc":
        print(sid, "已是 official_doc，跳过")
        continue
    assert r[0] == "academic_work", "%s 旧值异常 %r" % (sid, r[0])
    con.execute("UPDATE raw_source SET source_type='official_doc', tier_basis=?, updated_at=? WHERE source_id=?",
                [TB, now, sid])
    changed += 1
con.execute("COMMIT")
for rid in RIDS:
    sid = "SRC-ref:" + rid
    t = con.execute("SELECT source_type FROM raw_source WHERE source_id=?", [sid]).fetchone()[0]
    assert t == "official_doc", sid
print("updated %d rows; 6 refs now official_doc" % changed)
con.close()