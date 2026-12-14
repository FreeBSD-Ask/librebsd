#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FR-031 整改清单：扫 dg5 V68 已填 b109-b117 小节，列字数差与第二段引文源候选。"""
import os, re, glob, duckdb

ROOT = r"D:\librebsd"
DB = os.path.join(ROOT, "04-现代研究文献", "historical_claims_audit_g5.duckdb")
VOL = os.path.join(ROOT, "05-卷册大纲", "第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）")

con = duckdb.connect(DB, read_only=True)

def body_chars(path):
    t = open(path, encoding="utf-8").read()
    # 去 frontmatter
    m = re.match(r"^---.*?---\n", t, re.S)
    body = t[m.end():] if m else t
    # 去文献段
    body = re.split(r"\n## 文献", body)[0]
    # 去证据块（DOC_MINE/ROW_MINE 起，到文件尾）
    body = re.split(r"<!-- DOC_MINE:", body)[0]
    body = re.split(r"<!-- ROW_MINE:", body)[0]
    # 数 CJK 字符
    cjk = re.findall(r"[一-鿿]", body)
    return len(cjk), body

def claim_evidence(cid):
    try:
        return con.execute(
            "SELECT e.evidence_id, e.source_id, e.quote FROM claim_evidence e "
            "JOIN claim c ON c.claim_id=e.claim_id WHERE c.claim_id=? ORDER BY e.source_id",
            [cid]).fetchall()
    except Exception as ex:
        return [("ERR", str(ex), "")]

rows = []
for p in glob.glob(os.path.join(VOL, "**", "*.md"), recursive=True):
    t = open(p, encoding="utf-8").read()
    if "status: filled" not in t: continue
    m = re.match(r"^---\n(.*?)\n---\n", t, re.S)
    if not m: continue
    fm = m.group(1)
    sec = re.search(r"subsection:\s*(\S+)", fm)
    batch = re.search(r"批 (b\d+)", fm)
    if not batch: continue
    n, body = body_chars(p)
    # 取本节的 claim 与第二段引文候选
    cids = re.findall(r"claim\.(CL-RM-\d+|CL-\d{1,2}-\d{1,5})", t)
    ev = []
    for cid in set(cids):
        for r in claim_evidence("CL-RM-"+cid.split("CL-RM-")[1] if cid.startswith("CL-RM-") else cid):
            ev.append(r)
    rows.append((batch.group(1), sec.group(1) if sec else "?", n, 1200-n, len(set(cids)), len(ev), os.path.basename(p)))

rows.sort(key=lambda r: r[3])
print("批\t小节\t字数\t差\tclaims\tevidence")
for r in rows:
    print(f"{r[0]}\t{r[1]}\t{r[2]}\t{r[3]:+d}\t{r[4]}\t{r[5]}")
print(f"\n合计 {len(rows)} 节, 总字数 {sum(r[2] for r in rows)}, 平均 {sum(r[2] for r in rows)//len(rows)}, 差<250 的 {sum(1 for r in rows if r[3]<250)} 节")
