"""008-11 V05 落账提交：临时索引隔离 approvals 的他线暂存改动。"""

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(r"D:\librebsd")
REL = "05-卷册大纲/映射/title-design/approvals.tsv"
OTHERS = [
    "05-卷册大纲/映射/title-design/V05.tsv",
    "05-卷册大纲/映射/title-design/approved/V05.title.ok",
    "05-卷册大纲/映射/title-design/title_candidate/V05-ch1.tsv",
]
MSG = (
    "008-11 T311：V05 第1-2章 115 题落账＋第三十九件订正 3 题\n\n"
    "- T121：V05.tsv 整卷加 status_pre008（存原 final）；第1-2章 115 题写选定题、status=final\n"
    "- 重签 approved/V05.title.ok 与 approvals.tsv；ledger_sha256 5da45c60\n"
    "- 第三十九件订正：V05.1.6.5 换尾（C8b 路径×4）、V05.1.7.2 去专名（F2）、V05.2.5.4 名词起首（B1）\n"
    "- 复跑：V05 零 FAIL；余 C8b 一处属他线 V08（只披露）；第四十一件无 V05 硬拦\n"
    "- 树内 .md 与 outline.txt 留 T312 统一批"
)


def git(*args, env=None):
    return subprocess.run(
        ["git", *args], cwd=ROOT, env=env, check=True, capture_output=True, text=True
    ).stdout.strip()


head_approvals = git("show", f"HEAD:{REL}")
work_lines = (ROOT / REL).read_text(encoding="utf-8").splitlines()
final = [ln for ln in work_lines if ln.startswith("title\tV05\t160\t5da45c60")]
assert len(final) == 1, final
new_content = head_approvals.rstrip("\n") + "\n" + final[0] + "\n"

tmp = Path(tempfile.mkdtemp(prefix="008_11_idx_"))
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
