"""【敏感写·已授权 A】导入 16 个 md 文件到 references_fulltext.fulltext。
仅 md（非 pdf）；id=reference_id（同既有约定）；幂等：先 DELETE 本批 reference_id 再插。
写前/写后须 guard。"""
import json
import os
import datetime

import duckdb

REF_DB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
gap = json.load(open("script/_008_g5/_gap_ref_pks.json"))
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

con = duckdb.connect(REF_DB)
have = {r[0] for r in con.execute("SELECT DISTINCT reference_id FROM fulltext").fetchall()}

rows = []
for p in gap:
    sid = str(p)
    info = con.execute(
        "SELECT format, file_path FROM reference WHERE id=?", [sid]
    ).fetchone()
    if not info:
        continue
    fmt, fp = info[0], info[1]
    if not fp or not os.path.exists(fp):
        continue
    if fmt == "pdf" or fp.lower().endswith(".pdf"):
        continue  # 2 条 pdf 需 OCR，本轮不导
    txt = open(fp, encoding="utf-8").read()
    if sid in have:
        continue  # 已存在，不重复
    body = txt.strip()
    le = "crlf" if "\r\n" in txt else "lf"
    rows.append((sid, sid, body, str(len(body)), "markdown-direct", now,
                 "", "imported by 008-5 T303 supplement", "utf-8", le))

print("待插:", len(rows))
con.execute("DELETE FROM fulltext WHERE reference_id IN (%s)" % ",".join("?" for _ in rows),
            [r[0] for r in rows])
con.executemany(
    "INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at,"
    "page_markers,extraction_notes,encoding,line_ending) VALUES (?,?,?,?,?,?,?,?,?,?)",
    rows)
n = con.execute(
    "SELECT count(*) FROM fulltext WHERE reference_id IN (%s)" % ",".join("?" for _ in rows),
    [r[0] for r in rows]).fetchone()[0]
tot = con.execute("SELECT count(*) FROM fulltext").fetchone()[0]
print("fulltext 现有该批 reference_id 行:", n, "| fulltext 总行:", tot)
con.close()