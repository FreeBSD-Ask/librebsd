"""008-5 T318 b058：为“指南无培训环节”新登记 claim＋evidence（ref 10148）。动态取号＋事务＋断言；幂等。"""
import datetime
import time

import duckdb

HC = "04-现代研究文献/historical_claims.duckdb"
BATCH = "supp-V68-b058-20261210"
TODAY = "2026-12-10"
NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
SID = "SRC-ref:10148"
QUOTE = ("More broadly, program administrators provide useful advice to both new and seasoned "
         "participants in a variety of areas, relying on their experience with the program and mentoring process.")
CLAIM = ("GSoC 官方导师指南（Selecting Contributors and Mentors、Managing Your Mentors、What is GSoC 三页）"
         "全文无 training／train／workshop／orientation 字样，不设导师培训课程、讲习或考核；官方输入止于程序管理员的"
         "建议性咨询（provide useful advice to both new and seasoned participants），导师上手依赖自读指南与组织自设流程。")
FACT = "官方指南无导师培训环节（training/train/workshop/orientation 三页零命中），输入止于建议性咨询"

for attempt in range(6):
    try:
        h = duckdb.connect(HC)
        h.execute("BEGIN TRANSACTION")
        row = h.execute("SELECT evidence_id FROM evidence WHERE source_id=? AND quote=?", [SID, QUOTE]).fetchone()
        if row:
            EID = row[0]
            print("evidence exists:", EID)
        else:
            mxe = h.execute("SELECT coalesce(max(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
            EID = "EV-SUP-%06d" % (mxe + 1)
            h.execute(
                "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
                "event_date,event_date_precision,confidence,extracted_by,extraction_review,legacy_refs,"
                "created_at,updated_at,link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [EID, SID, "url:gsocguides/what-is-gsoc#program-administrators", QUOTE, "en", FACT, "quote",
                 None, "unknown", 0.9, BATCH, "checked", None, NOW, NOW, "linked"])
            print("evidence inserted:", EID)
        cidrow = h.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM]).fetchone()
        if cidrow:
            CID = cidrow[0]
            print("claim exists:", CID)
        else:
            mx = h.execute("SELECT coalesce(max(CAST(SUBSTR(claim_id,7) AS INTEGER)),0) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
            CID = "CL-RM-%d" % (mx + 1)
            h.execute(
                "INSERT INTO claim(claim_id,claim_text,claim_type,time_start,time_end,time_precision,evidence_level,"
                "wording_gate,status,parent_claim_id,impact_subtype,linked_arrow_id,controversy_id,created_by,"
                "reviewed_by,created_at,updated_at,evidence_link_status,quality_note,date_start,date_end,"
                "date_certainty,date_display,inference_method) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [CID, CLAIM, "FACT", None, None, "unknown", "L3", "attribution_allowed", "supported",
                 None, None, None, None, BATCH, BATCH, NOW, NOW, "linked", None, None, None, "unknown", None, None])
            chk = h.execute("SELECT claim_text FROM claim WHERE claim_id=?", [CID]).fetchone()
            assert chk and chk[0] == CLAIM, "claim 抢号"
            print("claim inserted:", CID)
        if not h.execute("SELECT 1 FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [CID, EID]).fetchone():
            h.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,strength,disposition,search_log_ref,created_at) VALUES (?,?,?,?,?,?,?)",
                      [CID, EID, "unspecified", None, None, None, NOW])
        h.execute("COMMIT")
        h.close()
        print("RESULT", EID, CID)
        break
    except Exception as e:
        print("retry", repr(e)[:100])
        try:
            h.close()
        except Exception:
            pass
        time.sleep(2)