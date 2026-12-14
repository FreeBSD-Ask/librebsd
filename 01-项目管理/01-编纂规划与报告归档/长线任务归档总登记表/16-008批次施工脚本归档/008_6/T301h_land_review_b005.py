# -*- coding: utf-8 -*-
"""008-6 · g6-b005 复核结果落库。
两部分：
  review_b005          42 条有效复核（V02 38 + V12 4）：机判（b005 新判）+ reviewer_a 判读；
                       reviewer_b 标注 channel-unavailable-20261207（子代理通道整会话挂，三次 15min 零进展）。
  missroute_b005       52 条 V12 误路由排除记录（旧 b002 56 条中被 joy 词条误拉者，已从 _g6 删除并归档）。
"""
import csv, duckdb

G6 = "04-现代研究文献/historical_claims_audit_g6.duckdb"
BATCH = "008-6-b005-review-20261207"
BATCH_JUDGE = "008-6-b005"

# reviewer_a 判读（T301f 产出）
ra = {}
for r in csv.DictReader(open("script/008_6/g6b005_reviewer_a.csv", encoding="utf-8")):
    ra[r["claim_id"]] = r

con = duckdb.connect(G6)

# --- 1) 有效复核 42 条 ---
valid = []
for fn in ("b001", "b002"):
    for r in csv.DictReader(open(f"script/008_6/batches_b005/{fn}.tsv", encoding="utf-8"), delimiter="\t"):
        valid.append(r["claim_id"])
print("有效复核:", len(valid))

con.execute("DROP TABLE IF EXISTS review_b005")
con.execute("""CREATE TABLE review_b005 (
  claim_id VARCHAR NOT NULL, vol VARCHAR,
  m_verdict VARCHAR, m_t INT, m_e INT, m_a INT, m_f INT, m_p INT, m_l INT,
  r_verdict VARCHAR NOT NULL, r_t INT, r_e INT, r_a INT, r_f INT, r_p INT, r_l INT,
  agree BOOLEAN NOT NULL, reason VARCHAR,
  reviewer_a VARCHAR, reviewer_b VARCHAR, adjudicator VARCHAR, batch VARCHAR NOT NULL)""")
con.execute("DELETE FROM review_b005 WHERE batch=?", [BATCH])

agree_n = 0
for cid in valid:
    m = con.execute("""select verdict,t,e,a,f,p,l from slot_assignment_g6
                       where claim_id=? and batch=?""", [cid, BATCH_JUDGE]).fetchone()
    a = ra[cid]
    r_verdict = a["verdict"]
    agree = (m[0] == r_verdict)
    if agree:
        agree_n += 1
    con.execute("""INSERT INTO review_b005 VALUES
      (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      [cid, a["batch"], m[0], m[1], m[2], m[3], m[4], m[5], m[6],
       r_verdict, int(a["T"]), int(a["E"]), int(a["A"]), int(a["F"]), int(a["P"]), int(a["L"]),
       agree, a["reason"],
       "008-6-reviewer_a", "channel-unavailable-20261207", "008-6-adjudicator", BATCH])
print(f"有效复核写入 {len(valid)}；机判-复核一致 {agree_n}/{len(valid)}")

# --- 2) 52 条误路由排除 ---
old_v12 = [r["claim_id"] for r in csv.DictReader(
    open("script/008_6/batches/b002.tsv", encoding="utf-8"), delimiter="\t")]
miss = [c for c in old_v12 if c not in set(valid)]
print("误路由排除:", len(miss))

con.execute("DROP TABLE IF EXISTS missroute_b005")
con.execute("""CREATE TABLE missroute_b005 (
  claim_id VARCHAR NOT NULL, old_target VARCHAR, old_verdict VARCHAR,
  r_verdict VARCHAR, reason VARCHAR, batch VARCHAR NOT NULL)""")
con.execute("DELETE FROM missroute_b005 WHERE batch=?", [BATCH])
for cid in miss:
    o = con.execute("""select target_uid,verdict from slot_superseded_b005
                       where claim_id=?""", [cid]).fetchone()
    a = ra.get(cid)
    con.execute("INSERT INTO missroute_b005 VALUES (?,?,?,?,?,?)",
                [cid, o[0] if o else "V-012", o[1] if o else None,
                 a["verdict"] if a else None,
                 a["reason"] if a else "（未判）", BATCH])
print("误路由写入", len(miss))

from collections import Counter
print("复核五态:", dict(con.execute("select r_verdict,count(*) from review_b005 where batch=? group by 1", [BATCH]).fetchall()))
print("机判五态:", dict(con.execute("select m_verdict,count(*) from review_b005 where batch=? group by 1", [BATCH]).fetchall()))
con.close()
