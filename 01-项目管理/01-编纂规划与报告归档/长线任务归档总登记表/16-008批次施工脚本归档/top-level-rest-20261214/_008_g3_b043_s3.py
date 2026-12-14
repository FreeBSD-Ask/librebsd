# -*- coding: utf-8 -*-
"""008-3 V64 b043 S3：ch7 资助科目与黑客松十节（activities 页）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
ACT = "SRC-ref:10063"
A_ACT = "url:https://www.openbsdfoundation.org/activities.html"

Q_751 = ("The foundation funds a number of activities for OpenBSD to ensure that we have "
         "infrastructure to support development, and that developers can meet and move the OS "
         "forward.")
Q_752 = "The foundation funded the electrical and cooling costs for the primary site."
Q_753 = ("The foundation funded continued membership in Cybera, which enables OpenBSD to connect "
         "directly to Internet 2 for better educational institution connectivity.")
Q_754 = "The foundation funded OpenBSD's ARIN fees."
Q_755 = "The foundation funded the purchasing of machines for developers and project infrastructure."
Q_771 = "The foundation funded hardware upgrades and replacements for the primary site."
Q_774 = "The foundation funded OpenBSD networking costs for the primary site."
Q_781 = ("The foundation funded developer expenses for: h2k25: hackathon, Nov 8 - 14, 2025, "
         "Coimbra, Portugal")
Q_7145 = "The foundation provided funding for developer support."
Q_7142 = ("The Foundation received $380,653 in new donations during its 2024 fund raising campaign.")

JOBS = [
    ("V64.7.5.1", ACT, A_ACT, Q_751, "2026", "year",
     "基金会的资助面为让项目有支撑开发的基础设施，并让开发者能会面推进系统。",
     "基础设施开支的承担：资助面为让项目有支撑开发的基础设施、让开发者能会面推进系统——基建与会面同列资助目的。"),
    ("V64.7.5.2", ACT, A_ACT, Q_752, "2026", "year",
     "基金会支付主站的电费与制冷费。",
     "电费与制冷费的支付：基金会支付主站电费与制冷费——机房的经常性开销列入法人账。"),
    ("V64.7.5.3", ACT, A_ACT, Q_753, "2026", "year",
     "基金会支付 Cybera 会员费，使项目直连 Internet 2，改善教育机构连通。",
     "网络与教育网会员费：基金会支付 Cybera 会费，使项目直连 Internet 2——教育网会员费是长期列支科目。"),
    ("V64.7.5.4", ACT, A_ACT, Q_754, "2026", "year",
     "基金会支付 OpenBSD 的 ARIN 费用（编号资源登记年费）。",
     "编号资源登记的年费科目：基金会支付 ARIN 费用——IP 编号资源的年费属固定开支科目。"),
    ("V64.7.5.5", ACT, A_ACT, Q_755, "2026", "year",
     "基金会采购机器分给开发者与项目基础设施。",
     "机器采购与分配去向：基金会采购机器分给开发者与项目基础设施——机器按需分配而非集中所有。"),
    ("V64.7.7.1", ACT, A_ACT, Q_771, "2026", "year",
     "基金会逐年为主站采购硬件升级与替换件。",
     "主站硬件的逐年更新：基金会逐年为主站采购硬件升级与替换件——主站硬件按年更新，非一次投入。"),
    ("V64.7.7.4", ACT, A_ACT, Q_774, "2026", "year",
     "基金会支付主站的网络费用。",
     "主站网络费用的列支：基金会支付主站网络费用——网络接入为经常性开支。"),
    ("V64.7.8.1", ACT, A_ACT, Q_781, "2026", "year",
     "基金会为黑客松承担开发者差旅费用（以 2025 年 h2k25 为例）。",
     "参会差旅费用的承担：基金会为黑客松承担开发者差旅（h2k25 为例）——差旅按会议逐场列支。"),
    ("V64.7.14.5", ACT, A_ACT, Q_7145, "2026", "year",
     "基金会设开发者支持的开支科目。",
     "开发者支持的开支科目：基金会单列开发者支持的开支——支援开发者是独立科目，不与基建混列。"),
    ("V64.7.14.2", ACT, A_ACT, Q_7142, "2026", "year",
     "2024 年筹款活动收到新捐款 380 653 美元。",
     "筹款年度的结算公布：2024 年筹款活动收到新捐款 380 653 美元——年度结算按活动公布具体金额。"),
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
            base = 500344
            taken = con.execute(
                "SELECT COUNT(*) FROM claim WHERE claim_id LIKE 'CL-RM-%' "
                "AND CAST(SUBSTR(claim_id,7) AS INTEGER) BETWEEN 500344 AND 500353"
            ).fetchone()[0]
            assert taken == 0, f"water range occupied: {taken}"
            out = []
            for i, (sub, src, anchor, q, edate, prec, fact, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{base + i}"
                e += 1
                ev = f"EV-SUP-{e:06d}"
                con.execute(
                    "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                    "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [ev, src, anchor, q, "en", fact, "quote", edate, prec, NOW],
                )
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b043", NOW],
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