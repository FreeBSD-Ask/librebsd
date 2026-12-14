"""【敏感写·授权 A】T303 补源：10912（OAC CU-551 Finding Aid）用整页全文替换 Q1—Q5 引文卡。
内容来自 exa 取文忠实落盘 script/_008_g5/fetch/oac.md。read-back 置 raw_source.text_hash。"""
import re
import hashlib
import datetime

import duckdb

REF_DB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
RID = "10912"

body = re.sub(r"\s+", " ", open("script/_008_g5/fetch/oac.md", encoding="utf-8").read()).strip()
rc = duckdb.connect(REF_DB)
rc.execute(
    "UPDATE fulltext SET content=?, char_count=?, extraction_method=?, extracted_at=?, extraction_notes=? WHERE reference_id=?",
    [body, len(body), "008-5-exa-webfetch-20261208", now,
     "008-5 T303 补源：OAC CU-551 Finding Aid 整页替换 Q1-Q5 引文卡（exa 渲染，curl 403/429 墙）", RID])
back = rc.execute("SELECT content FROM fulltext WHERE reference_id=?", [RID]).fetchone()[0]
th = hashlib.sha256(str(back).encode("utf-8")).hexdigest()
cc = duckdb.connect(CLAIM_DB)
cc.execute("UPDATE raw_source SET text_hash=? WHERE source_id=?", [th, "SRC-ref:" + RID])
chk = cc.execute("SELECT text_hash FROM raw_source WHERE source_id=?", ["SRC-ref:" + RID]).fetchone()[0]
print("10912 content_len=%d text_hash_match=%s" % (len(back), chk == th))
rc.close(); cc.close()