"""008-9 T317 标题五候选样本（V40 第 1 章第 1 节，6 小节×5 候选）。

口径：T/C/S/D/R 五维（0—5），T≥4、S≥4 门槛；总分最高择优，同分取 R 高者，
仍并列记入呈审报告待裁。本脚本只产候选与评分，**不动 V40.tsv、不动树、不装配**。
输出：05-卷册大纲/映射/title-design/title_candidate/V40-ch1a.tsv
"""

import csv

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V40C1a"

# (target_uid, subsection_id, [(title, T, C, S, D, R, reason)...])
DATA = [
    ("SS-0008278", "V40.1.1.1", [
        ("4.3BSD 血统经 Net/2 与 386BSD 的传承", 5, 5, 5, 4, 5, "专名串联，血统链条完整，检索性最佳"),
        ("Net/2 与 386BSD：4.3BSD 血统的中间环节", 5, 5, 4, 5, 4, "冒号式点明中间环节，区隔邻节"),
        ("发行线清单所见 4.3BSD 的源码传承", 5, 5, 4, 4, 4, "以发行线清单为证据来源"),
        ("从 4.3BSD 到 386BSD 的血统对照", 4, 4, 4, 4, 4, "过程式表述，稍弱于名词短语"),
        ("386BSD 之前的 4.3BSD 血统", 5, 4, 5, 3, 4, "现题，与 1.1.2 的 386BSD 起首邻近"),
    ]),
    ("SS-0008279", "V40.1.1.2", [
        ("Jolitz 夫妇的 i386 移植与 386BSD 的起源", 5, 5, 5, 4, 5, "人物领起，移植对象与结果兼备"),
        ("4.3BSD 的 i386 移植路径", 5, 4, 5, 4, 4, "以技术对象领起，简洁"),
        ("当事人自述中的移植动机与工作条件", 5, 5, 4, 4, 4, "强调史料来源（自述）"),
        ("从 4.3BSD 到 i386：Jolitz 的移植工程", 5, 4, 4, 4, 4, "过程与人物并置"),
        ("Jolitz 的 PC 移植路径", 5, 4, 5, 3, 3, "现题，'PC 移植'略泛"),
    ]),
    ("SS-0008280", "V40.1.1.3", [
        ("邮件列表补丁的积累与统一入口的缺位", 5, 5, 5, 4, 4, "两组名词并列，点明积累与缺位"),
        ("补丁流散在邮件列表的积累与缺陷", 5, 5, 4, 4, 4, "以补丁流为主语"),
        ("无统一入口的补丁流与分叉土壤", 5, 4, 5, 4, 4, "直接点出分叉土壤"),
        ("386BSD 补丁流的积累与缺陷", 5, 4, 5, 3, 4, "现题，未点入口缺位"),
        ("补丁质量与提交入口的双重缺陷", 4, 4, 4, 4, 3, "抽象为双重缺陷，史事稍弱"),
    ]),
    ("SS-0008281", "V40.1.1.4", [
        ("Net/2 许可条件对再分发的限制", 5, 5, 5, 4, 5, "专名领起，限制对象明确"),
        ("许可争议下代码来源与署名惯例的重排", 5, 5, 4, 4, 4, "点明技术后果的两面"),
        ("Net/2 再分发限制的技术后果", 5, 5, 4, 4, 4, "后果指向明确"),
        ("Net/2 许可争议与代码来源的重组", 5, 5, 4, 4, 4, "以争议为主语"),
        ("Net/2 许可争议的技术后果", 5, 4, 5, 3, 4, "现题，'技术后果'略泛"),
    ]),
    ("SS-0008282", "V40.1.1.5", [
        ("1.0 与 0.1 的发行间隔与维护节奏", 5, 5, 5, 4, 4, "两版本对照，节奏可测"),
        ("386BSD 1.0 的发行时点与版本节奏", 5, 5, 4, 4, 4, "专名+时点，检索性好"),
        ("版本节奏所见维护人手的实际状况", 5, 5, 4, 4, 4, "以节奏推断维护状况"),
        ("发行时点与版本节奏的史料对照", 4, 4, 4, 4, 4, "证据导向，史事稍弱"),
        ("386BSD 1.0 的发行时点", 5, 4, 5, 3, 4, "现题，未及维护节奏"),
    ]),
    ("SS-0008283", "V40.1.1.6", [
        ("移植者以 386BSD 为基线的依赖关系", 5, 5, 5, 4, 4, "点明基线与依赖"),
        ("依赖关系与 NetBSD 起点的工作量分布", 5, 5, 4, 4, 4, "结果导向（工作量分布）"),
        ("早期移植者对 386BSD 基线的依赖", 5, 4, 4, 4, 4, "现题变体，'早期'限定"),
        ("386BSD 作为移植基线的技术依赖", 5, 4, 4, 4, 4, "以 386BSD 为主语"),
        ("早期移植者对 386BSD 的依赖", 5, 4, 5, 3, 3, "现题，依赖对象略泛"),
    ]),
]


def main():
    rows = []
    for uid, sid, cands in DATA:
        best_i, best_total = None, -1
        for i, (title, t, c, s, d, r, reason) in enumerate(cands, 1):
            total = t + c + s + d + r
            if t >= 4 and s >= 4 and (total > best_total or (total == best_total and r > cands[best_i - 1][5])):
                best_i, best_total = i, total
        for i, (title, t, c, s, d, r, reason) in enumerate(cands, 1):
            total = t + c + s + d + r
            rows.append({
                "target_uid": uid, "subsection_id": sid, "candidate_no": i,
                "title": title, "T": t, "C": c, "S": s, "D": d, "R": r,
                "total": total, "selected": 1 if i == best_i else 0,
                "reason": reason if i == best_i else "", "batch": BATCH,
            })
    cols = ["target_uid", "subsection_id", "candidate_no", "title", "T", "C", "S", "D", "R",
            "total", "selected", "reason", "batch"]
    with open(f"{BASE}/V40-ch1a.tsv", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(cols) + "\n")
        for r in rows:
            fh.write("\t".join(str(r[c]) for c in cols) + "\n")
    print("rows", len(rows), "subsecs", len({r['subsection_id'] for r in rows}))
    # 自检：每小节恰 1 selected；total=T+C+S+D+R；选中 T≥4/S≥4
    bad = 0
    for sid in {r["subsection_id"] for r in rows}:
        sub = [r for r in rows if r["subsection_id"] == sid]
        assert sum(r["selected"] for r in sub) == 1, sid
        for r in sub:
            assert r["total"] == r["T"] + r["C"] + r["S"] + r["D"] + r["R"], (sid, r["candidate_no"])
        sel = [r for r in sub if r["selected"]][0]
        assert sel["T"] >= 4 and sel["S"] >= 4, sid
        if sel["total"] < max(r["total"] for r in sub):
            bad += 1
    print("selfcheck ok; selected-not-max", bad)


if __name__ == "__main__":
    main()