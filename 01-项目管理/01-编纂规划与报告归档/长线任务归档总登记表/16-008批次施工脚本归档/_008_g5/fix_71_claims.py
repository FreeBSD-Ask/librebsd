# -*- coding: utf-8 -*-
"""【受控修库】008-5 b111：把 CL-RM-500066 拆为 4 个单 ref claim（D3 每块头 ref 须等于 claim 首 evidence source）。
7.1.1←EV-SUP-006013(11567)；7.1.2←006011(11566)；7.1.4←006009+006010(11565)；7.1.5←006012(11566)。
事务 + 幂等 + 断言。"""
import datetime
import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b111-fix-20261212"

PLAN = [
    ("7.1.1", ["EV-SUP-006013"],
     "Capsicum 立项研究（2010 USENIX 论文）与 GSoC 暑期项目分属不同序列：2010 年 FreeBSD GSoC 十八项录取名单无 Capsicum（Watson 任导师的是 Audit Kernel Events）。"),
    ("7.1.2", ["EV-SUP-006011"],
     "Capsicum 资助清单两处不一致：USENIX 2010 论文致谢列 Google, Inc、Rothermere Foundation、NSERC，而设计留痕所记官网（已停用）列 Google、FreeBSD Foundation、DARPA；“Google Research Award”奖项名未获一手。"),
    ("7.1.4", ["EV-SUP-006009", "EV-SUP-006010"],
     "Capsicum 集成由 Google 开源项目办公室与 FreeBSD 基金会联合资助 Paweł Jakub Dawidek 完成（2013-12-17 公告），Watson 领导 Google 资助的 Capsicum 研究；均非 GSoC，归属辨别以经费来源为第一证。"),
    ("7.1.5", ["EV-SUP-006012"],
     "Capsicum 为轻量 OS capability 与沙箱框架（USENIX 2010 摘要，计划纳入 FreeBSD 9）；把它误并为 GSoC 暑期项目将虚增 GSoC 技术贡献。"),
]

con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
result = {}
for tag, evids, text in PLAN:
    row = con.execute("SELECT claim_id FROM claim WHERE claim_text=?", [text]).fetchone()
    if row:
        cid = row[0]
        print(tag, "claim 已存在", cid)
    else:
        m = con.execute("SELECT MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
        cid = "CL-RM-%d" % (m + 1)
        con.execute(
            "INSERT INTO claim(claim_id,claim_text,claim_type,time_precision,evidence_level,wording_gate,status,"
            "created_by,reviewed_by,created_at,updated_at,evidence_link_status,date_certainty) "
            "VALUES (?,?,'FACT','year','L3','attribution_allowed','supported',?,?,?,?,'linked','known')",
            [cid, text, BY, BY, now, now])
        print(tag, "新建", cid)
    result[tag] = cid
    for evid in evids:
        if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
            con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
        # 从旧 claim 摘除
        con.execute("DELETE FROM claim_evidence WHERE claim_id='CL-RM-500066' AND evidence_id=?", [evid])
con.execute("COMMIT")
print("RESULT:", result)
# 断言：每 claim 首 evidence source 对应块头
expect = {"7.1.1": "SRC-ref:11567", "7.1.2": "SRC-ref:11566", "7.1.4": "SRC-ref:11565", "7.1.5": "SRC-ref:11566"}
for tag, cid in result.items():
    rows = con.execute("""SELECT rs.source_id FROM claim_evidence ce JOIN evidence e ON e.evidence_id=ce.evidence_id
        JOIN raw_source rs ON rs.source_id=e.source_id WHERE ce.claim_id=? ORDER BY rs.source_id""", [cid]).fetchall()
    first = rows[0][0] if rows else None
    print(tag, cid, "->", first, "OK" if first == expect[tag] else "MISMATCH")
    assert first == expect[tag], (tag, first, expect[tag])
left = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id='CL-RM-500066'").fetchone()[0]
print("CL-RM-500066 剩余链接:", left)
con.close()
