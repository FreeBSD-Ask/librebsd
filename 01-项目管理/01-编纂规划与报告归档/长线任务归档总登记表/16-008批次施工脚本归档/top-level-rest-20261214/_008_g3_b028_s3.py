# -*- coding: utf-8 -*-
"""008-3 V64 b028 S3：提交指南四节＋基金会／委员会三节。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"
BASE_ID = 500164  # 水位锁 dg3-b028-v64 预留段 500164—500175

GUIDE = "SRC-ref:11509"
FOUND = "SRC-ref:11595"
COM = "SRC-ref:11596"
A_GUIDE = "url:www.netbsd.org/developers/commit-guidelines.html"
A_G2 = "url:www.netbsd.org/developers/commit-guidelines.html#block2"
A_FO = "url:www.netbsd.org/foundation/"
A_CO = "url:www.netbsd.org/foundation/executive-committees.html"

Q_71 = ("Commit only code you are familiar with. If you are not sure if the code you plan to "
        "commit is acceptable (e. g. when taking code that was submitted with a problem "
        "report), ask a developer who is familiar with that part of the system for review. If "
        "you're new to the Project, check with your sponsor.")
Q_45 = ('"Obvious" fixes can be committed without any prior discussion or review. (The '
        'definition of "obvious" in the GCC Project is: "could not possibly cause anyone to '
        'object." We adopt this definition here)')
Q_101 = "The more intrusive your changes are the higher is the level of required prior approval."
Q_41 = ("Implementing (significant) new features requires a prior discussion on an appropriate "
        "technical mailing list.")
Q_42 = ("Adding a completely new package (e.g. openldap) requires prior discussion on a mailing "
        "list and approval from core.")
Q_TAINT = ("If you commit code that was not written by yourself, double check that the license on "
           "that code permits import into the NetBSD source repository, and permits free "
           "distribution. Check with the author(s) of the code, make sure that they were the sole "
           "author of the code and verify with them that they did not copy any other code.")
Q_FO = ("The Board members were elected by the NetBSD Developer community, following the Board "
        "election procedure.")
Q_CO = ("Per Section 5.9 of the bylaws of The NetBSD Foundation, the following executive "
        "committees were formed on January 14, 2003, and amended on March 11, 2003: finance and "
        "membership. pkgsrc-pmc was formed on December 02, 2003. concom was formed on August 10, "
        "2016.")
Q_95 = ('To establish technical guidance over the creation and maintenance of the core '
        '"open-source" operating system software products of the Foundation.')

JOBS = [
    ("V64.3.7.1", GUIDE, A_GUIDE, Q_71, "2026", "year",
     "提交者只提交自己熟悉的代码，越出熟悉范围须先请该领域开发者评审，新人须先找保荐人。",
     "提交权的技术边界：提交者只提交自己熟悉的代码；越出熟悉范围须先请该领域开发者评审，新人须先找保荐人。提交权以熟悉度为界，以保荐人为入口。"),
    ("V64.3.4.5", GUIDE, A_GUIDE, Q_45, "2026", "year",
     "显然不会引起异议的修补可免讨论与复审（定义借用 GCC：不可能引起任何人异议）。",
     "明显修补的免审界线：显然不会引起异议的修补可免讨论与复审——定义直接借用 GCC 的措辞。免审以「无人可异议」为限，界线极窄。"),
    ("V64.3.10.1", GUIDE, A_GUIDE, Q_101, "2026", "year",
     "改动侵入度越高，所需前置批准层级越高。",
     "侵入度与审批层级：改动侵入度越高，所需前置批准层级越高——分级门槛与侵入度直接挂钩，形成阶梯式的许可结构。"),
    ("V64.3.4.1", GUIDE, A_GUIDE, Q_41, "2026", "year",
     "实现重要新功能须先在适当的技术邮件列表先行讨论。",
     "重大改动的预先核准：实现重要新功能须先在适当的技术邮件列表先行讨论——讨论是批准的前置，异步列表是制度要求的议事场。"),
    ("V64.3.4.2", GUIDE, A_GUIDE, Q_42, "2026", "year",
     "新增整包（如 openldap）须先在列表讨论并经核心批准。",
     "整包新增的准入程序：新增整包（如 openldap）须先在列表讨论并经核心批准——双重门槛：列表讨论加核心批准，比普通修补多一层。"),
    ("V64.3.10.4", GUIDE, A_G2, Q_TAINT, "2026", "year",
     "外来代码须先核许可可并入、可自由分发，并核作者唯一性与无抄袭。",
     "外部代码的许可审查：引入外来代码须先核许可可并入、可自由分发，并核作者唯一性与无抄袭——三道并查是引入外部代码的准入条件。"),
    ("V64.3.12.2", FOUND, A_FO, Q_FO, "2026", "year",
     "理事会成员由 NetBSD 开发者社区选举产生，依循理事会选举程序。",
     "开发者大会的选举权：理事会成员由开发者社区选举产生，依循选举程序——权力自下而上，法人理事的合法性来自开发者群体。"),
    ("V64.3.12.3", COM, A_CO, Q_CO, "2026", "year",
     "执行委员会依章程 5.9 于 2003 年 1 月 14 日成立，其后分批设立。",
     "执行委员会的制度位置：执行委员会依章程 5.9 于 2003 年 1 月 14 日成立并修订，其后按议题分批设立——委员会是依章程条款派生的机构。"),
    ("V64.3.9.5", COM, A_CO, Q_95, "2026", "year",
     "核心委员会的职能是为 Foundation 核心开源软件产品的创建与维护建立技术指导。",
     "委员会与核心的分界：核心委员会的职能是为 Foundation 核心开源软件产品建立技术指导——其对象是 Foundation 的软件资产，与项目核心的技术职能分轨。"),
]


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run]", len(JOBS))
        return 0
    con = duckdb.connect(CLM_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            for sid, title, url, lpath in (
                ("SRC-ref:11595", "The NetBSD Foundation, Inc. - 官方页",
                 "https://www.netbsd.org/foundation/",
                 "04-现代研究文献/03-文献下载/07-网页参考/2026_netbsd_foundation_webref.md"),
                ("SRC-ref:11596", "Executive Committees of The NetBSD Foundation - 官方页",
                 "https://www.netbsd.org/foundation/executive-committees.html",
                 "04-现代研究文献/03-文献下载/07-网页参考/2026_netbsd_exec_committees_webref.md"),
            ):
                con.execute(
                    "INSERT INTO raw_source (source_id,namespace,source_db,source_table,"
                    "local_pk,title,source_type,carrier,source_layer,tier_basis,source_date,"
                    "date_precision,first_hand,contemporary,retrospective,provenance_url,"
                    "acquired_at,acquisition_method,reliability_grade,reliability_rationale,"
                    "banned_source,doubt_flag,legacy_status,created_at,updated_at,locator_kind,"
                    "local_path,date_certainty) VALUES "
                    "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    [sid, "ref",
                     "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",
                     "references", sid.split(":")[1], title, "official_doc", "web", 3,
                     "source_tier=primary（项目官方页，项目自述）", "2026", "year",
                     True, True, False, url, NOW, "web_supplement", "A",
                     "项目官方自述；章程与委员会条款可与基金会页互证", False, False, None,
                     NOW, NOW, "catalog_only", lpath, "unknown"],
                )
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
            for i, (sub, src, anchor, q, edate, prec, fact, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{BASE_ID + i}"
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b028", NOW],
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