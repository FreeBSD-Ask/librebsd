# -*- coding: utf-8 -*-
"""【敏感写·S2+S3】008-5 T318 b110：V68 6.3.1—6.3.5（2022 指令级追踪 provider kinst）。
一手源：FreeBSD Quarterly Status Report - Third Quarter 2022（freebsd-announce 邮件 id=80597，
2022-10-21，Lorenzo Salvadore），kinst 段逐字。清洗软换行后入库。
登记 ref/fulltext/block/raw_source/claim/8 evidence。动态 id + 事务 + 逐字断言 + 幂等。"""
import datetime
import hashlib
import re

import duckdb

MAILDB = "03-原始史料库/11-邮件列表史料/01-freebsd/freebsd_mail_core.duckdb"
DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b110-20261212"

mc = duckdb.connect(MAILDB, read_only=True)
raw = mc.execute("SELECT body FROM messages WHERE id=80597").fetchone()[0]
mc.close()

# 清洗：CRLF→LF；软换行（非空白\n非空白）合并为空格；段落 \n\n 保留
CONTENT = raw.replace("\r\n", "\n")
CONTENT = re.sub(r"(?<=\S)\n(?=\S)", " ", CONTENT)
CONTENT = re.sub(r"[ \t]+\n", "\n", CONTENT).strip()

TITLE = "FreeBSD Quarterly Status Report - Third Quarter 2022"
URL = "https://www.freebsd.org/status/report-2022-07-2022-09/"
BIB = ("Salvadore, Lorenzo (comp.). FreeBSD Quarterly Status Report - Third Quarter 2022[EB/OL]. 2022-10-21. "
       + URL + ".")

Q = {
    "def": "kinst is a new DTrace provider that allows for arbitrary kernel instruction tracing.",
    "amd64": ("The provider is currently implemented only for amd64, but we plan to port it to other architectures "
              "in the future as well."),
    "ondemand": ("kinst probes are created on demand by libdtrace, and a probe can be created for nearly every "
                 "instruction in the kernel."),
    "form_intro": "Probes take the form of:",
    "form": "kinst:<module>:<function>:<offset>",
    "semantics": ('where "module" is the kernel module containing the named function, "function" is the kernel '
                  "function to be traced, and \"offset\" is the offset to a specific instruction. Omitting "
                  '"offset" causes all instructions in the function to be traced. Omitting "module" causes DTrace '
                  "to search all kernel modules for the function."),
    "regs": ('A new "regs" keyword was also added to the D language, providing read-only access to CPU registers at '
             "the point where the probe fired."),
    "mechanism": ("kinst works similarly to the FBT (function boundary tracing) provider in that it places a "
                  "breakpoint on the target instruction and hooks into the kernel’s breakpoint handler. It is more "
                  "powerful than FBT since it can be used to create probes at arbitrary points within a function, "
                  "rather than at function boundaries. Because kinst has to be able to trace arbitrary instructions, "
                  "it does not emulate most of them in software but rather causes the traced thread to execute a copy "
                  "of the instruction before returning to the original code."),
    "future": ("Planned future work includes porting kinst to additional platforms, especially arm64 and riscv, and "
               "developing tooling that can use kinst to trace calls to inline functions using the kernel’s "
               "debugging symbols."),
    "sponsor": "Sponsor: Google, Inc. (GSOC 2022)",
    "contact_m": "Contact: Christos Margiolis <christos@FreeBSD.org>",
    "contact_j": "Contact: Mark Johnston <markj@FreeBSD.org>",
}
for k, q in Q.items():
    assert q in CONTENT, "quote 非清洗全文逐字子串[%s]: %s" % (k, q[:70])

CLAIM_TEXT = (
    "FreeBSD GSoC 2022 项目 kinst（联系人 Christos Margiolis、Mark Johnston，Google 资助）实现内核任意指令级追踪：kinst 是新的 "
    "DTrace provider，探针按需由 libdtrace 创建、可对内核几乎每条指令建探针；探针形式 kinst:<module>:<function>:<offset>，"
    "省略 offset 追踪函数全部指令、省略 module 搜全部内核模块；实现上与 FBT 类似——在目标指令设断点并挂入内核断点处理程序，"
    "但因须追踪任意指令，多数指令不在软件中模拟，而是让被追踪线程执行指令副本后返回原代码；新增 regs 关键字提供探针触发点的 "
    "CPU 寄存器只读访问；当前仅 amd64，未来计划移植 arm64/riscv 并开发追踪 inline 函数调用的工具。"
)

