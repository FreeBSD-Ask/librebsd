"""订正 b051 日期：claim CL-RM-499878／evidence EV-SUP-005808 的日期由 2014-07-01 改为 2014-02-25。

依据：ref 11487 邮件头 Date: 2014-02-25 0:02:57；同源既有 evidence EV-SUP-005681 亦记 2014-02-25。
"""
import duckdb

HC = "04-现代研究文献/historical_claims.duckdb"
CID = "CL-RM-499878"
EID = "EV-SUP-005808"

h = duckdb.connect(HC)
h.execute("BEGIN TRANSACTION")
old = h.execute("SELECT claim_text,time_start,time_end FROM claim WHERE claim_id=?", [CID]).fetchone()
assert old, "claim 不存在"
txt = old[0].replace("2014 年 7 月 1 日", "2014 年 2 月 25 日")
h.execute("UPDATE claim SET claim_text=?, time_start=?, time_end=? WHERE claim_id=?",
          [txt, "2014-02-25", "2014-02-25", CID])
h.execute("UPDATE evidence SET event_date=?, anchor=? WHERE evidence_id=?",
          ["2014-02-25", "url:marc.info/?l=openbsd-misc&m=139328676904326#usual-disclaimer", EID])
chk = h.execute("SELECT claim_text,time_start FROM claim WHERE claim_id=?", [CID]).fetchone()
assert "2014 年 2 月 25 日" in chk[0], "claim 日期未改"
e = h.execute("SELECT event_date FROM evidence WHERE evidence_id=?", [EID]).fetchone()
assert e[0] == "2014-02-25", "evidence 日期未改"
h.execute("COMMIT")
print("fixed:", chk[1], e[0], txt[:60])
h.close()