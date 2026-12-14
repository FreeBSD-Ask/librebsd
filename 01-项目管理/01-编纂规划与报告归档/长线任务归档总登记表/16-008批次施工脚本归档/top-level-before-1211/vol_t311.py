"""008-11 T311 按卷落账：加 status_pre008（整卷）、按小节前缀落账、重签并以临时索引提交。

用法：python -I script/vol_t311.py <卷号两位数> <候选表名> <前缀逗号表> <应有条数> <approvals 备注> <提交说明>
"""

import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(r"D:\librebsd")
TD = ROOT / "05-卷册大纲/映射/title-design"
REL_APPROVALS = "05-卷册大纲/映射/title-design/approvals.tsv"
vol = sys.argv[1]
cand = TD / "title_candidate" / sys.argv[2]
prefixes = tuple(sys.argv[3].split(","))
expect = int(sys.argv[4])
note = sys.argv[5]
msg = sys.argv[6]
tsv = TD / f"V{vol}.tsv"
ok = TD / f"approved/V{vol}.title.ok"


def git(*args, env=None):
    return subprocess.run(
        ["git", *args], cwd=ROOT, env=env, check=True, capture_output=True, text=True
    ).stdout.strip()


sel = {}
for line in cand.read_text(encoding="utf-8").splitlines()[1:]:
    f = line.split("\t")
    if len(f) >= 12 and f[10] == "1" and f[1].startswith(prefixes):
        sel[f[1]] = f[3]

rows = tsv.read_text(encoding="utf-8").splitlines()
has_pre = "status_pre008" in rows[0].split("\t")
out = [rows[0] if has_pre else rows[0] + "\tstatus_pre008"]
n = 0
for line in rows[1:]:
    f = line.split("\t")
    if not has_pre:
        f.append(f[9])
    if f[0] in sel:
        assert f[10] != "", f"{f[0]} status_pre008 empty"
        f[4] = sel[f[0]]
        f[9] = "final"
        n += 1
    out.append("\t".join(f))
assert n == expect, f"landed {n} != {expect}"
data = "\n".join(out) + "\n"
tsv.write_text(data, encoding="utf-8", newline="\n")
sha = hashlib.sha256(data.encode("utf-8")).hexdigest()

ok.write_text(
    f"kind=title\nvol=V{vol}\ntitle_count={len(out) - 1}\n"
    f"ledger_sha256={sha}\napproved_by=ykla\napproved_at=2026-12-09\n",
    encoding="utf-8",
    newline="\n",
)

head = git("show", f"HEAD:{REL_APPROVALS}")
new_content = (
    head.rstrip("\n")
    + f"\ntitle\tV{vol}\t{len(out) - 1}\t{sha}\tykla\t2026-12-09\t{note}\n"
)
tmp = Path(tempfile.mkdtemp(prefix=f"v{vol}_t311_"))
(tmp / "approvals.tsv").write_text(new_content, encoding="utf-8", newline="\n")
env = dict(os.environ, GIT_INDEX_FILE=str(tmp / "index"))
git("read-tree", "HEAD", env=env)
blob = git("hash-object", "-w", str(tmp / "approvals.tsv"))
git("update-index", "--add", "--cacheinfo", f"100644,{blob},{REL_APPROVALS}", env=env)
git("add", "--", str(tsv.relative_to(ROOT)), str(ok.relative_to(ROOT)), env=env)
tree = git("write-tree", env=env)
commit = git("commit-tree", tree, "-p", "HEAD", "-m", msg)
git("update-ref", "refs/heads/main", commit)
print("landed", n, "sha", sha, "commit", commit)
