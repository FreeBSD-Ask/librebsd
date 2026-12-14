# -*- coding: utf-8 -*-
"""008-3 V64 b029 S3：NetBSD 章程五节（3.6.1／3.6.2／3.6.3／3.6.5／3.12.5）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
BASE_ID = 500186  # 他线已占至 500185，本批自 500186 起，断言复核
SRC = None  # 由 S2 输出回填

Q_361 = ('An "Active Member" is a Member who (1) has committed code to the NetBSD source tree '
         'within the twelve months prior to such designation and (2) wishes to be considered an '
         'Active Member.')
Q_362 = ("When the Board of Directors, or other authorized agent of the Foundation, shall "
         "promulgate the list of Active Members, each Member shall have thirty (30) days to "
         "express his/her desire not to be considered an Active Member.")
Q_363 = ("If any Member wishes to be considered an Active Member, but has not committed code to "
         "the NetBSD Source Tree within the previous twelve months, s/he may petition the Board "
         "of Directors for Active Member status, stating why such status should be conferred.")
Q_365 = ("At such time as the number of Active Members reaches 500, a new Constitution shall be "
         "proposed which shall be ratified as a whole through a vote requiring affirmation of "
         "seventy five percent (75%) of the Active Members.")
Q_3125 = ("This Constitution, together with any other documents which may define the roles, "
          "rights and responsibilities of any Member of the Foundation, shall as a whole be of "
          "such limited size and complexity that the member to which these documents pertain "
          "could reasonably be expected to comprehend any and all of the contents of these "
          "documents with a reasonable effort within a period of three months.")


def main(apply: bool) -> int:
    import sys as _sys
    src = _sys.argv[2] if len(_sys.argv) > 2 else "SRC-ref:11597"
    if not apply:
        print("[dry-run]", src)
        return 0
    anchor = "url:www.netbsd.org/foundation/bylaws.html"
    JOBS = [
        ("V64.3.6.1", Q_361, "活跃成员以最近十二个月在 NetBSD 源码树中有提交为界（且本人愿意被计入）。",
         "活跃成员的十二月线：以最近十二个月在源码树中有提交为界，且须本人愿意被计入——活跃是客观提交与主观意愿的双重条件。"),
        ("V64.3.6.2", Q_362, "活跃名册公布后，会员有三十天声明退出活跃名单。",
         "三十天异议期的设置：名册公布后会员有三十天声明退出——异议期给了会员退出活跃名单的窗口，名单不是单向认定。"),
        ("V64.3.6.3", Q_363, "未达十二个月门槛但希望计入活跃者，可向理事会申诉说明理由。",
         "未达门槛者的申诉：未达十二个月门槛但希望计入活跃者，可向理事会申诉说明理由——申诉通道为门槛之外的例外保留入口。"),
        ("V64.3.6.5", Q_365, "活跃会员达五百人时须另拟新宪，经 75% 表决整体批准。",
         "五百人触发的制宪门槛：活跃会员达五百人即须另拟新宪，经 75% 表决整体批准——规模设自毁条款，五百人是制度切换的临界点。"),
        ("V64.3.12.5", Q_3125, "章程与相关文书须整体篇幅有限，使会员三个月内可凭合理努力通读。",
         "章程的可读性要求：章程与相关文书须整体篇幅有限，使会员三个月内可凭合理努力通读——可读性被写成制度义务，复杂度设上限。"),
    ]
    con = duckdb.connect(CLM_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            e = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) "
                "FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'"
            ).fetchone()[0]
            maxc = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)),0) "
                "FROM claim WHERE claim_id LIKE 'CL-RM-%'"
            ).fetchone()[0]
            assert maxc < BASE_ID, f"号段被占: max={maxc} base={BASE_ID}"
            out = []
            for i, (sub, q, fact, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{BASE_ID + i}"
                e += 1
                ev = f"EV-SUP-{e:06d}"
                con.execute(
                    "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                    "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [ev, src, anchor, q, "en", fact, "quote", "2026", "year", NOW],
                )
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b029", NOW],
                )
                con.execute(
                    "INSERT INTO claim_evidence (claim_id,evidence_id,role,created_at)"
                    " VALUES (?,?,?,?)", [cid, ev, "supporting", NOW],
                )
                out.append((sub, cid, ev))
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    finally:
        con.close()
    for x in out:
        print("\t".join(x))
    return 0


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))