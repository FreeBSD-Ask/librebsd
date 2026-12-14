"""【敏感写·授权 A】T303 补源：用抓取页替换 6201/2512/11034 的 fulltext 卡片/桩为真实全文，
并同步 raw_source.text_hash（read-back 后计算，保证 reconcile hash_match 一致）。
- 6201: bsdlite_readme.md（4.4BSD-Lite2 README）
- 2512: isc.org/bindhistory（HTML 清洗）
- 11034: netbsd.org/people/CSRG-contrib.html（HTML 清洗）
幂等：按 reference_id UPDATE。写前/后 guard 已 PASS。"""
import re
import html
import hashlib
import datetime

import duckdb

REF_DB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

SRC = {
    "6201": ("script/_008_g5/fetch/bsdlite_readme.md", "md"),
    "2512": ("script/_008_g5/fetch/bindhist.html", "html"),
    "11034": ("script/_008_g5/fetch/csrg_contrib.html", "html"),
}


def build(fp, kind):
    s = open(fp, encoding="utf-8", errors="ignore").read()
    if kind == "html":
        s = re.sub(r"(?is)<script.*?</script>|<style.*?</style>", " ", s)
        s = re.sub(r"(?s)<[^>]+>", " ", s)
        s = html.unescape(s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


rc = duckdb.connect(REF_DB)
cc = duckdb.connect(CLAIM_DB)
for rid, (fp, kind) in SRC.items():
    body = build(fp, kind)
    rc.execute(
        "UPDATE fulltext SET content=?, char_count=?, extraction_method=?, extracted_at=?, extraction_notes=? WHERE reference_id=?",
        [body, len(body), "008-5-web-supplement-20261208", now,
         "008-5 T303 补源：以抓取全文页替换失败卡片/桩（" + fp + "）", rid])
    back = rc.execute("SELECT content FROM fulltext WHERE reference_id=?", [rid]).fetchone()[0]
    th = sha(str(back))
    cc.execute("UPDATE raw_source SET text_hash=? WHERE source_id=?", [th, "SRC-ref:" + rid])
    chk = cc.execute("SELECT text_hash FROM raw_source WHERE source_id=?", ["SRC-ref:" + rid]).fetchone()[0]
    print("ref %s: content_len=%d text_hash_match=%s" % (rid, len(back), chk == th))
rc.close()
cc.close()
print("done")