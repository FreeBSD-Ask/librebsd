"""T320 链接质量抽检：打印每条链接命中的 ASCII 内容词与 claim 文本片段。"""
import json
import sys
from collections import defaultdict

import duckdb

sys.path.insert(0, "script/008_8")
import pilot_score as ps  # noqa: E402

STOP = {
    "unix", "bsd", "freebsd", "netbsd", "openbsd", "darwin", "linux", "macos",
    "http", "https", "www", "html", "pdf", "data", "code", "note", "notes",
    "source", "batch", "test", "file", "files", "text", "link", "index",
    "epub", "book", "page", "list", "time", "date", "open", "true",
    "false", "null", "with", "from", "that", "this", "have", "were", "was",
    "which", "their", "there", "been", "into", "than", "then", "when", "also",
}


def sig(text):
    return {t for t in ps.extract_terms(text or "") if t.isascii() and len(t) >= 4 and t not in STOP}


gdb = duckdb.connect("04-现代研究文献/historical_claims_audit_g8.duckdb", read_only=True)
ddb = duckdb.connect("04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb", read_only=True)
cdb = duckdb.connect("04-现代研究文献/historical_claims.duckdb", read_only=True)
met = {str(r[0]): (r[1] or "", r[2] or "") for r in ddb.execute(
    "SELECT id, coalesce(doubt_keywords,''), coalesce(doubt_text,'') FROM doubts_to_resolve").fetchall()}
ctxt = {r[0]: (r[1] or "").lower() for r in cdb.execute("SELECT claim_id, claim_text FROM claim").fetchall()}
import re as _re

rows = []
with open("script/008_8/insert_doubt_claim_link_g8.sql", encoding="utf-8") as fh:
    for line in fh:
        m = _re.match(r"SELECT '(\d+)','([^']+)','(\w+)',([\d.]+)", line)
        if m:
            rows.append((m.group(1), m.group(2), m.group(3), float(m.group(4))))
rows.sort(key=lambda r: (r[0], -r[3]))
print("rows", len(rows))
shown = 0
for did, cid, basis, conf in rows:
    if basis == "claim_id":
        print(f"[EXPL] d{did} -> {cid} {conf}")
        continue
    kws, txt = met.get(did, ("", ""))
    try:
        kl = json.loads(kws) if kws.strip().startswith("[") else []
    except Exception:
        kl = []
    kset = sig(" ".join(map(str, kl))) | sig(txt)
    ct = ctxt.get(cid, "")
    hits = sorted(k for k in kset if k in ct)
    if shown < 30:
        print(f"d{did}->{cid} {conf:.2f} hits={hits} claim={ct[:70]}")
        shown += 1
