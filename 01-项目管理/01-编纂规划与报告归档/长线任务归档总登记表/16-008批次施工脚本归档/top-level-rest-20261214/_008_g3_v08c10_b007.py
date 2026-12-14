# -*- coding: utf-8 -*-
"""008-3 V08 第10章补证批 b007：V08.10.3.1／10.3.5（1972 公开演示；ref10264 复用，D2）。"""
import sys
import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"
SRC = "SRC-ref:10264"
ANCHOR = "ref10264#url"

Q1 = ("In October 1972, Kahn organized a large, very successful demonstration of the "
      "ARPANET at the International Computer Communication Conference (ICCC).")
Q2 = "This was the first public demonstration of this new network technology to the public."

CLAIMS = {
    "10.3.1": ("首届公开演示于 1972 年 10 月由 Kahn 在 ICCC（国际计算机通信会议）组织，"
               "是一次大规模且非常成功的 ARPANET 演示。", ["q1"],
               "1972 年 10 月 Kahn 在 ICCC 组织大规模 ARPANET 公开演示。"),
    "10.3.5": ("该演示是这一新网络技术首次向公众公开演示，标志网络研究共同体建设的制度起点。", ["q2"],
               "该演示是 ARPANET 新网络技术首次向公众公开演示。"),
}
QMAP = {"q1": Q1, "q2": Q2}


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run] 2 claims")
        return 0
    con = duckdb.connect(CLM_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            m = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)),0) "
                "FROM claim WHERE claim_id LIKE 'CL-RM-%'"
            ).fetchone()[0]
            e = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) "
                "FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'"
            ).fetchone()[0]
            out = []
            for sub, (text, qkeys, fact) in CLAIMS.items():
                m += 1
                cid = f"CL-RM-{m}"
                evs = []
                for qk in qkeys:
                    e += 1
                    ev = f"EV-SUP-{e:06d}"
                    con.execute(
                        "INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang,"
                        " fact_text, evidence_kind, event_date, event_date_precision, created_at)"
                        " VALUES (?,?,?,?,?,?,?,?,?,?)",
                        [ev, SRC, ANCHOR, QMAP[qk], "en", fact, "quote",
                         "1972-10", "month", NOW],
                    )
                    evs.append(ev)
                con.execute(
                    "INSERT INTO claim (claim_id, claim_text, claim_type, evidence_level,"
                    " status, created_by, created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, text, "FACT", "L3", "supported", "supplement:V08-b007", NOW],
                )
                for ev in evs:
                    con.execute(
                        "INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at)"
                        " VALUES (?,?,?,?)", [cid, ev, "supporting", NOW],
                    )
                out.append((sub, cid, evs))
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    finally:
        con.close()
    for sub, cid, evs in out:
        print(f"{sub}\t{cid}\t{','.join(evs)}")
    return 0


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))
