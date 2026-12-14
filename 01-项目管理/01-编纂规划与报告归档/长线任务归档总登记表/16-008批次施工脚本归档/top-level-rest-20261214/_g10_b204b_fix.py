# -*- coding: utf-8 -*-
"""008-10 g10-b204 修复：V14 十六条 H1 替换与候选表补记（tsv／title.ok 已由前脚本改好）。"""
import csv
import glob
import os

ROOT = r"D:\librebsd"
CAND_DIR = ROOT + r"\05-卷册大纲\映射\title-design\title_candidate"
NOTE = "ykla 2026-12-13 令：J1 过短全部重拟（新长度口径）"

M = {
    "V14.1.2.1": "2.9BSD 于 1983 年定版的时点",
    "V14.1.3.4": "2.9.1BSD 修订版的发行间隔",
    "V14.1.4.5": "两位维护者的分工与运作",
    "V14.1.5.1": "2.10BSD 于 1987 年定版的节点",
    "V14.1.6.1": "2.10.1BSD 末版的修订节点",
    "V14.1.6.2": "末版修订的维护性质",
    "V14.1.9.1": "2.11BSD 于 1992 年发行的定位",
    "V14.1.9.3": "末版功能的守成与取舍",
    "V14.3.7.1": "Net/1 在发行序列上的邻接点",
    "V14.3.9.2": "1989 节点年的断代意义",
    "V14.4.3.2": "OSI 回应所涉的标准面",
    "V14.4.3.3": "NFS 并入的致谢与出处",
    "V14.4.3.4": "POSIX 设施转化的程度",
    "V14.4.4.2": "Tahoe 遗产在后续版的承接",
    "V14.4.4.3": "Reno 过渡发行的机制",
    "V14.5.7.2": "Reno 溯源的占比证据",
}
OLD = {
    "V14.1.2.1": "2.9BSD 的 1983 定版时点",
    "V14.1.3.4": "2.9.1BSD 的修订间隔",
    "V14.1.4.5": "两人分工与运作",
    "V14.1.5.1": "2.10BSD 的 1987 定版",
    "V14.1.6.1": "2.10.1BSD 的修订节点",
    "V14.1.6.2": "修订的维护性质",
    "V14.1.9.1": "2.11BSD 的 1992 发行",
    "V14.1.9.3": "末版的功能守成",
    "V14.3.7.1": "序列上的邻接点",
    "V14.3.9.2": "1989 节点年的断代义",
    "V14.4.3.2": "OSI 回应的标准面",
    "V14.4.3.3": "NFS 并入的致谢证",
    "V14.4.3.4": "POSIX 转化的程度",
    "V14.4.4.2": "Tahoe 遗产的承接",
    "V14.4.4.3": "Reno 过渡的机制",
    "V14.5.7.2": "Reno 溯源的占比证",
}

for sid, new in M.items():
    old = OLD[sid]
    fn = new.replace("/", "-").replace(":", "-")
    new_hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + "\\**\\" + "*-" + fn + ".md", recursive=True)
    old_hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + "\\**\\" + "*-" + old + ".md", recursive=True)
    if not new_hits:
        assert len(old_hits) == 1, (sid, old_hits)
        src = old_hits[0]
        dst = src[: -len(old) - 3] + fn + ".md"
        assert not os.path.exists(dst)
        os.rename(src, dst)
        p = dst
    else:
        assert len(new_hits) == 1, (sid, new_hits)
        p = new_hits[0]
    with open(p, encoding="utf-8", newline="") as f:
        tree = f.read()
    if old in tree:
        tree = tree.replace(old, new, 1)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(tree)

cand_hit = 0
for sid, new in M.items():
    ch = sid.split(".")[1]
    cp = f"{CAND_DIR}\\V14-ch{ch}.tsv"
    if not os.path.exists(cp):
        continue
    rows = list(csv.DictReader(open(cp, encoding="utf-8", newline=""), delimiter="\t"))
    fieldnames = list(rows[0].keys())
    for r in rows:
        if r["subsection_id"] == sid and r["selected"] == "1":
            r["selected"] = "0"
    nos = [int(r["candidate_no"]) for r in rows if r["subsection_id"] == sid]
    uids = [r["target_uid"] for r in rows if r["subsection_id"] == sid]
    if not uids:
        continue
    rows.append(dict(target_uid=uids[0], subsection_id=sid, candidate_no=str(max(nos) + 1), title=new,
                     T="5", C="5", S="5", D="5", R="4", total="24", selected="1",
                     reason=NOTE, batch="ykla-20261213"))
    with open(cp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    cand_hit += 1
print("h1 ok, candidates", cand_hit)
