# -*- coding: utf-8 -*-
"""008-6 · g6-b006 补证写库纠正（V12 4.6.2）。

纠正事项（红线：引用逐字保真）：
1. EV-SUP-005559 原 quote 截断 dh.c 头注、并人为补 "*/" → 改为完整连续块。
2. EV-SUP-005560 原 quote 跨 "{"、"#ifdef ERNIE" 拼接 bdevsw 与 cdevsw → 改为 bdevsw 连续块。
3. 新增 EV-SUP-005561（cdevsw 连续块）＋ CL-RM-499589。
4. 三条 claim 文本按 ERNIE 条件与 conf.c 版本校正。

quote 逐字取自 TUHS 3BSD 源码树（2026-12-08 重取核对）。
"""
import duckdb

HC = "04-现代研究文献/historical_claims.duckdb"
con = duckdb.connect(HC)
now = "2026-12-08 10:00:00"

Q1 = ("/*\tdh.c\t2.2\t2/18/80\t*/\n\n/*\n"
      " *\tDH-11 driver\n"
      " *\tThis driver calls on the DHDM driver.\n"
      " *\tIf the DH has no DM11-BB, then the latter will\n"
      " *\tbe fake. To insure loading of the correct DM code,\n"
      " *\tlib2 should have dhdm.o, dh.o and dhfdm.o in that order.\n */")

Q2 = ("struct bdevsw\tbdevsw[] =\n{\n"
      "/* 0 */\tnulldev,\tnulldev,\thpstrategy,\t&hptab,\n"
      "/* 1 */\thtopen,\t\thtclose,\thtstrategy,\t&httab,\n"
      "#ifdef ERNIE\n"
      "/* 2 */\tuhpopen,\tnulldev,\tuhpstrategy,\t&uhptab,\n"
      "/* 3 */\turpopen,\tnulldev,\turpstrategy,\t&urptab,\n"
      "#endif\n"
      "\t0,\n};")

Q3 = ("struct cdevsw\tcdevsw[] =\n{\n"
      "/* 0 */\t\tcnopen, cnclose, cnread, cnwrite, cnioctl, nulldev, 0,\n"
      "/* 1 */\t\tdzopen, dzclose, dzread, dzwrite, dzioctl, dzstop, dz_tty,\n"
      "/* 2 */\t\tsyopen, nulldev, syread, sywrite, syioctl, nulldev, 0,\n"
      "/* 3 */\t\tnulldev, nulldev, mmread, mmwrite, nodev, nulldev, 0,\n"
      "/* 4 */\t\tnulldev, nulldev, hpread, hpwrite, nodev, nodev, 0,\n"
      "/* 5 */\t\thtopen,  htclose, htread, htwrite, nodev, nodev, 0,\n"
      "#ifdef ERNIE\n"
      "/* 6 */\t\tvpopen, vpclose, nodev, vpwrite, vpioctl, nulldev, 0,\n"
      "/* 7 */\t\tklopen, klclose, klread, klwrite, klioctl, nulldev, kl_tty,\n"
      "#else\n"
      "/* 6 */\t\tnodev, nodev, nodev, nodev, nodev, nodev, 0,\n"
      "/* 7 */\t\tnodev, nodev, nodev, nodev, nodev, nodev, 0,\n"
      "#endif\n"
      "/* 8 */\t\tflopen, flclose, flread, flwrite, nodev, nodev, 0,\n"
      "/* 9 */\t\tmxopen, mxclose, mxread, mxwrite, mxioctl, nulldev, 0,\n"
      "#ifdef ERNIE\n"
      "/* 10 */\tuhpopen, nulldev, uhpread, uhpwrite, nodev, nodev, 0,\n"
      "/* 11 */\turpopen, nulldev, urpread, urpwrite, nodev, nodev, 0,\n"
      "#endif\n"
      "\t\t0,\n};")

# --- 1/2 更新既有 evidence（quote + fact_text）---
F1 = ("3BSD 源码树 sys/dev/dh.c 头部记 DH-11 驱动（版本 2.2，日期 2/18/80），"
      "依赖 DHDM 驱动，DH 无 DM11-BB 时 DM 代码为假，并规定链接顺序为 dhdm.o、dh.o、dhfdm.o。")
