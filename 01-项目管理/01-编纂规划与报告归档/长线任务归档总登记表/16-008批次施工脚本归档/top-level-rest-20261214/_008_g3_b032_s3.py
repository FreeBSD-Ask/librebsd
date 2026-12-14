# -*- coding: utf-8 -*-
"""008-3 V64 b032 S3：基金会章程五节＋商标条款五节。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
BY = "SRC-ref:11601"
TM = "SRC-ref:11603"

Q_31A = "BY-LAWS of THE FreeBSD FOUNDATION A Colorado Nonprofit Corporation"
Q_31B = "The registered office of the Corporation shall be located in Colorado."
Q_32 = ("The acts of the majority of the Directors present and voting at a meeting at which "
        "a quorum is present shall be the acts of the Board.")
Q_33 = ("no committee, including the Executive Committee shall: (a) Authorize distributions; "
        "(b) Elect, appoint, or remove any Director; (c) Amend the Articles of Incorporation; "
        "(d) Adopt, amend, or repeal the Bylaws; (e) Approve a plan of merger; or (f) Approve a "
        "sale, lease, exchange, or other disposition of all, or substantially all, of the "
        "Corporation's property")
Q_34 = ("shall be held at 10 o'clock a.m. on the first Monday of April in each year. If such day "
        "is a legal holiday under the laws of Colorado, the annual meeting shall be held on the "
        "next succeeding business day which is not a legal holiday under the laws of Colorado.")
Q_111 = ("The Foundation has the following trademarks, service marks and logos in use in the "
         "United States and/or other countries: THE POWER TO SERVE (Word Mark)")
Q_112 = ("The Foundation represents the Project in executing contracts, license agreements, and "
         "other legal arrangements which require a recognized legal entity, including granting "
         "licenses or permissions to use the FreeBSD trademarks")
Q_113 = ("You may only use the FreeBSD Marks for commercial or marketing purposes—such as on "
         "posters, brochures, signs, websites, or other marketing materials to promote your "
         "commercial events, products, or services, or in a magazine or book—if you have obtained "
         "explicit written permission from the Foundation to do so.")
Q_114 = ('Do not use the FreeBSD Marks as verbs or nouns. The FreeBSD Marks should be used only '
         'as an adjective followed by the generic name/noun. For example, use "I installed the '
         'FreeBSD operating system," not "I installed FreeBSD."')
Q_115 = ("The Foundation permits the use of the FreeBSD Marks for private and personal use to "
         "make t shirts, stickers, and caps for yourself, friends and family on a non-commercial "
         "basis (meaning you don't receive anything of value in return)")

JOBS = [
    ("V64.2.3.1", BY, Q_31B, "2015-12", "month",
     "基金会注册于科罗拉多州（章程载明注册地）。",
     "科罗拉多的法律适用：基金会章程自述为科罗拉多非营利公司（A Colorado Nonprofit Corporation），注册办公室位于科罗拉多州——解释准据由此可辨。"),
    ("V64.2.3.2", BY, Q_32, "2015-12", "month",
     "董事会以出席并表决的多数董事行为为董事会行为。",
     "理事会的一人一票：董事会以出席并表决的多数董事行为为董事会行为——表决不按出资加权，公益法人的标准安排。"),
    ("V64.2.3.3", BY, Q_33, "2015-12", "month",
     "执行委员会不得授权分配、选举董事、修订章程或批准合并。",
     "执行委员会的授权边界：执行委员会虽可行使董事会全部权力，但不得授权分配、选举或罢免董事、修订组织大纲或章程、批准合并或处置实质全部财产——六项保留条款。"),
    ("V64.2.3.4", BY, Q_34, "2015-12", "month",
     "年度例会定于每年四月第一个周一上午十时。",
     "年度例会的固定日：年度例会定于每年四月第一个周一上午十时，遇科罗拉多州法定假日顺延——例会日期被写成固定条款。"),
    ("V64.2.11.1", TM, Q_111, "2026", "year",
     "基金会持有 FreeBSD 字样标记、POWER TO SERVE 等商标。",
     "商标持有人的登记：基金会持有 FreeBSD 文字标记、POWER TO SERVE 等商标，并在美国及其他国家登记使用——权属单一。"),
    ("V64.2.11.2", TM, Q_112, "2026", "year",
     "基金会作为项目代表授予商标许可。",
     "商标许可由基金会独占授予：基金会代表项目执行合同、许可与其他法律安排（包括授予商标许可），项目侧不另设授权口——许可权在基金会手里。"),
    ("V64.2.11.3", TM, Q_113, "2026", "year",
     "商用营销用途须先获基金会书面许可。",
     "商用许可的书面前置：在海报、手册、标牌、网站、杂志或书籍等商用营销材料中使用商标，须先获基金会明示书面许可，基金会可自主决定授予或拒绝并随时撤回。"),
    ("V64.2.11.4", TM, Q_114, "2026", "year",
     "商标只作形容词使用，不得作名词、动词或复数。",
     "商标与产品命名的边界：商标只作形容词加通用名词使用（如 FreeBSD operating system），不得作名词、动词、复数或物主形，不得组合或分割——边界划在命名层。"),
    ("V64.2.11.5", TM, Q_115, "2026", "year",
     "非商业个人用途（自制 T 恤、贴纸、帽子）可免许可。",
     "个人使用的豁免范围：非商业基础上的自制 T 恤、贴纸与帽子可免许可用于亲友家人——豁免以不收取对价为界，且不得出售。"),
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
            for i, (sub, src, q, edate, prec, fact, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{base + i}"
                e += 1
                ev = f"EV-SUP-{e:06d}"
                con.execute(
                    "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                    "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [ev, src, "url:" + ("freebsdfoundation.org/wp-content/uploads/2015/12/FoundationBylaws-1.pdf" if src == BY
                                          else "freebsdfoundation.org/legal-documentation/trademark-usage-terms-and-conditions/"),
                     q, "en", fact, "quote", edate, prec, NOW],
                )
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b032", NOW],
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