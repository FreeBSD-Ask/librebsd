"""把 T303 术后 44 QUOTE_ANOMALY 逐条归类，写组库新表 quote_anomaly_class_g5：
LEGIT_ELLIPSIS_SPLICE / SPLICE_PARTIAL / MAIL_SUBJECT_UNMATERIALIZED / SOURCE_CARD_OR_STUB /
SOURCE_EXTRACTION_ARTIFACT / QUOTE_MINOR_PUNCT。只写审计组库（非真相库）。"""
import csv
import datetime
import sys
import duckdb

AUDIT = r"D:\librebsd\04-现代研究文献\historical_claims_audit_g5.duckdb"
RECON = "script/_008_g5/reconciliation_g5.tsv"
SPLICE = "script/_008_g5/quote_splice_class.tsv"

REF_CLASS = {
    "2112": ("SOURCE_CARD_OR_STUB", "124字占位桩（4.4BSD 书版权，不可导）"),
    "1575": ("SOURCE_EXTRACTION_ARTIFACT", "O'Reilly 网页跨页页脚插入句中（quote 正确）"),
    "55": ("SOURCE_EXTRACTION_ARTIFACT", "中文书 OCR 字间空格（quote 正确）"),
    "10147": ("SOURCE_EXTRACTION_ARTIFACT", "HTML 引号内空格 （quote 正确）"),
    "10029": ("QUOTE_MINOR_PUNCT", "引文加“ - ”分隔，源文相邻无分隔"),
    "2714": ("QUOTE_MINOR_PUNCT", "脚注 [1]/[2] 写作 vs 源上标 1/2"),
}
# 单条覆盖（优先于 REF_CLASS）
EV_OVERRIDE = {
    "EV-SUP-003088": ("SOURCE_TABLE_REFORMAT", "1979—1995 时间线表格行拼接（非连续子串，源 OAC 已补）"),
    "EV-SUP-003102": ("SOURCE_TABLE_REFORMAT", "Net/1 Net/2 时间线表格行拼接（源 OAC 已补）"),
    "EV-SUP-003112": ("SOURCE_TABLE_REFORMAT", "CSRG 名单中文重排（源 11034 已补，非逐字）"),
    "EV-SUP-003139": ("SOURCE_TABLE_REFORMAT", "CSRG 名单加 — 与逗号重排（源 11034 已补，非逐字）"),
    "EV-SUP-003221": ("SOURCE_TABLE_REFORMAT", "CSRG 名单加 — 与…重排（源 11034 已补，非逐字）"),
}

# 拼接分类（按 evidence 去重，ALL_PARTS 优先于 PARTIAL）
sp = {}
for r in csv.DictReader(open(SPLICE, encoding="utf-8"), delimiter="\t"):
    c = r["class"]
    ev = r["evidence_id"]
    if ev not in sp or c == "ALL_PARTS_VERBATIM":
        sp[ev] = c

# 44 QUOTE_ANOMALY 去重
seen = {}
for r in csv.DictReader(open(RECON, encoding="utf-8"), delimiter="\t"):
    if r["diff_class"] != "QUOTE_ANOMALY":
        continue
    ev = r["evidence_id"]
    sid = r["source_id"]
    seen[ev] = sid

rows = []
for ev, sid in sorted(seen.items()):
    ref = sid.split(":")[1] if ":" in sid else ""
    c = sp.get(ev)
    if c == "ALL_PARTS_VERBATIM":
        cls, note = "LEGIT_ELLIPSIS_SPLICE", "各段逐字、以…省文，合法拼合非错误"
    elif c == "PARTIAL":
        cls, note = "SPLICE_PARTIAL", "部分段逐字＋省略号拼合"
    elif sid.startswith("SRC-rowmine:"):
        cls, note = "MAIL_SUBJECT_UNMATERIALIZED", "邮件主题行，组库无正文落地"
    elif ev in EV_OVERRIDE:
        cls, note = EV_OVERRIDE[ev]
    elif ref in REF_CLASS:
        cls, note = REF_CLASS[ref]
    else:
        cls, note = "UNCLASSIFIED", "未归类，需人工"
    rows.append((ev, sid, cls, note))

con = duckdb.connect(AUDIT)
con.execute("""CREATE TABLE IF NOT EXISTS quote_anomaly_class_g5(
 evidence_id VARCHAR, source_id VARCHAR, class VARCHAR, note VARCHAR, batch VARCHAR, created_at TIMESTAMP)""")
BATCH = sys.argv[1] if len(sys.argv) > 1 else "t303-g5-quote-class-20261208"
con.execute("DELETE FROM quote_anomaly_class_g5 WHERE batch=?", [BATCH])
now = datetime.datetime.now().replace(microsecond=0)
con.executemany("INSERT INTO quote_anomaly_class_g5 VALUES (?,?,?,?,?,?)",
                [(a, b, c, d, BATCH, now) for a, b, c, d in rows])
print("写入", len(rows), "条（distinct QUOTE_ANOMALY）")
for (cls, n) in con.execute("SELECT class,count(*) FROM quote_anomaly_class_g5 WHERE batch=? GROUP BY 1 ORDER BY 2 DESC", [BATCH]).fetchall():
    print("  %-32s %d" % (cls, n))
con.close()
