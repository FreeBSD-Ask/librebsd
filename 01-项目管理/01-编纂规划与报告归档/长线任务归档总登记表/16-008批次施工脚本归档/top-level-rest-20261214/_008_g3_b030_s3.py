# -*- coding: utf-8 -*-
"""008-3 V64 b030 S3：核心联络口／整体把关／技术法人分工／组邮箱四节。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
BASE_ID = 500191  # 接续 500190，事务内断言未撞号

CORE = "SRC-ref:11591"
FOUND = "SRC-ref:11595"
COM = "SRC-ref:11596"
A_CORE = "url:www.netbsd.org/people/core.html"
A_FO = "url:www.netbsd.org/foundation/"
A_CO = "url:www.netbsd.org/foundation/executive-committees.html"

Q_CORE_MAIL = "The NetBSD Core Group can be reached at: < core@NetBSD.org > ."
Q_CORE_DIR = ("Rather, members of the core group set the direction and goals of the NetBSD "
              "Project as a whole, promote people's interest in the NetBSD Project and the system "
              "it produces, and consider the serious architectural questions that need to be "
              "addressed if the NetBSD Project is going to keep producing a viable system.")
Q_LEGAL = ("The NetBSD Foundation serves as the legal entity which owns several of the NetBSD "
           "Project servers, handles donations of money, services, hardware or time to the "
           "project, and administers NetBSD copyrights.")
Q_CO_CORE = ('core@NetBSD.org Purpose To establish technical guidance over the creation and '
             'maintenance of the core "open-source" operating system software products of the '
             'Foundation.')

JOBS = [
    ("V64.3.3.4", CORE, A_CORE, Q_CORE_MAIL, "2026", "year",
     "核心组以单一邮箱 core@NetBSD.org 对外受理。",
     "核心对外的单一联络口：核心组以 core@NetBSD.org 单一邮箱对外受理——对外接口唯一，避免多头接洽。"),
    ("V64.3.10.2", CORE, A_CORE, Q_CORE_DIR, "2026", "year",
     "核心以技术管理层身份对项目整体负责：设定方向与目标、推广兴趣并审议架构问题。",
     "核心对整体的把关：核心以技术管理层身份对项目整体负责——设定方向与目标、推广兴趣并审议架构问题，把关的对象是整个系统的可行性。"),
    ("V64.3.12.1", FOUND, A_FO, Q_LEGAL, "2026", "year",
     "基金会作为法人实体拥有部分服务器、受理捐赠并管理版权。",
     "技术管理与法人事务的分工：基金会作为法人实体拥有部分服务器、受理捐赠并管理版权；技术面归核心——两权分立，法人管外事、核心管内务。"),
    ("V64.3.9.1", COM, A_CO, Q_CO_CORE, "2026", "year",
     "各委员会以邮箱为标识（如 core@NetBSD.org），组名即职能名。",
     "各组的名义与邮箱：各委员会以邮箱为标识（如 core@NetBSD.org），组名即职能名——委员会目录以邮箱加职能的方式列名。"),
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b030", NOW],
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