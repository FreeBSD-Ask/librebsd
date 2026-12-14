"""008-5 T318 b051：为 ref11487 免责声明句登记 claim＋evidence（D1）。

来源已在库（SRC-ref:11487，2014-07-01 Bob Beck 公告）。动态取号＋事务＋断言；幂等。
"""
import datetime
import time

import duckdb

HC = "04-现代研究文献/historical_claims.duckdb"
BATCH = "supp-V68-b051-20261210"
TODAY = "2026-12-10"
NOW = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
SID = "SRC-ref:11487"
QUOTE1 = ("doing anything with GSOC does *not* guarantee the result will end up in OpenBSD or any related project.")
QUOTE2 = ("This will be our first year doing this, so we hope to learn from the experience and see if it will work out in future years.")
EVID_QUOTE = QUOTE1 + " " + QUOTE2
CLAIM = ("OpenBSD 基金会 2014 年 7 月 1 日参与 GSoC 的公告写明“usual disclaimer”：参与 GSoC 不保证其成果会进入 OpenBSD "
         "或任何相关项目（doing anything with GSOC does *not* guarantee the result will end up in OpenBSD or any related project），"
         "并称此为第一年参加、须视能否延续；即参与不与成果采纳挂钩，成果归属由项目自决。")
FACT = "基金会 2014 公告写明 usual disclaimer：参与 GSoC 不保证成果入 OpenBSD 主干，且系首年试行"

for attempt in range(6):
    try:
        h = duckdb.connect(HC)
        h.execute("BEGIN TRANSACTION")
        # evidence
        if not h.execute("SELECT evidence_id FROM evidence WHERE source_id=? AND quote=?", [SID, EVID_QUOTE]).fetchone():
            mxe = h.execute("SELECT coalesce(max(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
            EID = "EV-SUP-%06d" % (mxe + 1)
            h.execute(
                "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
                "event_date,event_date_precision,confidence,extracted_by,extraction_review,legacy_refs,"
                "created_at,updated_at,link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [EID, SID, "url:marc.info/openbsd-misc/2014-07-01#usual-disclaimer", EVID_QUOTE, "en", FACT, "quote",
                 "2014-07-01", "day", 0.9, BATCH, "checked", None, NOW, NOW, "linked"])
            print("evidence:", EID)
        else:
            EID = h.execute("SELECT evidence_id FROM evidence WHERE source_id=? AND quote=?", [SID, EVID_QUOTE]).fetchone()[0]
            print("evidence exists:", EID)
        # claim
        if not h.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM]).fetchone():
            mx = h.execute("SELECT coalesce(max(CAST(SUBSTR(claim_id,7) AS INTEGER)),0) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
            CID = "CL-RM-%d" % (mx + 1)
            h.execute(
                "INSERT INTO claim(claim_id,claim_text,claim_type,time_start,time_end,time_precision,evidence_level,"
                "wording_gate,status,parent_claim_id,impact_subtype,linked_arrow_id,controversy_id,created_by,"
                "reviewed_by,created_at,updated_at,evidence_link_status,quality_note,date_start,date_end,"
                "date_certainty,date_display,inference_method) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [CID, CLAIM, "FACT", "2014-07-01", "2014-07-01", "day", "L4", "attribution_allowed", "supported",
                 None, None, None, None, BATCH, BATCH, NOW, NOW, "linked", None, None, None, "known", None, None])
            chk = h.execute("SELECT claim_text FROM claim WHERE claim_id=?", [CID]).fetchone()
            assert chk and chk[0] == CLAIM, "claim 抢号"
            print("claim:", CID)
        else:
            CID = h.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM]).fetchone()[0]
            print("claim exists:", CID)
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