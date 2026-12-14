# -*- coding: utf-8 -*-
"""008-6 g6-b101 · V74 6.1.3（Pearce 2022 缺陷率）／6.6.3（UNESCO 人权路径）外部文献填充。

源：arXiv:2108.09293（ref 11607，学术记载 L2）与 UNESCO《人工智能伦理建议书》（ref 11608，官方文档 L3）。
四 claim（每块一条）：Pearce 样本与约四成／CodeQL 自动＋人工；UNESCO 通过日／人权贯穿全生命周期。
"""
import hashlib
import json
import os
import re
import subprocess

import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
HA = ROOT + r"\04-现代研究文献\historical_claims_audit.duckdb"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V74.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V74.tsv"
TAG = "008-6-g6-b101"
SESSION = "DESKTOP-M5P610N:main-b101"
BATCH = "supp-V74-b101-008-6"
FLBATCH = "008-6-g6-b101-v74ext-20261213"
STAMP = "2026-12-13T04:00:00"
now = "2026-12-13 04:00:00"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


REUSE = os.environ.get("LOCK_IDS")
if REUSE:
    cmin, cmax = [int(x) for x in REUSE.split(",")]
    print("reuse lock", cmin, cmax)
else:
    rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                        "--scope", "tag", "--tag", TAG, "--session", SESSION, "--count", "4"])
    info = json.loads(out[out.index("{"):])
    assert info.get("ok") is True, ("acquire failed", info, err)
    cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
    assert cmax - cmin == 3, (cmin, cmax)
    print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)

# raw_source 登记（两份外部文献；幂等）
SRC_META = {
    "SRC-ref:11607": ("11607", "academic_work", "https://arxiv.org/abs/2108.09293",
                      "2022_Pearce_asleep_at_the_keyboard_Copilot_security.md",
                      "Pearce H, Ahmad B, Tan B, Dolan-Gavitt B, Karri R", "2022", "2022", "web_fetch_arxiv",
                      "2021-08-01", "2022-12-31", "2021-2022"),
    "SRC-ref:11608": ("11608", "official_doc", "https://www.unesco.org/en/legal-affairs/recommendation-ethics-artificial-intelligence",
                      "2021_UNESCO_recommendation_ethics_of_AI.md",
                      "UNESCO", "2021", "2021", "web_fetch_official",
                      "2021-11-23", "2021-11-23", "2021-11-23"),
}
for sid, (pk, stype, url, fn, author, sdate, disp, method, dstart, dend, dcert) in SRC_META.items():
    if c.execute("select count(*) from raw_source where source_id=?", [sid]).fetchone()[0]:
        print("raw_source 已存在", sid)
        continue
    fp = ROOT + r"\04-现代研究文献\03-文献下载\06-html-snapshots\\" + fn
    fh = hashlib.sha256(open(fp, "rb").read()).hexdigest()
    ft_txt = r.execute("select content from fulltext where reference_id=?", [pk]).fetchone()[0]
    th = hashlib.sha256(ft_txt.encode()).hexdigest()
    title = r.execute("select title from reference where id=?", [pk]).fetchone()[0]
    c.execute("""insert into raw_source (source_id,namespace,source_db,source_table,local_pk,content_hash,
      title,source_type,carrier,source_layer,tier_basis,source_date,date_precision,author,
      first_hand,contemporary,retrospective,provenance_url,acquired_at,acquisition_method,
      legacy_status,created_at,updated_at,locator_kind,local_path,text_column,text_hash,revision,
      date_start,date_end,date_certainty,date_display)
      values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
              [sid, "ref", "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",
               "references", pk, fh, title, stype, "web", 2,
               "source_tier=primary;status=active", sdate, "year" if sdate == "2022" else "day", author,
               False, False, False, url, "2026-12-13", method,
               "active", now, now, "db_fulltext",
               "04-现代研究文献/03-文献下载/06-html-snapshots/" + fn, "content", th, 1,
               dstart, dend, "unknown", disp])
    print("raw_source 写入", sid)

# 证据 4 条
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence "
              "where regexp_matches(evidence_id,'^EV-SUP-[0-9]{6}$')").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 5)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
for i in range(4):
    cid = "CL-RM-%d" % (cmin + i)
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)


def blk(bid):
    row = r.execute("select id, block_content from fulltext_blocks where id=?", [bid]).fetchone()
    assert row is not None, bid
    return row[0], row[1]


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return q


_, t1 = blk("1686422")
_, t2 = blk("1686440")
_, t3 = blk("1686457")
_, t4 = blk("1686463")
q1 = cut(t1, "In total, we produce 89", "40 % to be vulnerable.")
q2 = cut(t2, "In this work, we gauge", "alongside our manual code inspection.")
q3 = cut(t3, "1. Adopts the present Recommendation", "twenty-third day of November 2021;")
q4 = cut(t4, "Therefore, respect", "is essential throughout the life cycle of AI systems.")

EVS = [
    (evs[0], "SRC-ref:11607", q1, "2022-01-01", "year",
     "Pearce 等以 89 个场景、1 689 个生成程序评估 GitHub Copilot 的代码安全，约四成含脆弱性。"),
    (evs[1], "SRC-ref:11607", q2, "2022-01-01", "year",
     "该研究以 CodeQL 自动扫描与人工代码审阅并行的方式判定脆弱性，自动化审查被置于人工复核之侧。"),
    (evs[2], "SRC-ref:11608", q3, "2021-11-23", "day",
     "UNESCO《人工智能伦理建议书》于 2021 年 11 月 23 日经大会通过。"),
    (evs[3], "SRC-ref:11608", q4, "2021-11-23", "day",
     "该建议书以人权路径为底色：人权与人的尊严的尊重、保护与促进贯穿 AI 系统全生命周期。"),
]
CLS = [
    ("CL-RM-%d" % cmin, "L2",
     "Pearce 等以 89 个场景、1 689 个生成程序评估 GitHub Copilot 的代码安全，约四成含脆弱性。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "L2",
     "该研究以 CodeQL 自动扫描与人工代码审阅并行的方式判定脆弱性，自动化审查被置于人工复核之侧。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "L3",
     "UNESCO《人工智能伦理建议书》于 2021 年 11 月 23 日经大会通过。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "L3",
     "该建议书以人权路径为底色：人权与人的尊严的尊重、保护与促进贯穿 AI 系统全生命周期。", evs[3]),
]
WG = "引文逐字自原文；禁写成必然／注定"
for idx, (ev, src, q, edate, eprec, fact) in enumerate(EVS):
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, src, "block:references_fulltext:%s" % ["1686422", "1686440", "1686457", "1686463"][idx],
               q, "en", fact, "quote", edate, eprec, 0.9, now, now])
for cid, level, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", level, WG, "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])
print("claim/evidence 写入完成")

# fill_link（审计库）
a = duckdb.connect(HA)
LINKS = [
    ("SS-0018661", ["CL-RM-%d" % cmin, "CL-RM-%d" % (cmin + 1)]),
    ("SS-0018684", ["CL-RM-%d" % (cmin + 2), "CL-RM-%d" % (cmin + 3)]),
]
for uid, cids in LINKS:
    n = a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0]
    assert n == 0, (uid, n)
    for i, cid in enumerate(cids, 1):
        a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                     values (?,?,?,?,?,?,?)""",
                  [cid, uid, i, True, "fill_link_v0_20261207", FLBATCH, STAMP])
