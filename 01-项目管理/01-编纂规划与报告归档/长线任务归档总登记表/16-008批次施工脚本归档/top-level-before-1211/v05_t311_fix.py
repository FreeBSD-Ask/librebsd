"""008-11 第三十九件订正：V05 三题行内换候选并重签 title.ok／approvals。"""

import hashlib
from pathlib import Path

TD = Path(r"D:\librebsd\05-卷册大纲\映射\title-design")
cand = TD / "title_candidate/V05-ch1.tsv"
tsv = TD / "V05.tsv"
ok = TD / "approved/V05.title.ok"
approvals = TD / "approvals.tsv"

# (subsection_id, 原选中号, 新选中号, 新题, 订正理由)
FIX = [
    ("V05.1.6.5", 4, 3, "文档工具链的共同体扩散", "门禁 C8b：尾「路径」×4 超限，换尾「扩散」"),
    ("V05.1.7.2", 1, 2, "语言崇拜与工具忽视：批评要点", "门禁 F2：专名题证据源不足，去专名"),
    ("V05.2.5.4", 1, 2, "共同体通行化：评价尺度", "门禁 B1：「讨论」判动词起首，换名词起首"),
]

lines = cand.read_text(encoding="utf-8").splitlines()
for sid, old_no, new_no, _title, why in FIX:
    for i, line in enumerate(lines[1:], 1):
        f = line.split("\t")
        if f[1] != sid:
            continue
        if f[2] == str(old_no):
            f[10] = "0"
            f[11] += "（门禁订正让位）"
            lines[i] = "\t".join(f)
        elif f[2] == str(new_no):
            f[10] = "1"
            f[11] = why
            lines[i] = "\t".join(f)
cand.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

new_titles = {sid: title for sid, _o, _n, title, _w in FIX}
rows = tsv.read_text(encoding="utf-8").splitlines()
for i, line in enumerate(rows[1:], 1):
    f = line.split("\t")
    if f[0] in new_titles:
        f[4] = new_titles[f[0]]
        rows[i] = "\t".join(f)
data = "\n".join(rows) + "\n"
tsv.write_text(data, encoding="utf-8", newline="\n")
sha = hashlib.sha256(data.encode("utf-8")).hexdigest()

ok.write_text(
    "kind=title\nvol=V05\ntitle_count=160\n"
    f"ledger_sha256={sha}\napproved_by=ykla\napproved_at=2026-12-08\n",
    encoding="utf-8",
    newline="\n",
)
prev = approvals.read_text(encoding="utf-8").rstrip("\n")
new_row = (
    f"title\tV05\t160\t{sha}\tykla\t2026-12-08\t"
    "008-11 第三十九件订正：V05.1.6.5→文档工具链的共同体扩散（C8b 路径×4）、"
    "V05.1.7.2→语言崇拜与工具忽视：批评要点（F2）、V05.2.5.4→共同体通行化：评价尺度（B1）；"
    "supersedes 3a849902ab70；台账任何增删改题即失效重批"
)
approvals.write_text(prev + "\n" + new_row + "\n", encoding="utf-8", newline="\n")
print("fixed 3; sha", sha)
