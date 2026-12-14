#!/usr/bin/env python3
"""第 2 章批落账后给 10 份样本追加「落账记录」节。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WAVE = ROOT / "specs" / "008-claim-doubt-evidence-base" / "wave1"
rep = json.loads((ROOT / "script" / "_t311_g10_land_ch2_report.json").read_text(encoding="utf-8"))

FILES = [
    ("V14", "008-10-V14第2章前段五候选.md", 30),
    ("V14", "008-10-V14第2章后段五候选.md", 30),
    ("V24", "008-10-V24第2章五候选全章.md", 22),
    ("V26", "008-10-V26第2章五候选全章.md", 35),
    ("V39", "008-10-V39第2章五候选全章.md", 35),
    ("V42", "008-10-V42第2章五候选全章.md", 36),
    ("V52", "008-10-V52第2章五候选全章.md", 29),
    ("V61", "008-10-V61第2章前段五候选.md", 25),
    ("V61", "008-10-V61第2章后段五候选.md", 35),
    ("V73", "008-10-V73第2章五候选全章.md", 30),
]
for vol, name, n in FILES:
    p = WAVE / name
    txt = p.read_text(encoding="utf-8")
    if "## 四、落账记录" in txt:
        print(name, "已有，跳过")
        continue
    sha = rep["vols"][vol]["new_sha"][:16]
    sec = f"""
## 四、落账记录（2026-12-07 T311 第 2 章批执行）

- `title-design/{vol}.tsv`：本章 {n} 题 `title` 落定、`status_pre008` 补齐；`approved/{vol}.title.ok` 重签（`ledger_sha256={sha}…`，全 64 位见文件）。
- 树件：{n} 题全数改名（文件 `git mv` ＋ H1 同批改）；本章无维持题。
- 落账前订正：V61 有 5 题拟选与旧题同形、V52 有 1 题（2.1.3）拟选含半角冒号，已取行内另一候选（明细见任务书 g10-b032）；V73.2.5.5 因第三十九件 B3 转述动词订正为“建构自认的伦理要求”。
- 候选表：`title_candidate/{vol}-ch2.tsv`（{n}×5 行；拟选行人工分、其余 mch 预填待复核）。
- 门禁：第三十九件 47/47 PASS、第四十一件 PASS、第二十八／二十四件 0 违规。
"""
    txt = txt.rstrip("\n") + "\n" + sec
    p.write_text(txt, encoding="utf-8", newline="\n")
    print(name, "written")
