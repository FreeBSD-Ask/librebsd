"""写 changelog：008-5 T318 填充 b012 V68 11.3.1（末次人数，Cirrus KMS ref 10123）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b012：V68 11.3.1 skeleton→filled（五名学生的末次人数，Cirrus KMS 代表项目）"
CONTENT = (
    "008-5 第十二例 T318；入 11.3 章（2015 第二次亦即末次参与）。11.3.1「五名学生的末次人数」：依 section_note，代表项目为 "
    "Cirrus 显卡 KMS（Leo Grange）。S3 复用库内源 ref 10123（Melange 2015 项目页 kristaba，raw_source 已有 academic_work），"
    "claim CL-RM-499723 + EV-SUP-005687（quote=「The aim of this project is to write a new KMS driver to handle a Cirrus "
    "CLGD 5446 card...」逐字）；另登记 ref 11491（Ian Sutton 2015 ARM SD/MMC）的 claim CL-RM-499722 留作 11.3.3 项目名目复用。"
    "S4 填 11.3.1（status filled，1202 CJK 串写多段＋1 段原文＋DOC_MINE ref10123#0）；S5 台账（exceptions V68.11.3.1 "
    "open→supplemented＋supplement 1 行）。方法论：同数 5 的“末次”语义；代表项目从前届 systembsd（软件兼容）转向 Cirrus KMS"
    "（硬件图形）；选可被 QEMU 模拟之卡＝一季内可检验的现实考量；其余 4 项缺载存疑。"
    "**门禁**：11.3.1 及第68卷 11.3.x 全零 FAIL、outline-dup/subsection-design（D1/D2/L 中 D2 有 1 卷 mismatch，已用 stash 隔离"
    "确认非本批引入、属他线，只披露不代改）、md 清。V68 skeleton 384→383。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-09"
for attempt in range(6):
    try:
        con = duckdb.connect(DB)
        if con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone():
            print("already"); con.close(); break
        nid = con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute("INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
                    [nid, today, eo, SUMMARY, CONTENT, now])
        print("inserted:", con.execute("SELECT id,entry_order FROM entries WHERE id=?", [nid]).fetchone())
        con.close(); break
    except Exception as e:
        print("retry", repr(e)[:80]); time.sleep(2)