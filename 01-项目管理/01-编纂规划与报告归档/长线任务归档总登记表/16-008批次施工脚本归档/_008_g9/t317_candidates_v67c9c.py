"""008-9 T317 标题五候选（V67 第 9 章 9.3，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C9c"

DATA = [
    ("V67.9.3.1", [
        ("项目协作外溢到会议组织的远程工作流", 5, 4, 4, 4, 4, "来源与去向明确"),
        ("远程工作流的会议外溢", 5, 4, 4, 4, 3, "以外溢立题"),
        ("协作工具在会议中的沿用", 4, 4, 4, 4, 4, "以沿用立题"),
        ("外溢的时点与证据", 4, 4, 4, 4, 4, "以证据立题"),
        ("两套流程的对照", 4, 3, 4, 3, 4, "以对照立题"),
    ]),
    ("V67.9.3.2", [
        ("直播录播由补救转为标配", 5, 4, 4, 4, 4, "转变判断明确"),
        ("线上直播的常态化", 5, 4, 4, 4, 3, "以常态立题"),
        ("临时补救与标配的对照", 5, 4, 4, 4, 3, "以对照立题"),
        ("直播设备的清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("转播质量的评估", 4, 3, 4, 3, 4, "以评估立题"),
    ]),
    ("V67.9.3.3", [
        ("线上参与降低差旅门槛", 5, 4, 4, 4, 4, "因果判断明确"),
        ("远程参与的准入放宽", 5, 4, 4, 4, 3, "以准入立题"),
        ("参与者范围的扩大", 5, 4, 4, 4, 3, "以扩大立题"),
        ("参与人数与地域统计", 4, 5, 4, 4, 3, "以统计立题"),
        ("门槛构成的分析", 4, 4, 4, 4, 4, "以构成立题"),
    ]),
    ("V67.9.3.4", [
        ("录制归档形成的可检索知识库", 5, 5, 4, 4, 4, "形态与用途明确"),
        ("录制归档的知识化", 5, 4, 4, 4, 4, "以知识化立题"),
        ("会议成果的长期可用", 5, 4, 4, 4, 4, "以可用立题"),
        ("检索工具的说明", 4, 4, 4, 4, 4, "以工具立题"),
        ("归档格式的演进", 4, 3, 4, 3, 4, "以演进立题"),
    ]),
    ("V67.9.3.5", [
        ("缺走廊交涉层的远程共同体", 5, 5, 4, 4, 4, "结构与限度明确"),
        ("远程共同体的外沿", 5, 4, 4, 4, 4, "以外沿立题"),
        ("联系深度的受限", 5, 4, 4, 4, 4, "以受限立题"),
        ("与现场共同体的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("深度联系的替代形式", 4, 3, 4, 3, 4, "以替代立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/9/%'"
    ).fetchall()
    con.close()
    uid = {}
    for tu, path in rows:
        p = path.split("/")
        uid[f"V67.{p[2]}.{p[3]}.{p[4]}"] = tu

    out = []
    for sid, cands in DATA:
        best_i, best_total, best_r = 1, -1, -1
        for i, (title, t, c, s, d, r, reason) in enumerate(cands, 1):
            total = t + c + s + d + r
            if t >= 4 and s >= 4 and (total > best_total or (total == best_total and r > best_r)):
                best_i, best_total, best_r = i, total, r
        for i, (title, t, c, s, d, r, reason) in enumerate(cands, 1):
            out.append({
                "target_uid": uid[sid], "subsection_id": sid, "candidate_no": i,
                "title": title, "T": t, "C": c, "S": s, "D": d, "R": r,
                "total": t + c + s + d + r, "selected": 1 if i == best_i else 0,
                "reason": reason if i == best_i else "", "batch": BATCH,
            })
    cols = ["target_uid", "subsection_id", "candidate_no", "title", "T", "C", "S", "D", "R",
            "total", "selected", "reason", "batch"]
    with open(f"{BASE}/V67-ch9c.tsv", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(cols) + "\n")
        for r in out:
            fh.write("\t".join(str(r[c]) for c in cols) + "\n")
    for sid in {r["subsection_id"] for r in out}:
        sub = [r for r in out if r["subsection_id"] == sid]
        assert sum(r["selected"] for r in sub) == 1, sid
        sel = [r for r in sub if r["selected"]][0]
        assert sel["T"] >= 4 and sel["S"] >= 4, sid
        assert sel["total"] == max(r["total"] for r in sub), sid
    print("rows", len(out), "subsecs", len({r["subsection_id"] for r in out}))


if __name__ == "__main__":
    main()