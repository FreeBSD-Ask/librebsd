# -*- coding: utf-8 -*-
"""g11-dg1-b081 台账：插入 §五 b081 行并更新 §六进度行（一次性读改写）。"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "specs", "008-claim-doubt-evidence-base", "wave1",
                 "008-11-卷域综合组任务书.md")

B081 = ("| g11-dg1-b081 | 2026-12-11 | V37 第 16 章 16.3-16.4 T317（10 小节×5，"
        "累计 720 题） | `wave1/008-11-V37第16章第3-4节五候选.md`、候选表追加 50 行"
        "（累计 3 600 行） | 风格自检：C8d 41.2%／C8e 49.9%／尾簇无超 3（顺序/规则各 2）"
        "／重复 0／T1 720/720／本批 reason 直角引号 0；第三十九件 PASS；第二十四件 PASS；"
        "第四十四件 PASS；常备五项 PASS；第四十九件 PASS |")

with io.open(P, encoding="utf-8") as f:
    lines = f.read().split("\n")

out = []
inserted = False
for ln in lines:
    out.append(ln)
    if (not inserted) and ln.startswith("| g11-dg1-b080 "):
        out.append(B081)
        inserted = True

text = "\n".join(out)
# 进度行：710/795 → 720/795；16.1-16.2 → 16.1-16.4；下一批 b081→b082
text = text.replace("V37 候选 710/795（第 1—15 章全、第 16 章 16.1-16.2）",
                    "V37 候选 720/795（第 1—15 章全、第 16 章 16.1-16.4）")
text = text.replace("**下一批 g11-dg1-b081＝V37 16.3-16.4（10 小节）**",
                    "**下一批 g11-dg1-b082＝V37 16.5-16.6（10 小节）**")

with io.open(P, "w", encoding="utf-8", newline="\n") as f:
    f.write(text)

print("inserted", inserted)
print("progress720" , "720/795" in text)
print("nextb082", "b082＝V37 16.5-16.6" in text)