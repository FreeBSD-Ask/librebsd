"""只读门：对 6201/2512/11034 清洗后文本，逐条验证其 evidence quote 归一化后是否子串命中。
打印会翻 MATCH 的清单（qnorm in tnorm）。"""
import re
import unicodedata
import html

import duckdb

CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
FILES = {
    "6201": "script/_008_g5/fetch/bsdlite_readme.md",
    "2512": "script/_008_g5/fetch/bindhist.html",
    "11034": "script/_008_g5/fetch/csrg_contrib.html",
}


def clean(p):
    s = open(p, encoding="utf-8", errors="ignore").read()
    s = re.sub(r"(?is)<script.*?</script>|<style.*?</style>", " ", s)
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    s = html.unescape(s)
    return s


def norm(s):
    if s is None:
        return ""
    s = unicodedata.normalize("NFC", str(s))
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s+([.,;:!?])", r"\1", s)
    return s.strip()


con = duckdb.connect(CLAIM_DB, read_only=True)
for rid, fp in FILES.items():
    raw = clean(fp)
    tn = norm(raw)
    evs = con.execute(
        "SELECT evidence_id,quote FROM evidence WHERE source_id=? ORDER BY evidence_id", ["SRC-ref:" + rid]
    ).fetchall()
    print("\n===", rid, "cleaned_len=", len(tn), "evidence=", len(evs))
    for ev, quote in evs:
        qn = norm(quote)
        hit = qn in tn if qn else False
        print("  ", "MATCH✓" if hit else "FAIL ", ev, "|", qn[:70])
        if not hit:
            # 找最长的可定位前缀（诊断）
            for cut in (60, 40, 30):
                if len(qn) > cut and qn[:cut] in tn:
                    print("       前%d字命中，尾部差异"%cut); break
con.close()