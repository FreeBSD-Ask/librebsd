#!/usr/bin/env python3
"""008-4 T307 落库 S3-lite：对已存在的 raw_source 新增 evidence＋claim＋claim_evidence。

config: {"source_id":"SRC-ref:11482","anchor_suffix":"#R3","quote":"...","fact_text":"...",
         "claim_text":"...","claim_type":"INTERPRETATION","batch":"t307-g4-b057"}
"""
import json
import sys
from datetime import datetime

import duckdb

CLAIM_DB = r"D:\librebsd\04-现代研究文献\historical_claims.duckdb"
NOW = datetime.now().isoformat(timespec="seconds")


def main(cfg_path):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    con = duckdb.connect(CLAIM_DB)
    con.execute("BEGIN")
    src = con.execute("SELECT provenance_url FROM raw_source WHERE source_id=?", [cfg["source_id"]]).fetchone()
    assert src, "raw_source 不存在"
    mx = con.execute("SELECT max(CAST(split_part(evidence_id,'-',3) AS BIGINT)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    ev_id = f"EV-SUP-{mx + 1:06d}"
    anchor = "url:" + (src[0] or "").split("//", 1)[1] + cfg["anchor_suffix"]
    con.execute("""INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,
        event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                [ev_id, cfg["source_id"], anchor, cfg["quote"], "en", cfg["fact_text"], "quote", None, None,
                 0.9, "g4-main", "single", NOW, NOW, "linked"])
    mx = con.execute("SELECT max(CAST(split_part(claim_id,'-',3) AS BIGINT)) FROM claim").fetchone()[0]
    cid = f"CL-RM-{mx + 1:06d}"
    con.execute("""INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,created_by,created_at,updated_at,evidence_link_status)
        VALUES (?,?,?,?,?,?,?,?,?)""",
                [cid, cfg["claim_text"], cfg["claim_type"], cfg.get("evidence_level","L2"), "supported", f"supplement:V75-{cfg['batch']}", NOW, NOW, "linked"])
    mx = con.execute("SELECT coalesce(max(id),0) FROM claim_evidence").fetchone()[0]
    con.execute("INSERT INTO claim_evidence (id,claim_id,evidence_id,role,strength,disposition,created_at) VALUES (?,?,?,?,?,?,?)",
                [mx + 1, cid, ev_id, "primary", "direct", "adopted", NOW])
    con.execute("COMMIT")
    con.close()
    print("S3-lite done claim", cid, "evidence", ev_id)


if __name__ == "__main__":
    main(sys.argv[1])
