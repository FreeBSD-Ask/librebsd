# -*- coding: utf-8 -*-
"""008-3 V64 b021 S3：FreeBSD 章程／resources 七节（ref4370/3911 源行修正，ref11583 新用）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"
BASE_ID = 500099  # 他线 008-8 锁持 500098（活锁）；本批自 500099 起，事务内复核未撞号

SOURCES = [
    ("SRC-ref:4370", "Core Bylaws - The FreeBSD Project",
     "https://www.freebsd.org/internal/bylaws/", "2000-08-28", "day",
     "source_tier=primary（FreeBSD 项目官方章程页，含 2000 与 2026 两版）",
     "项目官方治理文本；条文可与 CoC 页、选举公告互证",
     "04-现代研究文献/03-文献下载/07-网页参考/entry08809_internal_bylaws.html"),
    ("SRC-ref:3911", "FreeBSD Community Code of Conduct",
     "https://www.freebsd.org/internal/code-of-conduct/", "2020-06-09", "day",
     "source_tier=primary（FreeBSD 项目官方行为准则页，2026-07-27 快照）",
     "项目官方文本；派生链条与公布日期由页面自述",
     "04-现代研究文献/03-文献下载/06-html-snapshots/2020_FreeBSD_FreeBSD-Project-Code-of-Conduct-Z-OL-2020-06-09-https-www-fr_v12.html"),
    ("SRC-ref:11583", "Commit Bit and Project Resources Policy - FreeBSD 官方页",
     "https://www.freebsd.org/internal/resources/", "2026-12-12", "day",
     "source_tier=primary（FreeBSD 项目官方政策页）",
     "项目官方政策文本；权限条款可与章程互证",
     "04-现代研究文献/03-文献下载/07-网页参考/2026_freebsd_commit_bit_policy_webref.md"),
]

Q_A = ("The core team has sole authority for managing access to project resources, including "
       "granting and revoking both commit bits and user accounts.")
Q_B1 = "These bylaws were approved by a vote of active committers on August 28, 2000."
Q_B2 = "Active committers have made a commit to the tree in the last 12 months."
Q_B3 = ("Core will issue interpretations of the bylaws from time to time as necessary to clarify "
        "areas that might be ambiguous in the bylaws as enacted to ensure the smooth operation of "
        "the project.")
Q_B4A = ("If the size of core falls below 7, an early election is held. A petition of 1/3 of "
         "active committers can trigger an early election.")
Q_B4B = ("20020503 The next election is always scheduled for two years after the previous election. "
         "This means that early elections reset the date of the succeeding election such that it "
         "will occur two years following the early election.")
Q_B5 = ("These rules can be changed by a 2/3 majority of committers if at least 50% of active "
        "committers cast their vote.")
Q_C1 = "Core consists of 9 elected active committers."
Q_C2 = ("The FreeBSD Core Team consists of up to seven Voting Members and two Alternate Members. "
        "Alternate Members participate in meetings and discussions but do not vote.")

JOBS = [
    # (sub, src, anchor, evs [(quote, edate, edprec, fact)], claim)
    ("V64.1.10.1", "SRC-ref:11583", "url:www.freebsd.org/internal/resources/",
     [(Q_A, "2026", "year",
       "核心对提交位与用户账号的授予和撤回拥有独占权威，项目资源访问皆归其管理。")],
     "资源管理权集中于核心：项目资源（含提交位与用户账号）的授予与撤回由核心独占权威——委任管理只是常态下的下放，权源仍在核心。"),
    ("V64.1.11.1", "SRC-ref:4370", "ref4370#0",
     [(Q_B1, "2000-08-28", "day",
       "首部章程经活跃提交者表决于 2000 年 8 月 28 日通过。")],
     "章程由活跃提交者表决通过，2000 年 8 月 28 日的批准日成为制度起算点。"),
    ("V64.1.11.2", "SRC-ref:4370", "ref4370#0",
     [(Q_B2, "2000", "year",
       "活跃提交者指最近十二个月在树中有提交者。")],
     "活跃提交者以最近十二个月在树中有提交为界，选举人范围由此界定。"),
    ("V64.1.11.3", "SRC-ref:4370", "ref4370#0",
     [(Q_B3, "2000", "year",
       "核心得随时发布章程解释，以澄清条文歧义、保证项目运转顺畅。")],
     "章程歧义由核心随时发布解释，解释与条文并列为判据，以保证项目运转顺畅。"),
    ("V64.1.11.4", "SRC-ref:4370", "ref4370#0",
     [(Q_B4A, "2000", "year",
       "核心席位数低于 7 或三分之一活跃提交者请愿，皆可触发提前选举。"),
      (Q_B4B, "2002", "year",
       "2002-05-03 的解释规定：下一次选举恒定为上次选举后两年，提前选举使届期随之后移两年。")],
     "提前选举有两条触发线（核心低于 7 席、三分之一活跃提交者请愿），且提前选举把下一次选举重新起算为两年后，届期随之前移。"),
    ("V64.1.11.5", "SRC-ref:4370", "ref4370#0",
     [(Q_B5, "2000", "year",
       "章程修订须三分之二多数且至少半数活跃提交者投票。")],
     "修章须三分之二多数，且至少半数活跃提交者参与投票。"),
    ("V64.1.14.2", "SRC-ref:4370", "ref4370#0",
     [(Q_C1, "2000", "year",
       "旧章程规定核心由九名当选活跃提交者组成。"),
      (Q_C2, "2026", "year",
       "新章程规定核心至多七名表决成员与两名候补，候补参与议事但无表决权。")],
     "席位规模由九席缩至七名表决成员加两名无表决候补，治理单位随之变小。"),
]


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run]", len(JOBS))
        return 0
    con = duckdb.connect(CLM_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            for sid, title, url, sdate, prec, basis, rationale, lpath in SOURCES:
                if sid == "SRC-ref:11583":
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
                         "references", "11583", title, "official_doc", "web", 3, basis,
                         sdate, prec, True, True, False, url, NOW, "web_supplement", "A",
                         rationale, False, False, None, NOW, NOW, "catalog_only", lpath,
                         "unknown"],
                    )
                else:
                    con.execute(
                        "UPDATE raw_source SET title=?, source_type=?, source_layer=?,"
                        " tier_basis=?, provenance_url=?, source_date=?, date_precision=?,"
                        " first_hand=?, contemporary=?, retrospective=?, reliability_grade=?,"
                        " reliability_rationale=?, local_path=?, locator_kind=?, updated_at=?"
                        " WHERE source_id=?",
                        [title, "official_doc", 3, basis, url, sdate, prec, True, True, False,
                         "A", rationale, lpath, "db_fulltext", NOW, sid],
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
            for i, (sub, src, anchor, evs, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{BASE_ID + i}"
                evids = []
                for q, edate, prec, fact in evs:
                    e += 1
                    ev = f"EV-SUP-{e:06d}"
                    con.execute(
                        "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                        "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                        " VALUES (?,?,?,?,?,?,?,?,?,?)",
                        [ev, src, anchor, q, "en", fact, "quote", edate, prec, NOW],
                    )
                    evids.append(ev)
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b021", NOW],
                )
                for ev in evids:
                    con.execute(
                        "INSERT INTO claim_evidence (claim_id,evidence_id,role,created_at)"
                        " VALUES (?,?,?,?)", [cid, ev, "supporting", NOW],
                    )
                out.append((sub, cid, ",".join(evids)))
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