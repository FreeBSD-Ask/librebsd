"""修复 008-11 两件文档中的 U+FFFD 编码损坏（可确证缺字者恢复原字母）。"""

import re
from pathlib import Path

ROOT = Path(r"D:\librebsd")
FIXES = [
    (
        ROOT / "specs/008-claim-doubt-evidence-base/wave1/008-11-卷域综合组任务书.md",
        r"临\ufffd+ Python",
        "临时 Python",
    ),
    (
        ROOT
        / "05-卷册大纲/映射/parallel/content/00-意图确证-008-11-domain_group1-V05-V34-V37-V43-V46-V49-V55-20261208.md",
        r"对\ufffd+树",
        "对新树",
    ),
    (
        ROOT / "specs/008-claim-doubt-evidence-base/wave1/008-11-V05第1章第1节五候选样本.md",
        r"SS-0000724\ufffd+管道模型",
        "SS-0000724）管道模型",
    ),
    (
        ROOT / "05-卷册大纲/映射/title-design/title_candidate/V05-ch1.tsv",
        r"样\ufffd+与定型",
        "样本与定型",
    ),
    (
        ROOT / "05-卷册大纲/映射/title-design/title_candidate/V05-ch1.tsv",
        r"接\ufffd+契约",
        "接口契约",
    ),
    (
        ROOT / "05-卷册大纲/映射/title-design/title_candidate/V05-ch1.tsv",
        r"多\ufffd+表述",
        "多次表述",
    ),
    (
        ROOT / "specs/008-claim-doubt-evidence-base/wave1/008-11-V05第3章第3-4节五候选与第3章终检.md",
        r"追\ufffd+的一步",
        "追认的一步",
    ),
    (
        ROOT / "05-卷册大纲/映射/title-design/title_candidate/V05-ch1.tsv",
        r"命名\ufffd+源",
        "命名来源",
    ),
]

for path, pattern, repl in FIXES:
    with open(path, "r", encoding="utf-8", newline="") as fh:
        text = fh.read()
    hits = len(re.findall(pattern, text))
    fixed = re.sub(pattern, repl, text)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(fixed)
    print(f"{path.name}: replaced={hits} remaining_FFFD={fixed.count(chr(0xFFFD))}")
