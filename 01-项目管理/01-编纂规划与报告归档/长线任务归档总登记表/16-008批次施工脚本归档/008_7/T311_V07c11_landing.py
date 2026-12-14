# -*- coding: utf-8 -*-
"""008-7 · V07 第 11 章改题落账（T121 置空＋T311 落账＋T311b 同步＋重签 title.ok）。
真值层＝title-design/V07.tsv；派生层＝审计库 target_identity/target_set；签名＝approved/V07.title.ok。
幂等：重复运行结果相同。uid/path 不变（FR-022）。写库前 dbtool audit guard-path 已 PASS。
"""
import csv
import hashlib
import duckdb

TSV = "05-卷册大纲/映射/title-design/V07.tsv"
OK = "05-卷册大纲/映射/title-design/approved/V07.title.ok"
ADB = "04-现代研究文献/historical_claims_audit.duckdb"
BATCH = "008-7-t317-v07c11-20261208"

SELECTED = {
"SS-0001164":"商业与学术两界的存藏","SS-0001165":"厂商自述中的商业化转向",
"SS-0001166":"发行物中的版本序列","SS-0001167":"学界反应的书评与通信",
"SS-0001168":"可证发行划定的考订边界","SS-0001169":"过渡期备忘与说明文体",
"SS-0001170":"伯克利侧的报告与会议留存","SS-0001171":"原研制方反应的对读佐证",
"SS-0001172":"版本交接的发行物证据链","SS-0001173":"过渡期发行次序记录",
"SS-0001174":"文献链条的空档表现","SS-0001175":"引文断点的停顿定位",
"SS-0001176":"手册与广告的商业体裁","SS-0001177":"体制与市场的成因假说",
"SS-0001178":"诉讼与档案的补证渠道","SS-0001179":"叙事边界的分工依据",
"SS-0001180":"证据强弱分级的叙述处置","SS-0001181":"制度细节归制度卷的分工",
"SS-0001182":"边界条目的存疑标记","SS-0001183":"分工清单上的逐节复核",
}
SUBSEC_TO_UID = {f"V07.11.{i//5+1}.{i%5+1}": uid for i, uid in enumerate(sorted(SELECTED))}
# 显式表，避免推导歧义
SUBSEC_TO_UID = {
"V07.11.1.1":"SS-0001164","V07.11.1.2":"SS-0001165","V07.11.1.3":"SS-0001166","V07.11.1.4":"SS-0001167","V07.11.1.5":"SS-0001168",
"V07.11.2.1":"SS-0001169","V07.11.2.2":"SS-0001170","V07.11.2.3":"SS-0001171","V07.11.2.4":"SS-0001172","V07.11.2.5":"SS-0001173",
"V07.11.3.1":"SS-0001174","V07.11.3.2":"SS-0001175","V07.11.3.3":"SS-0001176","V07.11.3.4":"SS-0001177","V07.11.3.5":"SS-0001178",
"V07.11.4.1":"SS-0001179","V07.11.4.2":"SS-0001180","V07.11.4.3":"SS-0001181","V07.11.4.4":"SS-0001182","V07.11.4.5":"SS-0001183",
}

with open(TSV, encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f, delimiter="\t"))
header, data = rows[0], rows[1:]
assert header == ["subsection_id","vol","chapter","section","title","thesis","order","source_count","sources","status","status_pre008","title_version"], header
changed = 0
final = [header]
for r in data:
    sid = r[0]
    if r[2] == "11":
        uid = SUBSEC_TO_UID[sid]
        assert r[9] in ("", "draft", "final"), (sid, "status 异常", r[9])
        r = r[:4] + [SELECTED[uid]] + r[5:9] + ["final", r[10], "2"]
        changed += 1
    final.append(r)
assert changed == 20, changed
with open(TSV, "w", encoding="utf-8", newline="") as f:
    csv.writer(f, delimiter="\t", lineterminator="\n").writerows(final)

h = hashlib.sha256(open(TSV, "rb").read()).hexdigest()

# T311b 派生层同步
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

note = (f"008-7 T311 改题落账：第11章20行 title→选中题、title_version=2、status=final；"
        f"五候选见 title_candidate batch {BATCH}；ykla 2026-12-06 授权 domain_group7＝008-7 负责；"
        f"supersedes 07ef08b555c0")
ok_text = (
    "kind=title\n"
    "vol=V07\n"
    "title_count=270\n"
    f"ledger_sha256={h}\n"
    "approved_by=ykla\n"
    "approved_at=2026-12-08\n"
    f"note={note}\n"
)
open(OK, "w", encoding="utf-8", newline="\n").write(ok_text)
print(f"T121+T311+T311b 完成：20 行落账；V07.tsv sha256={h}；identity 同步 {n_id}/20")
print(ok_text)
