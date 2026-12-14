# -*- coding: utf-8 -*-
"""008-3 V64 b035 S3：NetBSD 章程八节（4.8.2—4.12.2）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
BY = "SRC-ref:11600"
A_BY = "url:www.netbsd.org/foundation/bylaws.html"

Q_482 = ("The President shall be the chief executive officer of the Foundation and shall have "
         "general and active management of the business and affairs of the Foundation (other than "
         "the management of projects managed by a Project Management Committee), subject to the "
         "direction and approval of the Board of Directors.")
Q_483 = ("The Secretary shall keep accurate records of the acts and proceedings of all meetings of "
         "the Members and Directors. The Secretary shall give all notices required by law and by "
         "these Bylaws. In addition, the Secretary shall have general charge of the corporate "
         "books and records and of the corporate seal.")
Q_484 = ("The Treasurer shall have custody of all corporate funds and financial records, shall "
         "keep full and accurate accounts of receipts and disbursements and render accounts "
         "thereof at the Annual Meetings of Members.")
Q_4101 = ("The Foundation shall maintain a trademark that is as strong as possible, which shall be "
          "licensable by the Board of Directors to other parties.")
Q_4103 = ("The Foundation may hold intellectual property in the form of Statutory Invention "
          "Registrations (SIRs) and Copyrights. Licenses to these SIRs and Copyrights may be "
          "freely assigned in accordance with the Spirit of this Constitution by the Board of "
          "Directors.")
Q_4104 = ("The term \"Perpetual License\" shall be taken to mean a world-wide, irrevocable, "
          "non-exclusive, paid-up and royalty free license to freely copy and use in any manner "
          "whatsoever the property covered by any and all of the SIRs and copyrights assigned to "
          "the Foundation")
Q_4121 = ("The Foundation shall keep correct and complete books and records of accounts and shall "
          "keep minutes of the proceedings of its Members, Board of Directors and committees of "
          "Directors.")
Q_4122 = ("At each Annual Meeting the Members shall transact all business relevant to the affairs "
          "of the Foundation.")

JOBS = [
    ("V64.4.8.2", Q_482, "会长为基金会首席执行官，对业务与事务负一般与积极管理之责（PMC 管理的项目除外）。",
     "会长作为法人代表：会长为基金会首席执行官，对业务与事务负一般与积极管理之责，PMC 管理的项目除外——对外代表与签署文书随 CEO 身份而来。"),
    ("V64.4.8.3", Q_483, "秘书掌会议记录、法定通知、法人账簿与印章。",
     "秘书的会议记录职责：秘书掌会议记录、法定通知、法人账簿与印章——文书与印章的保管是秘书的核心职责。"),
    ("V64.4.8.4", Q_484, "司库保管全部资金与财务记录，逐笔记账并在年会报告。",
     "司库的资金保管与报告责任：司库保管全部资金与财务记录，逐笔记录收支并在年会交代——资金与账目的责任集中于一人。"),
    ("V64.4.10.1", Q_4101, "基金会须维持尽可能强的商标，并可授权理事会许可他方使用。",
     "商标权属的法人持有：基金会须维持尽可能强的商标，由理事会许可他方使用——权属归法人，许可权在理事会。"),
    ("V64.4.10.3", Q_4103, "章程设知识产权专章：SIR 与版权可由理事会依宪法精神自由许可。",
     "知识产权条款的专章：章程单设知识产权一章，SIR 与版权可由理事会依宪法精神自由许可——权属与许可在此定规。"),
    ("V64.4.10.4", Q_4104, "章程定义「永久许可」为全球、不可撤销、非独占、免费许可，可自由复制与使用。",
     "免费再分发的章程承诺：章程定义「永久许可」为全球、不可撤销、非独占、免费（royalty free）许可，可自由复制与使用——系统须保持可自由获得与再分发。"),
    ("V64.4.12.1", Q_4121, "基金会须保存完整账簿与记录，并留存会员、理事会与委员会会议的纪要。",
     "账簿与记录的法定要求：基金会须保存完整账簿与记录，并留存会员、理事会与委员会的会议纪要——会议与账目皆须书面留存。"),
    ("V64.4.12.2", Q_4122, "年度会员会须处理与基金会事务相关的全部事项。",
     "年会上的事务交代：年度会员会须处理与基金会事务相关的全部事项——年会不是仪式，而是事务交代的法定场合。"),
]


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run]", len(JOBS))
        return 0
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
            base = maxc + 1
            out = []
            for i, (sub, q, fact, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{base + i}"
                e += 1
                ev = f"EV-SUP-{e:06d}"
                con.execute(
                    "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                    "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [ev, BY, A_BY, q, "en", fact, "quote", "2026", "year", NOW],
                )
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b035", NOW],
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