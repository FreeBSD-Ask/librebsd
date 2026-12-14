# -*- coding: utf-8 -*-
"""008-7 · T311 改题落账（幂等）：V07 第 10 章 20 行 title→选中题、status=final、title_version=2。
表头已含扩展列时原地更新；否则补列。真值层＝title-design/V07.tsv。
旧题留史：git diff + title_candidate（候选 1—4 含旧题）+ approvals note。
"""
import csv
import hashlib

TSV = "05-卷册大纲/映射/title-design/V07.tsv"
OK  = "05-卷册大纲/映射/title-design/approved/V07.title.ok"

SELECTED = {
"SS-0001144":"争议文献在报刊与邮件的存藏","SS-0001145":"机型与命名公案证据","SS-0001146":"时间线分歧点",
"SS-0001147":"讹变样例复原路径","SS-0001148":"裁断依据与未决之案","SS-0001149":"神话概念用语例",
"SS-0001150":"神话传说可证性标准","SS-0001151":"流行读物叙事结构","SS-0001152":"反思研究：口述与传说的工具",
"SS-0001153":"反思写作立场与对象","SS-0001154":"优先权主张出处","SS-0001155":"证据按一手二手分层",
"SS-0001156":"时间线对勘步骤","SS-0001157":"优先权争议裁断实例与本卷处理","SS-0001158":"裁断与登记并行",
"SS-0001159":"自反主张凭据","SS-0001160":"书写者位置、立场与卷首申明","SS-0001161":"史观映射落点",
"SS-0001162":"实证与自反并存","SS-0001163":"自反声明接受核查",
}
SUBSEC_TO_UID = {
"V07.10.1.1":"SS-0001144","V07.10.1.2":"SS-0001145","V07.10.1.3":"SS-0001146","V07.10.1.4":"SS-0001147","V07.10.1.5":"SS-0001148",
"V07.10.2.1":"SS-0001149","V07.10.2.2":"SS-0001150","V07.10.2.3":"SS-0001151","V07.10.2.4":"SS-0001152","V07.10.2.5":"SS-0001153",
"V07.10.3.1":"SS-0001154","V07.10.3.2":"SS-0001155","V07.10.3.3":"SS-0001156","V07.10.3.4":"SS-0001157","V07.10.3.5":"SS-0001158",
"V07.10.4.1":"SS-0001159","V07.10.4.2":"SS-0001160","V07.10.4.3":"SS-0001161","V07.10.4.4":"SS-0001162","V07.10.4.5":"SS-0001163",
}

with open(TSV, encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f, delimiter="\t"))
header, data = rows[0], rows[1:]

if header == ["subsection_id","vol","chapter","section","title","thesis","order","source_count","sources","status","status_pre008"]:
    header = header + ["title_version"]
    final = [header]
    for r in data:
        sid = r[0]
        if sid in SUBSEC_TO_UID:
            uid = SUBSEC_TO_UID[sid]
            assert r[9] == "", (sid, "status 应为空", r[9])
            r = r[:4] + [SELECTED[uid]] + r[5:9] + ["final", r[10], "2"]
        else:
            r = r[:10] + [r[10], "1"]
        final.append(r)
    changed = sum(1 for r in data if r[0] in SUBSEC_TO_UID)
elif header == ["subsection_id","vol","chapter","section","title","thesis","order","source_count","sources","status","status_pre008","title_version"]:
    final = [header]
    changed = 0
    for r in data:
        sid = r[0]
        if sid in SUBSEC_TO_UID:
            uid = SUBSEC_TO_UID[sid]
            assert r[9] in ("", "draft", "final"), (sid, "status 异常", r[9])
            r = r[:4] + [SELECTED[uid]] + r[5:9] + ["final", r[10], "2"]
            changed += 1
        else:
            r = r[:10] + [r[10], "1"]
        final.append(r)
else:
    raise SystemExit(f"未知表头：{header}")

assert changed == 20, changed
with open(TSV, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerows(final)

h = hashlib.sha256(open(TSV,"rb").read()).hexdigest()
print(f"T311 落账 {changed} 行；V07.tsv 新 sha256={h}")
print(open(OK, encoding="utf-8").read())
