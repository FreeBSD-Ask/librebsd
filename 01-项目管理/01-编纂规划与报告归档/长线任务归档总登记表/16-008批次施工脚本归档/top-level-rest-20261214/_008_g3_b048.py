# -*- coding: utf-8 -*-
"""008-3 V64 b048 S3＋S4：ch8 §8.1／8.3 六节。"""
import io
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
HIS = "SRC-ref:11160"
TEAM = "SRC-ref:10414"
A_HIS = "url:https://www.dragonflybsd.org/history/"
A_TEAM = "url:https://www.dragonflybsd.org/team/"

Q_811 = "DragonFly BSD was forked from FreeBSD 4.8 in June of 2003, by Matthew Dillon."
Q_813 = ("The project was originally billed as \"the logical continuation of the FreeBSD 4.x "
         "series\", as quoted in the announcement, but this description has long since become "
         "obsolete.")
Q_814 = ("The ultimate goal of the DragonFly project at its inception was to provide native "
         "clustering support in the kernel.")
Q_815 = ("This original design direction, although no longer the primary goal of the DragonFly "
         "project, has influenced many of the design decisions made in the intervening years.")
Q_831 = ("Many individuals have stepped up to contribute various pieces of code, documentation, "
         "ideas, and feedback to The DragonFly Project.")
Q_832 = "To send an email to one of the committers append dragonflybsd.org."

JOBS = [
    ("V64.8.1.1", HIS, A_HIS, Q_811, "2003", "year",
     "DragonFly 于 2003 年 6 月由 Matthew Dillon 自分叉 FreeBSD 4.8 而来。",
     "分叉基准的两个时点：2003 年 6 月自分叉 FreeBSD 4.8——基准版本与分叉时点两可核。"),
    ("V64.8.1.3", HIS, A_HIS, Q_813, "2003", "year",
     "公告把项目表述为 FreeBSD 4.x 系列的逻辑延续。",
     "最初对外定位的口号：公告原句为 FreeBSD 4.x 系列的逻辑延续——口号由公告写定。"),
    ("V64.8.1.4", HIS, A_HIS, Q_814, "2003", "year",
     "创立初衷为内核原生集群支持。",
     "路线分歧的技术动因：创立初衷为内核原生集群支持——分叉动因落在缓存一致性与集群架构。"),
    ("V64.8.1.5", HIS, A_HIS, Q_815, "2026", "year",
     "原集群方向已非首要目标，但仍影响后续诸多设计决定。",
     "原定位口号的失效：原集群方向已非首要目标，但仍影响后续设计——口号失效而设计遗产留存。"),
    ("V64.8.3.1", TEAM, A_TEAM, Q_831, "2026", "year",
     "贡献名目分四类：代码、文档、想法与反馈。",
     "贡献名目的四类说法：贡献分为代码、文档、想法与反馈四类。"),
    ("V64.8.3.2", TEAM, A_TEAM, Q_832, "2026", "year",
     "提交者名册以邮箱本地部分列名，域名统一后附。",
     "提交者名册的排列体例：名册以邮箱本地部分列名、域名统一附后——排列按本地部分。"),
]

BASE_MD = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第8章-DragonFly BSD 项目治理"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_H = ("THE DRAGONFLY PROJECT. History[EB/OL]. [2026-12-13]. "
         "https://www.dragonflybsd.org/history/.")
BIB_T = ("THE DRAGONFLY PROJECT. Team[EB/OL]. [2026-12-13]. "
         "https://www.dragonflybsd.org/team/.")

LAND = [
    ("V64.8.1.1", "8.1-2003 年 DragonFly BSD 的形成", "8.1.1-分叉基准的两个时点.md",
     "ref11160#url", "11160", BIB_H, "CL-RM-500412",
     "分叉基准的两个时点：2003 年 6 月自分叉 FreeBSD 4.8。基准版本与分叉时点两可核。"),
    ("V64.8.1.3", "8.1-2003 年 DragonFly BSD 的形成", "8.1.3-最初对外定位的口号.md",
     "ref11160#url", "11160", BIB_H, "CL-RM-500413",
     "最初对外定位的口号：公告原句为 FreeBSD 4.x 系列的逻辑延续。口号由公告写定。"),
    ("V64.8.1.4", "8.1-2003 年 DragonFly BSD 的形成", "8.1.4-路线分歧的技术动因.md",
     "ref11160#url", "11160", BIB_H, "CL-RM-500414",
     "路线分歧的技术动因：创立初衷为内核原生集群支持。分叉动因落在缓存一致性与集群架构。"),
    ("V64.8.1.5", "8.1-2003 年 DragonFly BSD 的形成", "8.1.5-原定位口号的失效.md",
     "ref11160#url", "11160", BIB_H, "CL-RM-500415",
     "原定位口号的失效：原集群方向已非首要目标，但仍影响后续设计。口号失效而设计遗产留存。"),
    ("V64.8.3.1", "8.3-开发共同体的形成", "8.3.1-贡献名目的四类说法.md", "ref10414#url",
     "10414", BIB_T, "CL-RM-500416",
     "贡献名目的四类说法：贡献分为代码、文档、想法与反馈四类。"),
    ("V64.8.3.2", "8.3-开发共同体的形成", "8.3.2-提交者名册的排列体例.md", "ref10414#url",
     "10414", BIB_T, "CL-RM-500417",
     "提交者名册的排列体例：名册以邮箱本地部分列名、域名统一附后。排列按本地部分。"),
]


def write_db(apply: bool) -> int:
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
            base = 500412
            taken = con.execute(
                "SELECT COUNT(*) FROM claim WHERE claim_id LIKE 'CL-RM-%' "
                "AND CAST(SUBSTR(claim_id,7) AS INTEGER) BETWEEN 500412 AND 500417"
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b048", NOW],
                )
                cid_row = con.execute(
                    "SELECT COALESCE(MAX(id),0)+1 FROM claim_evidence").fetchone()[0]
                con.execute(
                    "INSERT INTO claim_evidence (id,claim_id,evidence_id,role,created_at)"
                    " VALUES (?,?,?,?,?)", [cid_row, cid, ev, "supporting", NOW],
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


def land() -> int:
    for sub, d, fn, anchor, rid, bib, cid, summary in LAND:
        md = f"{BASE_MD}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        if "<!-- DOC_MINE" in t:
            print("skip", sub)
            continue
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: {anchor} -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-13 V64 补证批 b048）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b048\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b048，DOC_MINE，dragonflybsd.org 史页／team 页）\n")
        exc = "05-卷册大纲/映射/design/exceptions/V64.tsv"
        lines = io.open(exc, encoding="utf-8").read().split("\n")
        hit = 0
        for i, ln in enumerate(lines):
            if ln.startswith(f"{sub}\t"):
                c = ln.split("\t")
                assert c[4] == "open", (sub, c[4])
                c[4], c[5], c[6], c[7] = "supplemented", "doc_mine", f"ref:{rid}", cid
                lines[i] = "\t".join(c)
                hit += 1
        assert hit == 1, sub
        io.open(exc, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print("landed", sub, cid)
    return 0


if __name__ == "__main__":
    if "--land" in sys.argv:
        raise SystemExit(land())
    sys.exit(write_db("--apply" in sys.argv))