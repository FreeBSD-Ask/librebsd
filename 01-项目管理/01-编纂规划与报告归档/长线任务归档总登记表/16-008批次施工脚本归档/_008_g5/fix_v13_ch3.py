"""V13 ch3 补 3.3.5／3.3.6 两小节、顺排 target_uid。"""

import csv

P = r"05-卷册大纲/映射/title-design/title_candidate/V13-ch3.tsv"
with open(P, encoding="utf-8", newline="") as fh:
    rows = list(csv.DictReader(fh, delimiter="\t"))
fields = list(rows[0].keys())

ADD = {
    "V13.3.3.5": [
        ("整合完成的站点验收", 5, 5, 4, 5, 4, 1, "整合与验收并置，落点准"),
        ("验证过程的可用证据", 5, 4, 5, 4, 4, 0, "证据视角，验证未显"),
        ("站点反馈的整合检验", 5, 4, 4, 4, 4, 0, "检验视角，整合未显"),
        ("验收范围与结论", 5, 4, 4, 4, 4, 0, "结论视角，验收未显"),
        ("整合可用性的评判", 5, 4, 5, 4, 4, 0, "评判视角，可用未显"),
    ],
    "V13.3.3.6": [
        ("整合成色的技术估量", 5, 5, 4, 5, 4, 1, "整合与估量并置，落点准"),
        ("接口协议两面的评估", 5, 4, 5, 4, 4, 0, "两面视角，评估未显"),
        ("完成度的评估范围", 5, 4, 4, 4, 4, 0, "范围视角，完成未显"),
        ("技术评估的证据层级", 5, 4, 4, 4, 4, 0, "层级视角，评估未显"),
        ("估量的范围限定", 5, 4, 5, 4, 4, 0, "限定视角，估量未显"),
    ],
}

new = []
done = False
i = 0
while i < len(rows):
    sid = rows[i]["subsection_id"]
    if sid == "V13.3.4.1" and not done:
        done = True
        for add_sid, cands in ADD.items():
            for no, (t, T, C, S, D, R, sel, why) in enumerate(cands, 1):
                new.append({"target_uid": "", "subsection_id": add_sid,
                            "candidate_no": str(no), "title": t,
                            "T": str(T), "C": str(C), "S": str(S), "D": str(D), "R": str(R),
                            "total": str(T + C + S + D + R), "selected": str(sel),
                            "reason": why, "batch": "R23b0085V13C3"})
    new.append(rows[i])
    i += 1

seen = []
for r in new:
    if not seen or seen[-1] != r["subsection_id"]:
        seen.append(r["subsection_id"])
assert len(seen) == 60, len(seen)
for i, r in enumerate(new):
    r["target_uid"] = "SS-%07d" % (2534 + i // 5)

with open(P, "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(new)
print("rows", len(new), "subsecs", len(seen), "uid", new[0]["target_uid"], new[-1]["target_uid"])
