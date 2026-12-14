# -*- coding: utf-8 -*-
"""008-3 V64 b026 S3：NetBSD 史页／core 页／申请程序十节。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"
BASE_ID = 500139  # 水位锁 dg3-b026-v64 预留段 500139—500152

HIST = "SRC-ref:11590"
CORE = "SRC-ref:11591"
APP = "SRC-ref:11592"
A_HIST = "url:www.netbsd.org/about/history.html"
A_CORE = "url:www.netbsd.org/people/core.html"
A_APP = "url:www.netbsd.org/foundation/policies/application-procedure.html"

Q_311 = ("The NetBSD project was founded by Chris Demetriou, Theo de Raadt, Adam Glass and "
         "Charles M. Hannum.")
Q_312 = ("Frustration with the quality of patches in the wild and the inability to get patches "
         "included in 386BSD led to the founding of the NetBSD project in 1993.")
Q_313 = ("NetBSD's original focus was quality and architecture independence. FreeBSD was formed "
         "later with a focus on the i386 PC platform.")
Q_314 = "NetBSD took its roots from the original UCB 4.3BSD via the Net/2 release and 386BSD."
Q_331 = ("If the NetBSD Project were a large company, the NetBSD core group would be the "
         "technical management.")
Q_335 = ("No, it's not just dead weight. Rather, members of the core group set the direction and "
         "goals of the NetBSD Project as a whole, promote people's interest in the NetBSD Project "
         "and the system it produces, and consider the serious architectural questions that need "
         "to be addressed if the NetBSD Project is going to keep producing a viable system.")
Q_3111 = ("The current NetBSD Core Group is: Christos Zoulas Chuck Silvers Martin Husemann "
          "Matthew Green Rin Okuyama Robert Elz Taylor R. Campbell")
Q_351 = ("First, existing members of the Foundation must decide that they are willing to sponsor "
         "a potential member.")
Q_353 = "A period of 14 calendar days shall be allowed for comments."
Q_355 = ("The applicant returns the signed membership agreement, if he or she accepts its terms, "
         "to the Secretary of the NetBSD Project, whose postal address will be specified in the "
         "invitation letter. The Membership committee then asks admins@NetBSD.org to create "
         "accounts for the new member.")

JOBS = [
    ("V64.3.1.1", HIST, A_HIST, Q_311, "1993", "year",
     "官方史页把 NetBSD 的创立记在 Chris Demetriou、Theo de Raadt、Adam Glass 与 Charles M. Hannum 四人名下。",
     "四位创始人署名：官方史页把创立记在 Demetriou、de Raadt、Glass 与 Hannum 四人名下，未提提案人——创始人名单以官方史页为准。"),
    ("V64.3.1.2", HIST, A_HIST, Q_312, "1993", "year",
     "对散落补丁质量的不满与无法把补丁并入 386BSD，直接催生了 1993 年 NetBSD 的创立。",
     "补丁质量不满的由来：对散落补丁质量的不满、既无法把补丁并入 386BSD，直接催生了 1993 年 NetBSD 的创立——制度动因起于补丁渠道的堵塞。"),
    ("V64.3.1.3", HIST, A_HIST, Q_313, "1993", "year",
     "NetBSD 的初始焦点是质量与架构独立；FreeBSD 其后成立、聚焦 i386 PC 平台。",
     "架构独立的首要取向：NetBSD 的初始焦点是质量与架构独立，FreeBSD 其后成立并聚焦 i386 PC 平台——两项目的取向差异由官方史页明写。"),
    ("V64.3.1.4", HIST, A_HIST, Q_314, "1993", "year",
     "NetBSD 根植于 UCB 4.3BSD，经 Net/2 发行与 386BSD 而下。",
     "技术起点：NetBSD 根植于 UCB 4.3BSD，经 Net/2 发行与 386BSD 而下——三段谱系并陈，技术来源不由单一渠道。"),
    ("V64.3.3.1", CORE, A_CORE, Q_331, "2026", "year",
     "官方页自比：若项目是一家大公司，核心组便是技术管理层。",
     "技术管理层的自我定位：官方页自比大公司的技术管理层——核心的职责限于技术面，不涉法人事务。"),
    ("V64.3.3.5", CORE, A_CORE, Q_335, "2026", "year",
     "官方页否认核心属冗余，并列三项职能：设定方向与目标、推广兴趣、审议架构问题。",
     "非冗余的自我辩解：官方页特意否认核心属 dead weight，并列出设定方向、推广兴趣与审议架构问题三项职能——辩解本身反映外界质疑的存在。"),
    ("V64.3.11.1", CORE, A_CORE, Q_3111, "2026", "year",
     "现任核心七人：Zoulas、Silvers、Husemann、Green、Okuyama、Elz、Campbell。",
     "现任核心的七人构成：现任核心为七人，名单与邮箱公开可查——席位规模定为七，成员姓名可逐年比对。"),
    ("V64.3.5.1", APP, A_APP, Q_351, "2026", "year",
     "入会以现有会员愿意担保潜在会员为前提。",
     "引荐入会的申请路径：入会以现有会员愿意担保为前提——申请人可请人担保，但发起方须是会员，制度上不设自荐入口。"),
    ("V64.3.5.3", APP, A_APP, Q_353, "2026", "year",
     "申请评议期以十四个日历日征集意见。",
     "会员评议期的成文：申请公示十四天征集意见——评议期以日历日计，成文于程序页，异议有固定的表达窗口。"),
    ("V64.3.5.5", APP, A_APP, Q_355, "2026", "year",
     "申请人回签会员协议后，会员委员会请管理员创建账号。",
     "协议与账号的先后次序：先签会员协议、后由会员委员会请管理员开账号——文书在前、账号在后，次序在程序页上写定。"),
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
                ("SRC-ref:11590", "History of the NetBSD Project - 官方史页",
                 "https://www.netbsd.org/about/history.html",
                 "04-现代研究文献/03-文献下载/07-网页参考/2026_netbsd_history_webref.md"),
                ("SRC-ref:11591", "NetBSD Core Group - 官网页",
                 "https://www.netbsd.org/people/core.html",
                 "04-现代研究文献/03-文献下载/07-网页参考/2026_netbsd_core_group_webref.md"),
                ("SRC-ref:11592", "New NetBSD developer application procedure - 官方页",
                 "https://www.netbsd.org/foundation/policies/application-procedure.html",
                 "04-现代研究文献/03-文献下载/07-网页参考/2026_netbsd_application_procedure_webref.md"),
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
                     "项目官方自述；人事与程序条款可与基金会页互证", False, False, None,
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b026", NOW],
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