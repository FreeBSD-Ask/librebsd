"""008-11 T311：V05 3.3-3.4 已批准 10 题落账并重签 title.ok／approvals。"""

import hashlib
from pathlib import Path

TD = Path(r"D:\librebsd\05-卷册大纲\映射\title-design")
cand = TD / "title_candidate/V05-ch1.tsv"
tsv = TD / "V05.tsv"
ok = TD / "approved/V05.title.ok"
approvals = TD / "approvals.tsv"

sel = {}
for line in cand.read_text(encoding="utf-8").splitlines()[1:]:
    f = line.split("\t")
    if len(f) >= 12 and f[10] == "1" and (f[1].startswith("V05.3.3.") or f[1].startswith("V05.3.4.")):
        sel[f[1]] = f[3]

rows = tsv.read_text(encoding="utf-8").splitlines()
n = 0
for i, line in enumerate(rows[1:], 1):
    f = line.split("\t")
    if f[0] in sel:
        assert f[10] != "", f"{f[0]} status_pre008 empty"
        f[4] = sel[f[0]]
        f[9] = "final"
        rows[i] = "\t".join(f)
        n += 1
assert n == 10, f"landed {n} != 10"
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
    "008-11 T311 第3章 3.3-3.4 共 10 题落账（五候选全量；supersedes 14898cb9）；"
    "台账任何增删改题即失效重批"
)
approvals.write_text(prev + "\n" + new_row + "\n", encoding="utf-8", newline="\n")
print("landed", n, "sha", sha)
