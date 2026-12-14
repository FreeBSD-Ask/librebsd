# -*- coding: utf-8 -*-
"""008-7 · V07 第 13 章改题落账（T121 置空＋T311 落账＋T311b 同步＋重签 title.ok）。
真值层＝title-design/V07.tsv；派生层＝审计库 target_identity/target_set；签名＝approved/V07.title.ok。
幂等：重复运行结果相同。uid/path 不变（FR-022）。
"""
import csv
import hashlib
import duckdb

TSV = "05-卷册大纲/映射/title-design/V07.tsv"
OK = "05-卷册大纲/映射/title-design/approved/V07.title.ok"
ADB = "04-现代研究文献/historical_claims_audit.duckdb"
BATCH = "008-7-t317-v07c13-20261209"

SELECTED = {
"SS-0001204":"两系自述构成的文献基础","SS-0001205":"设计目标的逐项对照",
"SS-0001206":"结局叙述的立场差异","SS-0001207":"双方回忆的交叉互证",
"SS-0001208":"证据与口径下的裁断准则","SS-0001209":"同期系统的文献名册",
"SS-0001210":"手册取证的对照步骤","SS-0001211":"商业评说的口径分歧",
"SS-0001212":"比较框架的适用疆界","SS-0001213":"来源分级的证据使用",
"SS-0001214":"引入方法的文献线索","SS-0001215":"功能与年代的可比判准",
"SS-0001216":"单位与口径的先行选定","SS-0001217":"反例的分级处置",
"SS-0001218":"方法局限的自反披露","SS-0001219":"边界判定的证据基础",
"SS-0001220":"异系材料的论题取舍","SS-0001221":"他系材料的引用层级",
"SS-0001222":"争议条目的登记备裁","SS-0001223":"边界清单的逐节核查",
}
SUBSEC_TO_UID = {
"V07.13.1.1":"SS-0001204","V07.13.1.2":"SS-0001205","V07.13.1.3":"SS-0001206","V07.13.1.4":"SS-0001207","V07.13.1.5":"SS-0001208",
"V07.13.2.1":"SS-0001209","V07.13.2.2":"SS-0001210","V07.13.2.3":"SS-0001211","V07.13.2.4":"SS-0001212","V07.13.2.5":"SS-0001213",
"V07.13.3.1":"SS-0001214","V07.13.3.2":"SS-0001215","V07.13.3.3":"SS-0001216","V07.13.3.4":"SS-0001217","V07.13.3.5":"SS-0001218",
"V07.13.4.1":"SS-0001219","V07.13.4.2":"SS-0001220","V07.13.4.3":"SS-0001221","V07.13.4.4":"SS-0001222","V07.13.4.5":"SS-0001223",
}

with open(TSV, encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f, delimiter="\t"))
header, data = rows[0], rows[1:]
assert header == ["subsection_id","vol","chapter","section","title","thesis","order","source_count","sources","status","status_pre008","title_version"], header
changed = 0
final = [header]
for r in data:
    sid = r[0]
    if r[2] == "13":
        uid = SUBSEC_TO_UID[sid]
        assert r[9] in ("", "draft", "final"), (sid, "status 异常", r[9])
        r = r[:4] + [SELECTED[uid]] + r[5:9] + ["final", r[10], "2"]
        changed += 1
    final.append(r)
assert changed == 20, changed
with open(TSV, "w", encoding="utf-8", newline="") as f:
    csv.writer(f, delimiter="\t", lineterminator="\n").writerows(final)

h = hashlib.sha256(open(TSV, "rb").read()).hexdigest()

con = duckdb.connect(ADB)
con.begin()
try:
    for uid, title in SELECTED.items():
        con.execute("UPDATE target_identity SET title=?, title_version=2, updated_at=now() WHERE target_uid=?", [title, uid])
        con.execute("UPDATE target_set SET title=? WHERE target_uid=?", [title, uid])
    con.commit()
except Exception:
    con.rollback()
    raise
n_id = con.execute("SELECT count(*) FROM target_identity WHERE title_version=2 AND target_uid IN (SELECT unnest(?))", [list(SELECTED)]).fetchone()[0]
con.close()

note = (f"008-7 T311 改题落账：第13章20行 title→选中题、title_version=2、status=final；"
        f"五候选见 title_candidate batch {BATCH}；ykla 2026-12-06 授权 domain_group7＝008-7 负责；"
        f"supersedes 67fb89ab")
ok_text = (
    "kind=title\n"
    "vol=V07\n"
    "title_count=270\n"
    f"ledger_sha256={h}\n"
    "approved_by=ykla\n"
    "approved_at=2026-12-10\n"
    f"note={note}\n"
)
open(OK, "w", encoding="utf-8", newline="\n").write(ok_text)
print(f"T121+T311+T311b 完成：20 行落账；V07.tsv sha256={h}；identity 同步 {n_id}/20")
print(ok_text)
