# -*- coding: utf-8 -*-
"""008-6 g6-b096：为 ref11157（Slashdot 访谈引文卡）与 ref10251（OSNews 访谈全文）补
fulltext 与 fulltext_blocks。

背景：两 ref 由旧通道登记（仅 reference 行），从未经 ingest 管线落 fulltext／blocks，
致 V51 文化节无法立 DOC_MINE 块锚（b095 发现）。本脚本按 ingest_all.rs 的
para_split 逻辑精确复刻（split "\n\n" → 空白归一 → 短段合并至 ≥40 字符），
写 references_fulltext 基表。幂等：已存在 fulltext 行则跳过。
"""
import hashlib
import re
import duckdb

RT = r"04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
NOW = "2026-12-12T15:40:00+08:00"
WS = re.compile(r"[\s\x1c-\x1f]+")

JOBS = [
    ("11157", r"04-现代研究文献/01-参考文献总目/99-考据新增/20261125_v27b014_dillon_slashdot.md"),
    ("10251", r"04-现代研究文献/03-文献下载/07-网页参考/20261112_osnews_interview-matthew-dillon-dragonfly-bsd.md"),
]


def para_split(text):
    raw = []
    for s in text.split("\n\n"):
        p = " ".join(x for x in WS.split(s) if x)
        if p:
            raw.append(p)
    paras, buf = [], ""
    for p in raw:
        if len(p) < 40 and buf:
            buf = buf + " " + p
            if len(buf) >= 40:
                paras.append(buf)
                buf = ""
        else:
            if buf:
                paras.append(buf)
                buf = ""
            paras.append(p)
    if buf:
        paras.append(buf)
    return paras


def next_id(c, table):
    m = c.execute("select coalesce(max(CAST(id AS BIGINT)),0)+1 from " + table
                  + " where regexp_matches(id, '^[0-9]+$')").fetchone()[0]
    return str(m)


c = duckdb.connect(RT)
for ref, fp in JOBS:
    has_ft = c.execute("select count(*) from fulltext where reference_id=?", [ref]).fetchone()[0]
    if has_ft:
        print(ref, "fulltext 已存在，跳过")
        continue
    raw = open(fp, "rb").read()
    text = raw.decode("utf-8")
    assert "\ufffd" not in text
    paras = para_split(text)
    ft_id = next_id(c, "fulltext")
    c.execute("""insert into fulltext (id, reference_id, content, char_count, extraction_method, extracted_at, encoding, line_ending)
                 values (?,?,?,?,?,?,?,?)""",
              [ft_id, ref, text, len(text), "native_text", NOW, "utf-8", "LF"])
    bid = next_id(c, "fulltext_blocks")
    for k, para in enumerate(paras):
        c.execute("""insert into fulltext_blocks (id, reference_id, block_index, block_type, block_level, block_content)
                     values (?,?,?,?,?,?)""",
                  [bid, ref, str(k), "paragraph", "1", para])
        bid = str(int(bid) + 1)
    print(ref, "fulltext", len(text), "chars,", len(paras), "blocks")
c.close()
print("b096 done")