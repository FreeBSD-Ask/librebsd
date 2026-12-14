"""T303 补源只读预览：对 18 个缺全文 reference 文件提取正文，算 char_count，
展示"若导入 fulltext 将写入的行"，供授权后一键 apply。**只读、不写库。**"""
import json
import os

import duckdb

REF_DB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"

gap = json.load(open("script/_008_g5/_gap_ref_pks.json"))
con = duckdb.connect(REF_DB, read_only=True)
rows = con.execute(
    "SELECT id, format, file_path, title, ocr_status FROM reference WHERE id IN (%s)"
    % ",".join("'%s'" % p for p in gap)
).fetchall()
# 已 existing fulltext 的 reference_id
have = {r[0] for r in con.execute("SELECT DISTINCT reference_id FROM fulltext").fetchall()}
con.close()

out = []
for rid, fmt, fp, title, ocr in rows:
    if not fp or not os.path.exists(fp):
        out.append((rid, fmt, "NO_FILE", "", "", title or ""))
        continue
    if fmt == "pdf" or fp.lower().endswith(".pdf"):
        out.append((rid, fmt, "NEEDS_OCR", "0", "pdf", (title or "")[:40]))
        continue
    try:
        txt = open(fp, encoding="utf-8").read()
    except Exception as e:
        out.append((rid, fmt, "READ_ERR:%s" % type(e).__name__, "0", "", (title or "")[:40]))
        continue
    body = txt.strip()
    action = "SKIP_EXISTS" if str(rid) in have else "WOULD_IMPORT"
    out.append((rid, fmt, action, str(len(body)), "markdown-text", (title or "")[:40]))

print("%-6s %-4s %-16s %-8s %-6s %s" % ("id", "fmt", "action", "chars", "head", "title"))
cnt = {"WOULD_IMPORT": 0, "SKIP_EXISTS": 0, "NEEDS_OCR": 0, "NO_FILE": 0, "OTHER": 0}
for r in out:
    act = r[2] if r[2] in cnt else "OTHER"
    cnt[act] += 1
    print("%-6s %-4s %-16s %-8s %-6s %s" % (r[0], r[1], r[2][:16], r[3], r[4], r[5]))
print("---", cnt, "合计", len(out))
with open("script/_008_g5/fulltext_import_preview.tsv", "w", encoding="utf-8", newline="\n") as fh:
    fh.write("reference_id\tformat\taction\tchar_count\textraction_method\ttitle\n")
    for r in out:
        fh.write("\t".join(str(x) for x in r) + "\n")