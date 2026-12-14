# -*- coding: utf-8 -*-
"""008-10：V14 skeleton 与 ref1575 claim 的二元组相似度分诊（临时，不入库）。"""
import glob
import re
import time

import duckdb

ROOT = r"D:\librebsd"
CLAIM_DB = ROOT + r"\04-现代研究文献\historical_claims.duckdb"

STOP = set("的了是在与和及或其以为由对于从把被将不也而此这那个各一二三四五六七八九十")


def bigrams(s):
    s = re.sub(r"[^\u4e00-\u9fff]", "", s)
    return {s[i:i + 2] for i in range(len(s) - 1)} - {b for b in (s[i:i + 2] for i in range(len(s) - 1)) if b in STOP or any(ch in STOP for ch in b)}


last = None
for attempt in range(30):
    try:
        con = duckdb.connect(CLAIM_DB, read_only=True)
        rows = con.execute("""
            SELECT c.claim_id, c.claim_text FROM claim c
            JOIN claim_evidence ce ON ce.claim_id=c.claim_id
            JOIN evidence e ON e.evidence_id=ce.evidence_id
            WHERE e.source_id='SRC-ref:1575' AND c.status='supported'
        """).fetchall()
        con.close()
        break
    except Exception as exc:  # 库锁等他线释放
        last = exc
        time.sleep(10)
else:
    raise SystemExit(f"claim 库持续不可读：{last}")

claims = [(cid, bg) for cid, txt in rows for bg in [bigrams(txt or "")] if bg]

subs = []
for p in glob.glob(ROOT + r"\05-卷册大纲\第14卷*\**\*.md", recursive=True):
    t = open(p, encoding="utf-8").read()
    if not t.startswith("---"):
        continue
    fm = t.split("---")[1]
    if "status: skeleton" not in fm:
        continue
    h1 = re.search(r"^# (.+)$", t, re.M)
    th = re.search(r"thesis: (.+)", fm)
    text = (h1.group(1) if h1 else "") + " " + (th.group(1) if th else "")
    subs.append((p.split("\\")[-1][:-3], bigrams(text)))

out = []
for name, bg in subs:
    scored = sorted(((len(bg & cbg) / max(1, len(bg | cbg)), cid) for cid, cbg in claims), reverse=True)
    top = scored[:2]
    out.append((top[0][0], name, top))
out.sort(reverse=True)
for score, name, top in out[:40]:
    print(f"{score:.2f} {name} <- " + " / ".join(f"{cid}:{s:.2f}" for s, cid in top))
print("skeleton", len(subs), "claims", len(claims))
