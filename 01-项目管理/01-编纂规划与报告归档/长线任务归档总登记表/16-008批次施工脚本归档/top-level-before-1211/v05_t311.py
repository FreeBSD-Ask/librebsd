"""008-11 T311 通用落账：按小节前缀落账 V05 题名，重签 title.ok，并以临时索引提交。

用法：python -I script/v05_t311.py <前缀逗号表> <应有条数> <approvals 备注> <提交说明>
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
prefixes = tuple(sys.argv[1].split(","))
expect = int(sys.argv[2])
note = sys.argv[3]
msg = sys.argv[4]


def git(*args, env=None):
    return subprocess.run(
        ["git", *args], cwd=ROOT, env=env, check=True, capture_output=True, text=True
    ).stdout.strip()


sel = {}
for line in (TD / "title_candidate/V05-ch1.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    f = line.split("\t")
    if len(f) >= 12 and f[10] == "1" and f[1].startswith(prefixes):
        sel[f[1]] = f[3]

tsv = TD / "V05.tsv"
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
assert n == expect, f"landed {n} != {expect}"
data = "\n".join(rows) + "\n"
tsv.write_text(data, encoding="utf-8", newline="\n")
sha = hashlib.sha256(data.encode("utf-8")).hexdigest()

ok = TD / "approved/V05.title.ok"
ok.write_text(
    "kind=title\nvol=V05\ntitle_count=160\n"
    f"ledger_sha256={sha}\napproved_by=ykla\napproved_at=2026-12-08\n",
    encoding="utf-8",
    newline="\n",
)

head = git("show", f"HEAD:{REL_APPROVALS}")
new_content = head.rstrip("\n") + f"\ntitle\tV05\t160\t{sha}\tykla\t2026-12-08\t{note}\n"

tmp = Path(tempfile.mkdtemp(prefix="v05_t311_"))
(tmp / "approvals.tsv").write_text(new_content, encoding="utf-8", newline="\n")
env = dict(os.environ, GIT_INDEX_FILE=str(tmp / "index"))
git("read-tree", "HEAD", env=env)
blob = git("hash-object", "-w", str(tmp / "approvals.tsv"))
git("update-index", "--add", "--cacheinfo", f"100644,{blob},{REL_APPROVALS}", env=env)
git(
    "add",
    "--",
    "05-卷册大纲/映射/title-design/V05.tsv",
    "05-卷册大纲/映射/title-design/approved/V05.title.ok",
    env=env,
)
tree = git("write-tree", env=env)
commit = git("commit-tree", tree, "-p", "HEAD", "-m", msg)
git("update-ref", "refs/heads/main", commit)
print("landed", n, "sha", sha, "commit", commit)
