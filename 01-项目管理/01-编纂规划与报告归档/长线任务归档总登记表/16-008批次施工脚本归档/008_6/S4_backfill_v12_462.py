# -*- coding: utf-8 -*-
"""008-6 · g6-b006 S4（V12 4.6.2 填充回填）。

1. 纠正 EV-SUP-005560 event_date（conf.c 版本行 1/5/80）。
2. fill_link 三行（CL-RM-499587/499588/499589 → SS-0002343，block_no 1/2/3）。
3. exceptions/V12.tsv：V12.4.6.2 open → supplemented（doc_mine／ref:11236）。
4. supplement/V12.tsv：追加三行。
"""
import io
import duckdb

HC = "04-现代研究文献/historical_claims.duckdb"
HA = "04-现代研究文献/historical_claims_audit.duckdb"
EXC = "05-卷册大纲/映射/design/exceptions/V12.tsv"
SUP = "05-卷册大纲/映射/design/supplement/V12.tsv"
TARGET = "SS-0002343"
BATCH = "008-6-g6-b006-v12c462-20261208"
STAMP = "2026-12-08T00:00:00"
CLAIMS = ["CL-RM-499587", "CL-RM-499588", "CL-RM-499589"]

# --- 1. event_date 纠正 ---
hc = duckdb.connect(HC)
hc.execute("UPDATE evidence SET event_date='1980-01-05', updated_at='2026-12-08 10:30:00' WHERE evidence_id='EV-SUP-005560'")
assert hc.execute("SELECT event_date FROM evidence WHERE evidence_id='EV-SUP-005560'").fetchone()[0] == "1980-01-05"

# --- 2. fill_link ---
ha = duckdb.connect(HA)
for cid in CLAIMS:
    n = ha.execute("SELECT count(*) FROM fill_link WHERE claim_id=?", [cid]).fetchone()[0]
    assert n == 0, (cid, n)
exists = ha.execute("SELECT count(*) FROM fill_link WHERE target_uid=? AND block_no IN (1,2,3)", [TARGET]).fetchone()[0]
assert exists == 0, ("target 已有同 block_no", exists)
for i, cid in enumerate(CLAIMS, start=1):
    ha.execute("""INSERT INTO fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
      VALUES (?,?,?,?,?,?,?)""",
      [cid, TARGET, i, True, "fill_link_v0_20261207", BATCH, STAMP])
got = ha.execute("SELECT claim_id,target_uid,block_no FROM fill_link WHERE target_uid=? ORDER BY block_no", [TARGET]).fetchall()
assert got == [(c, TARGET, i) for i, c in enumerate(CLAIMS, start=1)], got
print("fill_link:", got)

# --- 3. exceptions/V12.tsv ---
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
text = raw.decode("utf-8")
lines = text.split("\n")
hit = [i for i, ln in enumerate(lines) if ln.startswith("V12.4.6.2\t")]
assert len(hit) == 1, hit
i = hit[0]
cols = lines[i].split("\t")
assert len(cols) == 10, len(cols)
cols[4] = "supplemented"
cols[5] = "doc_mine"
cols[6] = "ref:11236"
cols[7] = "CL-RM-499587"
lines[i] = "\t".join(cols)
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

# --- 4. supplement/V12.tsv ---
stext = open(SUP, "rb").read().decode("utf-8")
if not stext.endswith("\n"):
    stext += "\n"
assert "V12.4.6.2\t" not in stext, "supplement 已有 V12.4.6.2 行"
rows = [
    ["V12.4.6.2", "corpus_gap", "11236", "CL-RM-499587", "web_archive", "primary", "D2",
     "supp-V12-b080", "supplemented", "V12.4.6.2 4.6.2A：DH-11 驱动头注（A）"],
    ["V12.4.6.2", "corpus_gap", "11236", "CL-RM-499588", "web_archive", "primary", "D2",
     "supp-V12-b080", "supplemented", "V12.4.6.2 4.6.2B：块设备开关表（B）"],
    ["V12.4.6.2", "corpus_gap", "11236", "CL-RM-499589", "web_archive", "primary", "D2",
     "supp-V12-b080", "supplemented", "V12.4.6.2 4.6.2C：字符设备开关表（C）"],
]
stext += "".join("\t".join(r) + "\n" for r in rows)
open(SUP, "w", encoding="utf-8", newline="\n").write(stext)

# --- 复核 ---
chk = [ln for ln in open(EXC, encoding="utf-8", newline="").read().split("\n") if ln.startswith("V12.4.6.2\t")]
print("exceptions:", chk)
sup = [ln for ln in open(SUP, encoding="utf-8", newline="").read().split("\n") if ln.startswith("V12.4.6.2\t")]
print("supplement 行数:", len(sup))
for ln in sup:
    print(" ", ln)
hc.close(); ha.close()
print("S4 完成")