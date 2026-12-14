# -*- coding: utf-8 -*-
"""008-10 g10-b147 收口补记：§六 新增 U-17，§八 追加变更记录。"""
PATH = r"D:\librebsd\specs\008-claim-doubt-evidence-base\wave1\008-10-卷域综合组任务书.md"
U17 = ("- U-17 **T306 落块来源面（2026-12-11 b147）**：V14.5.5.1“1991 年 6 月形成时点”的可用 claim 多不满足块型："
       "`CL-RM-000402` 源为 `sacred_sources`（非邮件／文献，不能落 ROW_MINE／DOC_MINE）；`references` 11505（Net/2 公告）"
       "无全文且 `source_type=mail_usenet` 不在 DOC_MINE 抬头表。该类时点题暂留 skeleton，待补邮件源 claim 或表内来源类型。")
CHG = ("- 2026-12-11：补全批 B-3（b147）V14 四题落块并推送 `451cd6559`；"
       "V14.5.5.1 因来源面不满足块型暂缓（U-17）。")

with open(PATH, encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")
hits = [i for i, ln in enumerate(lines) if ln == "## 七、续跑入口"]
assert len(hits) == 1, hits
i = hits[0]
# 向前跳过空行，插在 U 列表之后
j = i
while j > 0 and lines[j - 1] == "":
    j -= 1
lines.insert(j, U17)
# §八 变更记录：追加到文件末尾（去掉末尾空串后追加）
while lines and lines[-1] == "":
    lines.pop()
lines.append(CHG)
lines.append("")
with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines))
print("ok")
