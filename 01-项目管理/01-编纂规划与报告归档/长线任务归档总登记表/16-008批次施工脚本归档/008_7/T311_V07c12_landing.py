# -*- coding: utf-8 -*-
"""008-7 · V07 第 12 章改题落账（T121 置空＋T311 落账＋T311b 同步＋重签 title.ok）。
真值层＝title-design/V07.tsv；派生层＝审计库 target_identity/target_set；签名＝approved/V07.title.ok。
幂等：重复运行结果相同。uid/path 不变（FR-022）。
"""
import csv
import hashlib
import duckdb

TSV = "05-卷册大纲/映射/title-design/V07.tsv"
OK = "05-卷册大纲/映射/title-design/approved/V07.title.ok"
ADB = "04-现代研究文献/historical_claims_audit.duckdb"
BATCH = "008-7-t317-v07c12-20261212"

SELECTED = {
"SS-0001184":"复原工程的记述底本","SS-0001185":"源码重建的笔记与录音",
"SS-0001186":"复原成果的版本著录","SS-0001187":"复原件与磁带档案对校",
"SS-0001188":"复原缺件与歧异的登记","SS-0001189":"数字方法引入的文献脉络",
"SS-0001190":"文本挖掘的语料边界","SS-0001191":"计量结论的解读尺度",
"SS-0001192":"工具链的版本留痕","SS-0001193":"方法文献的著录格式",
"SS-0001194":"软件史转向的纲领文本","SS-0001195":"基础设施史的取材路径",
"SS-0001196":"平台史的比较坐标","SS-0001197":"转向对本书的取裁",
"SS-0001198":"转向面的主题书目","SS-0001199":"数字化项目的机构分布",
"SS-0001200":"影像与全文的两级结构","SS-0001201":"存档格式与校验",
"SS-0001202":"访问渠道的平台更替","SS-0001203":"数字化面的元数据规范",
}
SUBSEC_TO_UID = {
"V07.12.1.1":"SS-0001184","V07.12.1.2":"SS-0001185","V07.12.1.3":"SS-0001186","V07.12.1.4":"SS-0001187","V07.12.1.5":"SS-0001188",
"V07.12.2.1":"SS-0001189","V07.12.2.2":"SS-0001190","V07.12.2.3":"SS-0001191","V07.12.2.4":"SS-0001192","V07.12.2.5":"SS-0001193",
"V07.12.3.1":"SS-0001194","V07.12.3.2":"SS-0001195","V07.12.3.3":"SS-0001196","V07.12.3.4":"SS-0001197","V07.12.3.5":"SS-0001198",
"V07.12.4.1":"SS-0001199","V07.12.4.2":"SS-0001200","V07.12.4.3":"SS-0001201","V07.12.4.4":"SS-0001202","V07.12.4.5":"SS-0001203",
}

with open(TSV, encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f, delimiter="\t"))
header, data = rows[0], rows[1:]
assert header == ["subsection_id","vol","chapter","section","title","thesis","order","source_count","sources","status","status_pre008","title_version"], header
changed = 0
final = [header]
for r in data:
    sid = r[0]
    if r[2] == "12":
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

note = (f"008-7 T311 改题落账：第12章20行 title→选中题、title_version=2、status=final；"
        f"五候选见 title_candidate batch {BATCH}；ykla 2026-12-06 授权 domain_group7＝008-7 负责")
ok_text = (
    "kind=title\n"
    "vol=V07\n"
    "title_count=270\n"
    f"ledger_sha256={h}\n"
    "approved_by=ykla\n"
    "approved_at=2026-12-12\n"
    f"note={note}\n"
)
open(OK, "w", encoding="utf-8", newline="\n").write(ok_text)
print(f"T121+T311+T311b 完成：20 行落账；V07.tsv sha256={h}；identity 同步 {n_id}/20")
print(ok_text)