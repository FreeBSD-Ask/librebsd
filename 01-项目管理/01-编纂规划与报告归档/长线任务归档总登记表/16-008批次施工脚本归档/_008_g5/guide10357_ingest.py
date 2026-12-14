"""008-5 T318 b056：补 ref 10357 全文＋登记“技术最优未必最适任”claim。

ref 10357（Selecting Contributors and Mentors）原仅条目无 fulltext；本次补齐 FT-NULL-10357，
并登记 claim＋evidence（official_doc→官方文档 L3）。
"""
import datetime
import hashlib
import os
import shutil
import time

import duckdb

REFS = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
HC = "04-现代研究文献/historical_claims.duckdb"
SNAP_DIR = "04-现代研究文献/03-文献下载/07-网页参考"
SNAP_NAME = "20261210_gsocguides_selecting_contributors_mentors.html"
SRC_HTML = "script/_008_g5/gsoc_selecting.html"
SRC_TXT = "script/_008_g5/gsoc_selecting.txt"
RID = "10357"
BATCH = "supp-V68-b056-20261210"
TODAY = "2026-12-10"
NOW = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
QUOTE = ("The best technical person is not necessarily the best mentor; look for teaching and…well…mentoring skills.")
CLAIM = ("GSoC 官方导师指南在“选拔贡献者与导师”一节自认：技术最优者未必是最合适的导师，应寻找教学与带人能力"
         "（The best technical person is not necessarily the best mentor; look for teaching and…well…mentoring skills）；"
         "并称“想要这个角色”本身不构成充分资格，导师须为社区熟悉、为人理性且有耐心。")
FACT = "导师指南自认技术最优未必最适任，须看教学与带人能力；意愿本身非充分资格"

text = open(SRC_TXT, encoding="utf-8").read()
assert QUOTE in text, "引文不在新取正文"

os.makedirs(SNAP_DIR, exist_ok=True)
dst = os.path.join(SNAP_DIR, SNAP_NAME)
if not os.path.exists(dst):
    shutil.copyfile(SRC_HTML, dst)
raw = open(dst, "rb").read()
SHA = hashlib.sha256(raw).hexdigest()

for attempt in range(6):
    try:
        rc = duckdb.connect(REFS)
        rc.execute("BEGIN TRANSACTION")
        old = rc.execute("SELECT id FROM fulltext WHERE reference_id=?", [RID]).fetchone()
        if old:
            rc.execute("UPDATE fulltext SET content=?, char_count=?, extraction_method=?, extracted_at=?, extraction_notes=? WHERE reference_id=?",
                       [text, str(len(text)), "native_text", NOW, "008-5 T318 b056 补取正文", RID])
            print("fulltext updated:", old[0])
        else:
            rc.execute("INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at,"
                       "page_markers,extraction_notes,encoding,line_ending) VALUES (?,?,?,?,?,?,?,?,?,?)",
                       ["FT-NULL-" + RID, RID, text, str(len(text)), "native_text", NOW, "",
                        "008-5 T318 b056 补取正文（原仅条目无 fulltext）", "UTF-8", "LF"])
            print("fulltext inserted: FT-NULL-" + RID, len(text))
        rc.execute("UPDATE reference SET file_path=?, filename=?, file_size=?, sha256=?, extraction_status=?, updated_at=? WHERE id=?",
                   [dst, SNAP_NAME, len(raw), SHA, "extracted", NOW, RID])
        rc.execute("COMMIT")
        rc.close()
        break
    except Exception as e:
        print("refs retry", repr(e)[:100])
        try:
            rc.close()
        except Exception:
            pass
        time.sleep(2)

for attempt in range(6):
    try:
        h = duckdb.connect(HC)
        h.execute("BEGIN TRANSACTION")
        SID = "SRC-ref:" + RID
        assert h.execute("SELECT 1 FROM raw_source WHERE source_id=?", [SID]).fetchone(), "raw_source 缺失"
        row = h.execute("SELECT evidence_id FROM evidence WHERE source_id=? AND quote=?", [SID, QUOTE]).fetchone()
        if row:
            EID = row[0]
            print("evidence exists:", EID)
        else:
            mxe = h.execute("SELECT coalesce(max(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
            EID = "EV-SUP-%06d" % (mxe + 1)
            h.execute("INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
                      "event_date,event_date_precision,confidence,extracted_by,extraction_review,legacy_refs,"
                      "created_at,updated_at,link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      [EID, SID, "url:google.github.io/gsocguides/mentor/selecting-students-and-mentors#mentors",
                       QUOTE, "en", FACT, "quote", None, "unknown", 0.9, BATCH, "checked", None, NOW, NOW, "linked"])
            print("evidence inserted:", EID)
        cidrow = h.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM]).fetchone()
        if cidrow:
            CID = cidrow[0]
            print("claim exists:", CID)
        else:
            mx = h.execute("SELECT coalesce(max(CAST(SUBSTR(claim_id,7) AS INTEGER)),0) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
            CID = "CL-RM-%d" % (mx + 1)
            h.execute("INSERT INTO claim(claim_id,claim_text,claim_type,time_start,time_end,time_precision,evidence_level,"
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
        print("claims retry", repr(e)[:100])
        try:
            h.close()
        except Exception:
            pass
        time.sleep(2)