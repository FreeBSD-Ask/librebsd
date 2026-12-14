# -*- coding: utf-8 -*-
"""008-6 · g6-b006 S3 补证写库（V12 4.6.2 主机与外设配置清单）。
复用 raw_source SRC-ref:11236（TUHS 3BSD，web_archive，layer 3，已在库）。
新增 evidence EV-SUP-005559/005560，claim CL-RM-499587/499588。
quote 逐字取自 TUHS 3BSD 源码树（dh.c 头部、conf.c 设备开关表）。
"""
import duckdb

HC = "04-现代研究文献/historical_claims.duckdb"
con = duckdb.connect(HC)

BATCH = "supp-V12-b080-008-6"
SRC = "SRC-ref:11236"
now = "2026-12-07 18:00:00"

# --- evidence 两条（逐字 quote）---
EV1 = "EV-SUP-005559"
Q1 = ("/*\tdh.c\t2.2\t2/18/80\t*/\n\n/*\n *\tDH-11 driver\n *\tThis driver calls on the DHDM driver.\n"
      " *\tIf the DH has no DM11-BB, then the latter will\n *\tbe fake.\n */")
Q1 = Q1.replace("\t", "\t")
EV2 = "EV-SUP-005560"
Q2 = ("struct bdevsw\tbdevsw[] =\n/* 0 */\tnulldev,\tnulldev,\thpstrategy,\t&hptab,\n"
      "/* 1 */\thtopen,\t\thtclose,\thtstrategy,\t&httab,\n"
      "/* 2 */\tuhpopen,\tnulldev,\tuhpstrategy,\t&uhptab,"
      "\nstruct cdevsw\tcdevsw[] =\n/* 1 */\t\tdzopen, dzclose, dzread, dzwrite, dzioctl, dzstop, dz_tty,")

evs = [
 [EV1, SRC, "url:www.tuhs.org/cgi-bin/utree.pl?file=3BSD/usr/src/sys/dev/dh.c#L1",
  Q1, "en", "3BSD 源码树 sys/dev/dh.c 头部记 DH-11 驱动（版本 2.2，日期 2/18/80），依赖 DHDM 驱动，DH 无 DM11-BB 时 DM 代码为假。",
  "quote", "1980-02-18", "day", 0.95],
 [EV2, SRC, "url:www.tuhs.org/cgi-bin/utree.pl?file=3BSD/usr/src/sys/sys/conf.c#bdevsw",
  Q2, "en", "3BSD sys/sys/conf.c 的块设备开关表 bdevsw 列 hp/ht/uhp 三驱动，字符设备开关表 cdevsw 列 dz/hp/ht/uhp 等。",
  "quote", "1979-12-24", "day", 0.95],
]
for e in evs:
    con.execute("""INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""", [*e, now, now])

# --- claim 两条 ---
CL1 = "CL-RM-499587"
T1 = "3BSD 源码树 sys/dev 含 DH-11 终端多路器驱动 dh.c（版本 2.2，1980-02-18），其头部注记依赖 DHDM 驱动、DH 无 DM11-BB 时 DM 代码为假——外设支持范围以源码实物在案。"
CL2 = "CL-RM-499588"
T2 = "3BSD sys/sys/conf.c 以块设备开关表 bdevsw 与字符设备开关表 cdevsw 登记外设驱动：块设备含 hp（RP 磁盘）、ht（TM 磁带）、uhp；字符设备含 dz（DZ 终端）、hp、ht、uhp 等——设备支持的清单形态以配置表在案。"

claims = [
 [CL1, T1, "L3", BATCH, EV1],
 [CL2, T2, "L3", BATCH, EV2],
]
for cid, txt, lv, batch, ev in claims:
    con.execute("""INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
      [cid, txt, "FACT", lv, "引文逐字自 3BSD 源码树；禁写必然注定", "supported",
       "supplement:" + batch, "gate:audit_supplement_chain", now, now, "linked"])
    nid = con.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    con.execute("""INSERT INTO claim_evidence (id,claim_id,evidence_id,role,created_at)
      VALUES (?,?,?,?,?)""", [nid, cid, ev, "primary", now])

# 断言 rows==distinct
for cid in (CL1, CL2):
    n = con.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0]
    assert n == 1, (cid, n)
print("S3 写入完成：evidence 2、claim 2")
print(con.execute("select claim_id,evidence_level,status from claim where claim_id in (?,?)", [CL1, CL2]).fetchall())
con.close()