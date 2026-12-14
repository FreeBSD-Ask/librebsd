"""008-11 T121＋T311：V05 第 1-2 章 115 题落账并重签 title.ok／approvals。"""

import hashlib
from pathlib import Path

ROOT = Path(r"D:\librebsd")
TD = ROOT / "05-卷册大纲/映射/title-design"
tsv = TD / "V05.tsv"
cand = TD / "title_candidate/V05-ch1.tsv"
ok = TD / "approved/V05.title.ok"
approvals = TD / "approvals.tsv"

sel = {}
for line in cand.read_text(encoding="utf-8").splitlines()[1:]:
    f = line.split("\t")
    if len(f) >= 12 and f[10] == "1" and f[1].startswith(("V05.1.", "V05.2.")):
        sel[f[1]] = f[3]

lines = tsv.read_text(encoding="utf-8").splitlines()
hdr = lines[0].split("\t")
assert "status_pre008" not in hdr, "already has status_pre008"
out = ["\t".join(hdr + ["status_pre008"])]
landed = 0
for line in lines[1:]:
    f = line.split("\t")
    f.append(f[-1])  # status_pre008 = 原 status（整卷）
    if f[0] in sel:
        f[4] = sel[f[0]]
        f[9] = "final"
        landed += 1
    out.append("\t".join(f))
assert landed == 115, f"landed {landed} != 115"
data = "\n".join(out) + "\n"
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
    "008-11 T311 第1-2章 115 题落账（五候选全量；第1章 85＋第2章 30；"
    "终检含的 46.7%、8-12 字 45.9%；supersedes be3a26c29ae1）；"
    "台账任何增删改题即失效重批"
)
approvals.write_text(prev + "\n" + new_row + "\n", encoding="utf-8", newline="\n")
print("landed", landed, "sha", sha)