rc = duckdb.connect(REFDB)
RID = str(rc.execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0] + 1)
if rc.execute("SELECT count(*) FROM reference WHERE id=?", [RID]).fetchone()[0] == 0:
    rc.execute(
        'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,bibliography_entry,'
        'year_raw,created_at,updated_at,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
        [RID, TITLE, "Lorenzo Salvadore / The FreeBSD Project", 2022, URL, "primary", "status_report", "ok", BIB,
         "2022", now, now, "mail_list_export"])
    rc.execute(
        "INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at,encoding,line_ending) "
        "VALUES (?,?,?,?,?,?,?,?)",
        ["FT-NULL-" + RID, RID, CONTENT, len(CONTENT), "mail_list_export", now, "UTF-8", "LF"])
    bid = str(rc.execute("SELECT max(CAST(id AS INTEGER)) FROM fulltext_blocks").fetchone()[0] + 1)
    rc.execute(
        "INSERT INTO fulltext_blocks(id,reference_id,block_index,block_index_raw,block_type,block_level,"
        "block_content,block_page,block_context,char_offset_start,char_offset_end) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [bid, RID, "0", "0", "paragraph", "1", CONTENT, "", "", 0, len(CONTENT)])
    print("ref+fulltext+block 登记:", RID, "| chars:", len(CONTENT))
content = rc.execute("SELECT content FROM fulltext WHERE reference_id=?", [RID]).fetchone()[0]
assert content == CONTENT
ref_sha = hashlib.sha256(CONTENT.encode("utf-8")).hexdigest()
rc.close()

SID = "SRC-ref:" + RID
con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 0:
    con.execute(
        "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,title,source_type,carrier,"
        "tier_basis,source_date,date_precision,author,organization,first_hand,contemporary,retrospective,provenance_url,"
        "acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [SID, "ref", REFDB, "references", RID, TITLE, "official_doc", "mailing_list",
         "FreeBSD 官方季度状态报告（2022 Q3），经 freebsd-announce 公告列表分发；kinst 段含项目定义/探针形式/实现/未来工作/资助方/联系人",
         "2022-10-21", "day", "Lorenzo Salvadore", "FreeBSD Project", True, True, False, URL, now, "mail_list_export",
         False, now, now, "db_fulltext", ref_sha])
    print("raw_source 插入")
if con.execute("SELECT count(*) FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]:
    cid = con.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]
    print("claim 已存在:", cid)
else:
    m = con.execute("SELECT MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    cid = "CL-RM-%d" % (m + 1)
    assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
    con.execute(
        "INSERT INTO claim(claim_id,claim_text,claim_type,time_precision,evidence_level,wording_gate,status,"
        "created_by,reviewed_by,created_at,updated_at,evidence_link_status,date_certainty) "
        "VALUES (?,?,'FACT','year','L3','attribution_allowed','supported',?,?,?,?,'linked','known')",
        [cid, CLAIM_TEXT, BY, BY, now, now])
    print("claim 插入:", cid)

EVS = [
    ("url#def", Q["def"], "kinst 定义：新的 DTrace provider，可任意内核指令追踪"),
    ("url#ondemand", Q["ondemand"], "探针按需由 libdtrace 创建，几乎每条指令可探"),
    ("url#form", Q["form_intro"] + " " + Q["form"], "探针形式 kinst:<module>:<function>:<offset>"),
    ("url#semantics", Q["semantics"], "module/function/offset 语义；省略 offset/module 的规则"),
    ("url#mechanism", Q["mechanism"], "实现：断点+内核断点处理程序，执行指令副本（不模拟）；强于 FBT"),
    ("url#regs", Q["regs"], "新增 regs 关键字：探针触发点 CPU 寄存器只读访问"),
    ("url#future", Q["future"], "未来工作：移植 arm64/riscv，开发 inline 函数追踪工具"),
    ("url#sponsor", Q["sponsor"], "资助方：Google, Inc. (GSOC 2022)"),
    ("url#contact", Q["contact_m"] + " " + Q["contact_j"], "联系人：Christos Margiolis（学生）、Mark Johnston（导师）"),
]
evids = []
for anchor, quote, fact in EVS:
    row = con.execute("SELECT evidence_id FROM evidence WHERE anchor=? AND quote=?", [anchor, quote]).fetchone()
    if row:
        evids.append(row[0]); print("已存在:", row[0]); continue
    me = con.execute("SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    evid = "EV-SUP-%06d" % (me + 1)
    con.execute(
        "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
        "event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status) "
        "VALUES (?,?,?,?,'en',?,'quote','2022-10-21','day',0.95,?,'checked',?,?,'linked')",
        [evid, SID, anchor, quote, fact, BY, now, now])
    evids.append(evid); print("插入:", evid)
for evid in evids:
    if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
        con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=?", [cid]).fetchone()[0]
print("FINAL claim=%s evidences=%d links=%d ref=%s" % (cid, len(evids), n3, RID))
assert n1 == 1 and n3 == len(evids)
con.close()