F2 = ("3BSD sys/sys/conf.c 的块设备开关表 bdevsw 登记 hp（RP 系列磁盘）、ht（TM 系列磁带），"
      "uhp／urp 两项置于 #ifdef ERNIE 条件内。")
con.execute("UPDATE evidence SET quote=?, fact_text=?, updated_at=? WHERE evidence_id=?",
            [Q1, F1, now, "EV-SUP-005559"])
con.execute("UPDATE evidence SET quote=?, fact_text=?, updated_at=? WHERE evidence_id=?",
            [Q2, F2, now, "EV-SUP-005560"])

# --- 3 新增 evidence EV-SUP-005561 ---
assert con.execute("SELECT count(*) FROM evidence WHERE evidence_id='EV-SUP-005561'").fetchone()[0] == 0
con.execute("""INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
  evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
  VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
  ["EV-SUP-005561", "SRC-ref:11236",
   "url:www.tuhs.org/cgi-bin/utree.pl?file=3BSD/usr/src/sys/sys/conf.c#cdevsw",
   Q3, "en",
   "3BSD sys/sys/conf.c 的字符设备开关表 cdevsw 依次登记 cn、dz、sy、mm、hp、ht、fl、mx 等入口，"
   "vp／kl／uhp／urp 置于 #ifdef ERNIE 条件内。",
   "quote", "1980-01-05", "day", 0.95, now, now])

# --- 校正 claim 文本 + 新增 CL-RM-499589 ---
T1 = ("3BSD 源码树 sys/dev 含 DH-11 终端多路器驱动 dh.c（版本 2.2，1980-02-18），"
      "其头部注记依赖 DHDM 驱动、DH 无 DM11-BB 时 DM 代码为假，并规定链接顺序应为 dhdm.o、dh.o、dhfdm.o"
      "——外设型号与装载约束以源码实物在案。")
T2 = ("3BSD sys/sys/conf.c 的块设备开关表 bdevsw 登记 hp（RP 系列磁盘）、ht（TM 系列磁带），"
      "uhp／urp 两项置于 #ifdef ERNIE 条件内——块设备支持范围以配置表在案。")
T3 = ("3BSD sys/sys/conf.c 的字符设备开关表 cdevsw 依次登记 cn、dz、sy、mm、hp、ht、fl、mx 等入口，"
      "vp／kl／uhp／urp 置于 #ifdef ERNIE 条件内——字符设备支持范围以配置表在案。")

for cid, txt in (("CL-RM-499587", T1), ("CL-RM-499588", T2)):
    con.execute("UPDATE claim SET claim_text=?, updated_at=? WHERE claim_id=?", [txt, now, cid])

BATCH = "supp-V12-b080-008-6"
assert con.execute("SELECT count(*) FROM claim WHERE claim_id='CL-RM-499589'").fetchone()[0] == 0
con.execute("""INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
  status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
  VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
  ["CL-RM-499589", T3, "FACT", "L3", "引文逐字自 3BSD 源码树；禁写必然注定", "supported",
   "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])

nid = con.execute("SELECT coalesce(max(id),0)+1 FROM claim_evidence").fetchone()[0]
con.execute("""INSERT INTO claim_evidence (id,claim_id,evidence_id,role,created_at)
  VALUES (?,?,?,?,?)""", [nid, "CL-RM-499589", "EV-SUP-005561", "primary", now])

# --- 断言 ---
for cid in ("CL-RM-499587", "CL-RM-499588", "CL-RM-499589"):
    n = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
    assert n == 1, (cid, n)
    r = con.execute("SELECT e.quote FROM claim_evidence ce JOIN evidence e ON e.evidence_id=ce.evidence_id WHERE ce.claim_id=?", [cid]).fetchall()
    assert len(r) == 1, (cid, r)
row = con.execute("SELECT quote FROM evidence WHERE evidence_id='EV-SUP-005559'").fetchone()
assert row[0] == Q1
print("纠正完成")
print(con.execute("SELECT claim_id, evidence_level, status, length(claim_text) FROM claim WHERE claim_id IN ('CL-RM-499587','CL-RM-499588','CL-RM-499589') ORDER BY claim_id").fetchall())
print(con.execute("SELECT evidence_id, length(quote) FROM evidence WHERE evidence_id IN ('EV-SUP-005559','EV-SUP-005560','EV-SUP-005561') ORDER BY evidence_id").fetchall())
con.close()