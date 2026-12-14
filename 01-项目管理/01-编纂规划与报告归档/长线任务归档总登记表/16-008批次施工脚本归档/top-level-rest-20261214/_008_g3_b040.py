# -*- coding: utf-8 -*-
"""008-3 V64 b040 S3＋S4：anoncvs 设计意图／版权署名／经费名义／文本可溯四节。"""
import io
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
CVS = "SRC-ref:10805"
POL = "SRC-ref:10672"
IDX = "SRC-ref:11172"
A_CVS = "url:https://www.openbsd.org/anoncvs.html"
A_POL = "url:https://www.openbsd.org/policy.html"
A_IDX = "url:https://www.openbsd.org/index.html"

Q_525 = ("In addition to following the bleeding edge of development, it is also possible to track "
         "the errata patches of a release.")
Q_564 = ("The original Berkeley copyright poses no restrictions on private or commercial use of "
         "the software and imposes only simple and uniform requirements for maintaining copyright "
         "notices in redistributed versions and crediting the originator of the material only in "
         "advertising.")
Q_5112 = ("OpenBSD is developed entirely by volunteers. The project's development environment and "
          "developer events are funded through contributions collected by The OpenBSD Foundation.")
Q_5125 = ("Berkeley rescinded the 3rd term (the advertising term) on 22 July 1999. Verbatim copies "
          "of the Berkeley license in the OpenBSD tree have that term removed.")

JOBS = [
    ("V64.5.2.5", CVS, A_CVS, Q_525, "2026", "year",
     "匿名访问除跟当前开发前沿外，亦可跟踪某一发行版的勘误补丁。",
     "匿名访问的设计意图：除跟开发前沿外，亦可跟踪某一发行版的勘误补丁——匿名通道同时服务开发与维护两端。"),
    ("V64.5.6.4", POL, A_POL, Q_564, "2026", "year",
     "伯克利版权只要求再分发时保留版权声明、仅广告场合标署原作者。",
     "署名与版权的对应：伯克利版权只要求再分发保留版权声明、仅广告场合标署原作者——署名义务限于声明与广告两处。"),
    ("V64.5.11.2", IDX, A_IDX, Q_5112, "2026", "year",
     "项目开发环境与开发者活动由基金会募集之捐款资助，收受名义落在基金会。",
     "经费收受的名义所属：开发环境与开发者活动由基金会募集捐款资助——收受名义落在法人，项目本身不经手。"),
    ("V64.5.12.5", POL, A_POL, Q_5125, "2026", "year",
     "伯克利 1999-07-22 撤销广告条款，OpenBSD 树内副本随之删去该条款，文本变更可溯至具体日期。",
     "制度变化的可溯程度：伯克利 1999-07-22 撤销广告条款，树内副本随之删去——文本变更可溯至具体日期，非模糊追述。"),
]

BASE_MD = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第5章-OpenBSD 项目治理"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_C = ("THE OPENBSD PROJECT. OpenBSD Anonymous CVS[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/anoncvs.html.")
BIB_P = ("THE OPENBSD PROJECT. Copyright Policy[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/policy.html.")
BIB_I = ("THE OPENBSD PROJECT. OpenBSD[EB/OL]. [2026-12-13]. https://www.openbsd.org/.")

LAND = [
    ("V64.5.2.5", "5.2-CVS 时代的提交实践与共同体", "5.2.5-匿名访问的设计意图.md", "ref10805#url",
     "10805", BIB_C, "CL-RM-500313",
     "匿名访问的设计意图：除跟开发前沿外，亦可跟踪某一发行版的勘误补丁。匿名通道同时服务开发与维护两端。"),
    ("V64.5.6.4", "5.6-代码审查与技术责任", "5.6.4-署名与版权的对应.md", "ref10672#url",
     "10672", BIB_P, "CL-RM-500314",
     "署名与版权的对应：伯克利版权只要求再分发保留版权声明、仅广告场合标署原作者。署名义务限于声明与广告两处。"),
    ("V64.5.11.2", "5.11-OpenBSD 治理结构的制度特征", "5.11.2-经费收受的名义所属.md",
     "ref11172#url", "11172", BIB_I, "CL-RM-500315",
     "经费收受的名义所属：开发环境与开发者活动由基金会募集捐款资助。收受名义落在法人，项目本身不经手。"),
    ("V64.5.12.5", "5.12-OpenBSD 治理制度的长期稳定与变化", "5.12.5-制度变化的可溯程度.md",
     "ref10672#url", "10672", BIB_P, "CL-RM-500316",
     "制度变化的可溯程度：伯克利 1999-07-22 撤销广告条款，树内副本随之删去。文本变更可溯至具体日期，非模糊追述。"),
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
            base = 500313
            taken = con.execute(
                "SELECT COUNT(*) FROM claim WHERE claim_id LIKE 'CL-RM-%' "
                "AND CAST(SUBSTR(claim_id,7) AS INTEGER) BETWEEN 500313 AND 500316"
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b040", NOW],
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


def land() -> int:
    for sub, d, fn, anchor, rid, bib, cid, summary in LAND:
        md = f"{BASE_MD}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: {anchor} -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-13 V64 补证批 b040）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b040\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b040，DOC_MINE，openbsd.org 官站复用）\n")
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