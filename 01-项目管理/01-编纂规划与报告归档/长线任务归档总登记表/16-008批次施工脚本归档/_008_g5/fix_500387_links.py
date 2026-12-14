# -*- coding: utf-8 -*-
"""008-5 T318 整改 b118 修复：为 CL-RM-500387 补齐 claim_evidence 链接，并追加 casper 服务引文（ref11619）。"""
import datetime
import duckdb
import time

HC = "04-现代研究文献/historical_claims.duckdb"
BATCH = "supp-V68-b118-20261213"
NOW = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
CASPER_Q = ("The application might need a service such as a DNS lookup or opening multiple files, "
            "which won't be allowed in the sandbox. Casper makes it possible to utilise these services "
            "from inside the sandbox.")

for attempt in range(6):
    try:
        hc = duckdb.connect(HC)
        hc.execute("BEGIN TRANSACTION")
        SID = "SRC-ref:11619"
        # 1) 追加 casper 引文 evidence
        ex = hc.execute("SELECT evidence_id FROM evidence WHERE source_id=? AND quote=?", [SID, CASPER_Q]).fetchone()
        if ex:
            casper_eid = ex[0]; print("casper evidence exists:", casper_eid)
        else:
            mxe = hc.execute("SELECT coalesce(max(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
            casper_eid = "EV-SUP-%06d" % (mxe + 1)
            hc.execute(
                "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
                "event_date,event_date_precision,confidence,extracted_by,extraction_review,legacy_refs,"
                "created_at,updated_at,link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [casper_eid, SID, "url:SummerOfCode2020Projects/CapsicumizationOfTheBaseSystem#approach", CASPER_Q, "en",
                 "工具进沙箱后 DNS/开多文件等服务需经 Casper 递入", "quote", "2020-12-31", "year", 0.9,
                 BATCH, "checked", None, NOW, NOW, "linked"])
            print("casper evidence inserted:", casper_eid)
        # 2) 补齐 500387 全部 evidence 链接（含 casper）
        eids = [r[0] for r in hc.execute("SELECT evidence_id FROM evidence WHERE source_id=?", [SID]).fetchall()]
        for eid in eids:
            if not hc.execute("SELECT 1 FROM claim_evidence WHERE claim_id='CL-RM-500387' AND evidence_id=?", [eid]).fetchone():
                nid = hc.execute("SELECT coalesce(max(id),0)+1 FROM claim_evidence").fetchone()[0]
                hc.execute("INSERT INTO claim_evidence(id,claim_id,evidence_id,role,strength,created_at) VALUES (?,?,?,?,?,?)",
                           [nid, "CL-RM-500387", eid, "unspecified", None, NOW])
                print("  linked:", eid)
        hc.execute("COMMIT")
        n = hc.execute("SELECT count(*) FROM claim_evidence WHERE claim_id='CL-RM-500387'").fetchone()[0]
        print("RESULT links for 500387:", n)
        hc.close()
        break
    except Exception as e:
        print("retry", repr(e)[:140])
        try:
            hc.close()
        except Exception:
            pass
        time.sleep(2)