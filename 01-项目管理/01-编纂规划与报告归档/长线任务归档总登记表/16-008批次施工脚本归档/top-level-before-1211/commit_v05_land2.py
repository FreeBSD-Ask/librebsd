"""008-11 V05 3.1-3.2 落账提交：临时索引隔离 approvals 的他线暂存改动。"""

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(r"D:\librebsd")
REL = "05-卷册大纲/映射/title-design/approvals.tsv"
OTHERS = [
    "05-卷册大纲/映射/title-design/V05.tsv",
    "05-卷册大纲/映射/title-design/approved/V05.title.ok",
]
SHA_PREFIX = "title\tV05\t160\tf4d03a93"
MSG = (
    "008-11 T311：V05 第3章 3.3-3.4 共 10 题落账\n\n"
    "- 10 题写入 V05.tsv（status=final，status_pre008 保留原值）\n"
    "- 重签 approved/V05.title.ok 与 approvals.tsv；ledger_sha256 f4d03a93\n"
    "- 第三十九件：V05 零 FAIL；余 C8b（V08）属他线，只披露\n"
    "- 树内 .md 与 outline.txt 留 T312 统一批"
)


def git(*args, env=None):
    return subprocess.run(
        ["git", *args], cwd=ROOT, env=env, check=True, capture_output=True, text=True
    ).stdout.strip()


head_approvals = git("show", f"HEAD:{REL}")
final = [
    ln
    for ln in (ROOT / REL).read_text(encoding="utf-8").splitlines()
    if ln.startswith(SHA_PREFIX)
]
assert len(final) == 1, final
new_content = head_approvals.rstrip("\n") + "\n" + final[0] + "\n"

tmp = Path(tempfile.mkdtemp(prefix="008_11_land2_"))
approvals_tmp = tmp / "approvals.tsv"
approvals_tmp.write_text(new_content, encoding="utf-8", newline="\n")
env = dict(os.environ, GIT_INDEX_FILE=str(tmp / "index"))
git("read-tree", "HEAD", env=env)
blob = git("hash-object", "-w", str(approvals_tmp))
git("update-index", "--add", "--cacheinfo", f"100644,{blob},{REL}", env=env)
git("add", "--", *OTHERS, env=env)
tree = git("write-tree", env=env)
commit = git("commit-tree", tree, "-p", "HEAD", "-m", MSG)
git("update-ref", "refs/heads/main", commit)
print("commit", commit)