a.close()
print("fill_link 写入完成")

# exceptions
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")
EXC_UPD = {
    "V74.6.1.3": ("doc_mine", "ref:11607", "CL-RM-%d" % cmin),
    "V74.6.6.3": ("doc_mine", "ref:11608", "CL-RM-%d" % (cmin + 2)),
}
for key, (rk, rref, rcid) in EXC_UPD.items():
    done = False
    for i, ln in enumerate(lines):
        cols = ln.split("\t")
        if cols[0] == key:
            assert len(cols) == 10 and cols[4] == "open", (key, len(cols), cols[4])
            cols[4], cols[5], cols[6], cols[7] = "supplemented", rk, rref, rcid
            lines[i] = "\t".join(cols)
            done = True
            break
    assert done, key + " row missing"
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

# supplement
sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"
SUPROWS = [
    ("V74.6.1.3", "11607", "CL-RM-%d" % cmin, "academic_work", "1686422", "A",
     "05-卷册大纲/第74卷-BSD 史学理论：认识、解释与反思（1980–2026）/第6章-AI 时代的软件历史研究/6.1-AI 辅助源码分析的方法边界与可复核性/6.1.3-安全审查的自动化限度"),
    ("V74.6.1.3", "11607", "CL-RM-%d" % (cmin + 1), "academic_work", "1686440", "B",
     "05-卷册大纲/第74卷-BSD 史学理论：认识、解释与反思（1980–2026）/第6章-AI 时代的软件历史研究/6.1-AI 辅助源码分析的方法边界与可复核性/6.1.3-安全审查的自动化限度"),
    ("V74.6.6.3", "11608", "CL-RM-%d" % (cmin + 2), "official_doc", "1686457", "A",
     "05-卷册大纲/第74卷-BSD 史学理论：认识、解释与反思（1980–2026）/第6章-AI 时代的软件历史研究/6.6-人类研究者与 AI 协作的证据边界/6.6.3-全球伦理标准的参照框架"),
    ("V74.6.6.3", "11608", "CL-RM-%d" % (cmin + 3), "official_doc", "1686463", "B",
     "05-卷册大纲/第74卷-BSD 史学理论：认识、解释与反思（1980–2026）/第6章-AI 时代的软件历史研究/6.6-人类研究者与 AI 协作的证据边界/6.6.3-全球伦理标准的参照框架"),
]
for key, ref, cid, stype, bid, tag, topic in SUPROWS:
    sup += "\t".join([key, "corpus_gap", ref, cid, stype, "primary", "D2",
                      "supp-V74-b101", "supplemented", "DOC_MINE ref%s#%s %s：%s" % (ref, bid, tag, topic)]) + "\n"
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("exceptions/supplement 写入完成")
c.close()
r.close()
print("b101 完成：2 节 filled、4 块、claim 4、fill_link 4、exceptions 2、supplement 4")