# -*- coding: utf-8 -*-
"""008-6 · T311 改题落账：V17 第 4 章 12 行 title→选中题、加 title_version 列(=2)、status→draft。
真值层＝title-design/V17.tsv；派生层 target_identity/target_set 由 T311b 同步。
旧题留史：git diff + title_candidate（候选1—4含旧题）+ approvals note。
"""
import csv, hashlib

TSV = "05-卷册大纲/映射/title-design/V17.tsv"
OK  = "05-卷册大纲/映射/title-design/approved/V17.title.ok"

# uid → 选中题（与 T317 title_candidate selected 一致）
SELECTED = {
"SS-0003368":"学位与修业年限","SS-0003369":"赫尔辛基大学计算机教学","SS-0003370":"教学机型的平台更替",
"SS-0003371":"学生资助与购机条件","SS-0003372":"学程错位与工程窗口","SS-0003373":"校方资料中的学制记载",
"SS-0003374":"早年、家世与求学起点","SS-0003375":"从医学到计算机","SS-0003376":"首门系统课程",
"SS-0003377":"购机与工程起跑","SS-0003378":"家庭与母语环境","SS-0003379":"行迹材料的交叉核验",
}
SUBSEC_TO_UID = {
"V17.4.1.1":"SS-0003368","V17.4.1.2":"SS-0003369","V17.4.1.3":"SS-0003370","V17.4.1.4":"SS-0003371",
"V17.4.1.5":"SS-0003372","V17.4.1.6":"SS-0003373","V17.4.2.1":"SS-0003374","V17.4.2.2":"SS-0003375",
"V17.4.2.3":"SS-0003376","V17.4.2.4":"SS-0003377","V17.4.2.5":"SS-0003378","V17.4.2.6":"SS-0003379",
}

with open(TSV, encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f, delimiter="\t"))
header, data = rows[0], rows[1:]
assert header == ["subsection_id","vol","chapter","section","title","thesis","order","source_count","sources","status","status_pre008"], header

new_header = header + ["title_version"]
final = [new_header]
changed = 0
for r in data:
    sid = r[0]
    if sid in SUBSEC_TO_UID:
        uid = SUBSEC_TO_UID[sid]
        assert r[9] == "", (sid, "status 应为空（T121 置空）", r[9])  # 确认待改
        r = r[:4] + [SELECTED[uid]] + r[5:9] + ["draft", r[10], "2"]  # title→选中, status→draft, +title_version=2
        changed += 1
    else:
        r = r[:10] + [r[10], "1"]  # 其余行 title_version=1
    final.append(r)

assert changed == 12, changed
with open(TSV, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerows(final)

h = hashlib.sha256(open(TSV,"rb").read()).hexdigest()
print(f"T311 落账 {changed} 行；V17.tsv 新 sha256={h}")
with open(OK, encoding="utf-8", newline="") as f:
    ok = f.read()
print("=== 现 V17.title.ok ===\n"+ok)
