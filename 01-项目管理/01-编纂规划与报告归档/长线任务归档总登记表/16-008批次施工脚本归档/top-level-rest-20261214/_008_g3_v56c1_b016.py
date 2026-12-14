# -*- coding: utf-8 -*-
"""008-3 V56 补证批 b016：V56.1.4.1 / 1.4.3（BSD 许可文本，复用 ref2525/2549，D1）。"""
import sys
import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"

Q1 = ("If AT&T is providing new documentation, this requirement will be satisfied if each "
      "document includes the following statement:  \"This software and documentation is based "
      "in part on the Fourth Berkeley Software Distribution under license from The Regents of "
      "the University of California.  We acknowledge the following individuals and institutions "
      "for their role in its development:  [insert names of individuals and institutions which "
      "appear in the documentation provided to AT&T as part of 4.2 BSD and 4.3 BSD for those "
      "portions of said Distribution used by AT&T].\"")
Q2 = ("2. Redistributions in binary form must reproduce the above copyright notice, this list "
      "of conditions and the following disclaimer in the documentation and/or other materials "
      "provided with the distribution.")
F1 = "1986 年 AT&T-加州大学许可协议要求使用 4.2／4.3 BSD 的新文档标注「本软件与文档部分基于 Fourth Berkeley Software Distribution，经加州大学校董会许可」并致谢贡献者。"
F2 = "BSD-3-Clause 第 2 条要求二进制再发行须在文档或其他随附材料中复现版权声明、条件表与免责声明。"
C1 = ("授权文本的用语转换：1986 年 AT&T-加州大学许可协议要求使用 4.2／4.3 BSD 的文档标注「本软件与文档部分基于 Fourth Berkeley Software Distribution，经加州大学校董会许可」——技术关系被写成可核查的声明关系。")
C2 = ("二进制发行的署名义务：BSD-3-Clause 第 2 条要求二进制再发行须在文档或其他随附材料中复现版权声明、条件表与免责声明——义务落在分发文档而非源码本身。")

JOBS = [
    ("V56.1.4.1", "SRC-ref:2525", "ref2525#2", Q1, F1, C1),
    ("V56.1.4.3", "SRC-ref:2549", "ref2549#3", Q2, F2, C2),
]


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run]", len(JOBS))
        return 0
    con = duckdb.connect(CLM_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            m = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)),0) "
                "FROM claim WHERE claim_id LIKE 'CL-RM-%'"
            ).fetchone()[0]
            e = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) "
                "FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'"
            ).fetchone()[0]
            out = []
            for sub, src, anchor, q, f, c in JOBS:
                m += 1
                cid = f"CL-RM-{m}"
                e += 1
                ev = f"EV-SUP-{e:06d}"
                con.execute(
                    "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                    "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [ev, src, anchor, q, "en", f, "quote", "1986", "year", NOW],
                )
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, c, "FACT", "L3", "supported", "supplement:V56-b016", NOW],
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