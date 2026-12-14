"""V13 ch1 候选表订正：补 1.1.4 第 5 候选、顺排 target_uid、37 处旧题同形改写。"""

import csv
import io

P = r"05-卷册大纲/映射/title-design/title_candidate/V13-ch1.tsv"
with open(P, encoding="utf-8", newline="") as fh:
    rows = list(csv.DictReader(fh, delimiter="\t"))
fields = list(rows[0].keys())

# 1) 补 V13.1.1.4 第 5 候选（总分 20，低于选中 23）
add_at = max(i for i, r in enumerate(rows) if r["subsection_id"] == "V13.1.1.4")
rows.insert(add_at + 1, {
    "target_uid": "", "subsection_id": "V13.1.1.4", "candidate_no": "5",
    "title": "资助条件与发布形态", "T": "5", "C": "4", "S": "4", "D": "4", "R": "3",
    "total": "20", "selected": "0", "reason": "条件视角，资助未显",
    "batch": "R21b0085V13C1"})

# 2) 旧题同形改写（subsection_id, candidate_no）-> 新题
FIX = {
    ("V13.1.1.3", "4"): "4BSD 基线的功能承接",
    ("V13.1.1.4", "1"): "DARPA 资助的发布取向",
    ("V13.1.2.6", "1"): "特性清单的逐项核记",
    ("V13.1.3.1", "1"): "基准口径下的内核调优",
    ("V13.1.3.2", "1"): "VMS 对标的性能目标",
    ("V13.1.3.3", "1"): "调优成果的版本落点",
    ("V13.1.3.6", "1"): "调优经验的方法意涵",
    ("V13.1.4.4", "1"): "机型条件的性能差异",
    ("V13.1.4.5", "1"): "基准报告的来源评级",
    ("V13.1.4.6", "1"): "调优说法的史实校正",
    ("V13.1.5.4", "1"): "命名改定的当事人证言",
    ("V13.1.5.6", "1"): "命名事件的跨界流传",
    ("V13.1.6.1", "1"): "BBN 测试带的交付凭据",
    ("V13.1.6.4", "1"): "MTP 邮件过渡的文献定位",
    ("V13.1.6.6", "1"): "测试带存世的档案清点",
    ("V13.1.7.1", "1"): "curses 屏幕库的环境角色",
    ("V13.1.7.3", "1"): "终端适配的环境获得",
    ("V13.1.7.4", "1"): "环境工具的成套供给",
    ("V13.1.7.5", "1"): "屏幕库与编辑器的耦合",
    ("V13.1.8.1", "1"): "N00039 合同的资助节律",
    ("V13.1.8.2", "1"): "订单 4031 的立项经过",
    ("V13.1.8.3", "1"): "CSRG 项目的组队格局",
    ("V13.1.8.4", "1"): "资助延续的版本节拍",
    ("V13.1.8.5", "1"): "项目组织的当事人忆述",
    ("V13.1.8.6", "1"): "合同文书的时点刻度",
    ("V13.1.9.1", "1"): "大学站点的采用分布",
    ("V13.1.9.2", "1"): "用户共同体的传播网络",
    ("V13.1.9.4", "1"): "传播规模的旁证推定",
    ("V13.1.9.5", "1"): "科研机构的采用需求",
    ("V13.1.9.6", "1"): "共同体叙述的史料边界",
    ("V13.1.10.1", "1"): "4.1a 的网络试验职能",
    ("V13.1.10.2", "1"): "4.1b 的文件系统试作",
    ("V13.1.10.4", "1"): "中间版本的交付次序",
    ("V13.1.10.6", "1"): "分流去向的版本追迹",
    ("V13.1.11.2", "1"): "System III 的同期坐标",
    ("V13.1.11.4", "1"): "比较项的取舍准则",
    ("V13.1.11.5", "1"): "竞争叙述的视角对称",
    ("V13.1.11.6", "1"): "比较史的断代节制",
}
hit = 0
for r in rows:
    k = (r["subsection_id"], r["candidate_no"])
    if k in FIX:
        r["title"] = FIX[k]
        hit += 1
assert hit == len(FIX), (hit, len(FIX))

# 3) target_uid 顺排：按文件顺序每 5 行一组，自 SS-0002402 起
seen = []
for r in rows:
    if not seen or seen[-1] != r["subsection_id"]:
        seen.append(r["subsection_id"])
assert len(seen) == 66
for i, r in enumerate(rows):
    r["target_uid"] = "SS-%07d" % (2402 + i // 5)

with open(P, "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print("rows", len(rows), "fixed", hit, "uids 2402-", "SS-%07d" % (2402 + (len(rows) - 1) // 5))
