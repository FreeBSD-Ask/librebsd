# -*- coding: utf-8 -*-
"""008-3 V64 b025 S3：章程旧文本四节（ref4370，D1）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"
BASE_ID = 500135  # 水位锁 dg3-b025-v64 预留段 500135—500144
SRC = "SRC-ref:4370"
ANCHOR = "ref4370#0"

JOBS = [
    ("V64.1.3.2", "Core consists of 9 elected active committers.", "2000", "year",
     "章程把核心定为九名当选活跃提交者。",
     "九人民选制的定型：章程把核心定为九名当选活跃提交者，提交者由此成为选举人——席位数量与选举人资格在首部章程里同时落定。"),
    ("V64.1.5.1", "Core elections are held every 2 years, first time September 2000.",
     "2000", "year",
     "核心选举每两年一次，首次于 2000 年 9 月举行。",
     "首次民选的时点为 2000 年 9 月：章程明载选举每两年一次、首次在 2000 年 9 月——1994 年自任名单属另一制度形态，不应与此混称，否则制度起点会提前六年。"),
    ("V64.1.5.3", "A petition of 1/3 of active committers can trigger an early election.",
     "2000", "year",
     "三分之一活跃提交者联署即可触发提前选举。",
     "三分之一请愿的提前改选：三分之一活跃提交者联署即可触发提前选举——选举权不只在届期投票，也在提前改选的动议权。"),
    ("V64.1.5.5", "4 weeks for the actual vote.", "2000", "year",
     "正式投票期为四周。",
     "选举程序的固定节律：报名一周、投票四周、计票一周——三段程序各有时限，节律在章程里写成定式。"),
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
            for i, (sub, q, edate, prec, fact, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{BASE_ID + i}"
                e += 1
                ev = f"EV-SUP-{e:06d}"
                con.execute(
                    "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                    "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [ev, SRC, ANCHOR, q, "en", fact, "quote", edate, prec, NOW],
                )
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b025", NOW],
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