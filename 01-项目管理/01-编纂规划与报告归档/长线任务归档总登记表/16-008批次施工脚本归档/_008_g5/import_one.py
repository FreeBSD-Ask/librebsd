"""【敏感写·授权 A】T303 补源·参数化单源导入：arg1=reference_id, arg2=本地全文文件。
替换 fulltext 内容（extraction_method=008-5-exa/md-supplement）+ read-back 置 raw_source.text_hash。"""
import re
import sys
import hashlib
import datetime

import duckdb

RID = sys.argv[1]
FP = sys.argv[2]
REF_DB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

body = re.sub(r"\s+", " ", open(FP, encoding="utf-8").read()).strip()
rc = duckdb.connect(REF_DB)
rc.execute(
    "UPDATE fulltext SET content=?, char_count=?, extraction_method=?, extracted_at=?, extraction_notes=? WHERE reference_id=?",
    [body, len(body), "008-5-web-supplement-20261208", now, "008-5 T303 补源：" + FP, RID])
back = rc.execute("SELECT content FROM fulltext WHERE reference_id=?", [RID]).fetchone()[0]
th = hashlib.sha256(str(back).encode("utf-8")).hexdigest()
cc = duckdb.connect(CLAIM_DB)
cc.execute("UPDATE raw_source SET text_hash=? WHERE source_id=?", [th, "SRC-ref:" + RID])
chk = cc.execute("SELECT text_hash FROM raw_source WHERE source_id=?", ["SRC-ref:" + RID]).fetchone()[0]
print("ref %s content_len=%d text_hash_match=%s" % (RID, len(back), chk == th))
rc.close(); cc.close()