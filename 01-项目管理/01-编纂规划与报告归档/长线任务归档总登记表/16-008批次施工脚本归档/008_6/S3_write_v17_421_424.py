# -*- coding: utf-8 -*-
"""008-6 g6-b011 · V17 4.2.1 / 4.2.4 T318 填充 S3（写库）。

源：ref 822（Just for Fun, HarperBusiness 2001, academic_work, layer 5）。
quote 一律由库内 fulltext_blocks 原文「按起止锚切段」取得（保证连续逐字，保留原文换行），
不使用手打文本；切段后断言 q in block_content 且不含 U+00AD。
"""
import duckdb

HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)

BATCH = "supp-V17-b011-008-6"
SRC = "SRC-ref:822"
now = "2026-12-08 20:00:00"


def blk(bi):
    return r.execute(
        "select id, block_content from fulltext_blocks where reference_id='822' and block_index=?",
        [bi],
    ).fetchone()


def cut(bi, a, b):
    bid, t = blk(bi)
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t, bi
    assert "\u00ad" not in q, ("软连字符", bi)
    return bid, q


EVS = []
CLS = []

# ---- 4.2.1A：第一台计算机 = 外祖父的 VIC-20 ----
bid, q = cut("162", '"What about your first computer?"', 'About that size. "')
EVS.append(["EV-SUP-005562", f"block:references_fulltext:{bid}", q, "en", None, None,
            "Torvalds 自述第一台计算机是外祖父买的 Commodore VIC-20，装在盒子里寄来；以下对话出自 Just for Fun。", 0.9])
CLS.append(["CL-RM-499590",
            "托瓦兹的第一台计算机是外祖父购入的 Commodore VIC-20，他自述“装在盒子里”寄到——早年接触计算机的实物起点以当事人自述在案。",
            "EV-SUP-005562"])

# ---- 4.2.1B：成长期仅三台机 ----
bid, q = cut("168", "I had only three computers while I was growing up.",
             "predecessors to the present-day PCs.")
EVS.append(["EV-SUP-005563", f"block:references_fulltext:{bid}", q, "en", None, None,
            "Torvalds 记成长期间只有三台计算机，VIC-20 继承自外祖父，并称其为家用机先声。", 0.9])
CLS.append(["CL-RM-499591",
            "托瓦兹自述成长期间仅有 3 台计算机，其中 VIC-20 继承自外祖父，属最早一批“家用”计算机的前身——早期接触面以自述在案。",
            "EV-SUP-005563"])

# ---- 4.2.4A：1991-01-02 购机 ----
bid, q = cut("237", "With my Christmas-and-birthday money in hand", "on credit.")
EVS.append(["EV-SUP-005564", f"block:references_fulltext:{bid}", q, "en", "1991-01-02", "day",
            "Torvalds 记 1991 年 1 月 2 日以圣诞节与生日礼金为首付、以分期方式购入 18 000 芬兰马克（约 3 500 美元）的计算机。", 0.95])
CLS.append(["CL-RM-499592",
            "1991 年 1 月 2 日，托瓦兹以礼金作三分之一首付、分期购入 18 000 芬兰马克（约 3 500 美元）的计算机——购机节点与金额以当事人自述在案。",
            "EV-SUP-005564"])

# ---- 4.2.4B：终端模拟 → 裸硬件工程起跑 ----
bid, q = cut("243", "I relied upon terminal emulation whenever I", "I didn't want to do the")
EVS.append(["EV-SUP-005565", f"block:references_fulltext:{bid}", q, "en", None, None,
            "Torvalds 记因 Minix 终端模拟不足，遂起意自写终端模拟程序，并决定不经 Minix、直接在裸硬件层实现。", 0.9])
CLS.append(["CL-RM-499593",
            "因 Minix 的终端模拟不敷拨号使用，托瓦兹自述起意自写终端模拟程序，并决定绕过 Minix、直接在裸硬件层实现——工程起跑的技术动因以自述在案。",
            "EV-SUP-005565"])

# ---- 写 evidence ----
for ev, anchor, quote, lang, edate, eprec, fact, conf in EVS:
    n = c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0]
    assert n == 0, (ev, n)
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, SRC, anchor, quote, lang, fact, "quote", edate, eprec, conf, now, now])

# ---- 写 claim ----
for cid, txt, ev in CLS:
    n = c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0]
    assert n == 0, (cid, n)
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L4", "引文逐字自 Just for Fun；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("""insert into claim_evidence (id,claim_id,evidence_id,role,created_at)
      values (?,?,?,?,?)""", [nid, cid, ev, "primary", now])

for cid in ["CL-RM-499590", "CL-RM-499591", "CL-RM-499592", "CL-RM-499593"]:
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 1
print("S3 完成：evidence 4、claim 4")
print(c.execute("select claim_id,evidence_level,status,length(claim_text) from claim where claim_id like 'CL-RM-49959%' order by claim_id").fetchall())
print(c.execute("select evidence_id,length(quote),anchor from evidence where evidence_id between 'EV-SUP-005562' and 'EV-SUP-005565' order by evidence_id").fetchall())
c.close(); r.close()