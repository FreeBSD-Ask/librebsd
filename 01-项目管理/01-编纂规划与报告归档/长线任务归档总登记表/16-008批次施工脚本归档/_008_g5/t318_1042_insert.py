"""【敏感写·S3 claim 登记】008-5 T318 首批：为 V68 10.4.2「导师峰会演讲的经验取径」登记 2 条 claim。
来源 ref 10115/10116（academic_work→抬头 学术记载；Kamil 第一人称→L4）。号：CL-RM-499671/2、EV-SUP-005636/7。
幂等：已存在则跳过。运行前外部已 guard PASS、lock acquire；运行后 guard、lock release。"""
import datetime
import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b001-20261209"

CLAIMS = [
    ("NetBSD 在 2018 年编程之夏获 9 个项目名额；首次任导师的 Kamil Rytarowski 与 Christos Zoulas 共同指导 3 名学生，其中 2 人成功完成编码期。",
     "SRC-ref:10115", "url:netbsd.org/~kamil/gsoc2018_mentor_summit.html",
     "In 2018 there were 9 project slots for The NetBSD Foundation. Together with Christos Zoulas, I've mentored 3 students this year. Two of them finished the coding periods successfully.",
     "2018 GSoC NetBSD 9 名额；Kamil+Christos 带 3 学生、2 人完成编码期。"),
    ("NetBSD 的 2019 年编程之夏导师峰会演讲以 NetBSD 9 的质量改进工具（sanitizers、fuzzers、debuggers、静态代码分析）为主线，沿用同一导师视角。",
     "SRC-ref:10116", "url:netbsd.org/~kamil/GSoC2019.html",
     "quality improvement tools (sanitizers, fuzzers, debuggers, static code analysis)",
     "2019 GSoC 导师峰会演讲以 NetBSD 9 质量改进工具（sanitizers 等）为主线。"),
]

con = duckdb.connect(DB)
# 动态取号（须在 lock 持有时运行）
m = con.execute("SELECT MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
cids = ["CL-RM-%d" % (m + 1), "CL-RM-%d" % (m + 2)]
me = con.execute("SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
evids = ["EV-SUP-%06d" % (me + 1), "EV-SUP-%06d" % (me + 2)]
print("将用 claims:", cids, "evidence:", evids)
# 幂等/号段断言
assert con.execute("SELECT count(*) FROM claim WHERE claim_id IN (?,?)", cids).fetchone()[0] == 0
assert con.execute("SELECT count(*) FROM evidence WHERE evidence_id IN (?,?)", evids).fetchone()[0] == 0
for i, (ctext, sid, anchor, quote, fact) in enumerate(CLAIMS):
    cid, evid = cids[i], evids[i]
    con.execute(
        "INSERT INTO claim(claim_id,claim_text,claim_type,time_precision,evidence_level,wording_gate,status,"
        "created_by,reviewed_by,created_at,updated_at,evidence_link_status,date_certainty) "
        "VALUES (?,?,'FACT','year','L4','attribution_allowed','supported',?,'gate:audit_supplement_chain',?,?,'linked','unknown')",
        [cid, ctext, BY, now, now])
    con.execute(
        "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
        "event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status) "
        "VALUES (?,?,?,?,'en',?,'quote',NULL,'year',0.95,?,'checked',?,?,'linked')",
        [evid, sid, anchor, quote, fact, BY, now, now])
    con.execute(
        "INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)",
        [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id IN (?,?)", cids).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id IN (?,?)", evids).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id IN (?,?)", cids).fetchone()[0]
print("claims=%d evidence=%d links=%d | %s %s" % (n1, n2, n3, cids, evids))
assert (n1, n2, n3) == (2, 2, 2)
con.close()