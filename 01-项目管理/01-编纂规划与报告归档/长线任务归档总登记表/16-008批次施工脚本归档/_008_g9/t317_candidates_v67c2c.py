"""008-9 T317 标题五候选（V67 第 2 章 2.3，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C2c"

DATA = [
    ("V67.2.3.1", [
        ("kqueue 设计文档的首发归属：会议演讲", 5, 5, 5, 5, 4, "专名、两场合与判断可核"),
        ("kqueue 设计文档的会议首发", 5, 5, 4, 4, 4, "以首发立题"),
        ("BSDCon 2000 演讲与 2001 FREENIX 论文", 5, 5, 4, 4, 4, "两次发表并列"),
        ("首发归属的判定方法", 5, 4, 4, 4, 4, "以方法立题"),
        ("两次发表的文本对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    ("V67.2.3.2", [
        ("select 与 poll 不可扩展作为问题起点", 5, 5, 5, 4, 4, "两项对象与判断明确"),
        ("事件通知设施的问题起点", 5, 4, 4, 4, 4, "以问题立题"),
        ("描述符增多时的不可扩展", 5, 4, 4, 4, 4, "以不可扩展立题"),
        ("论文的论证结构", 4, 5, 4, 4, 4, "以结构立题"),
        ("可扩展性的度量", 4, 3, 4, 3, 4, "以度量立题"),
    ]),
    ("V67.2.3.3", [
        ("可选择多种事件源的可延展接口", 5, 5, 4, 4, 4, "两项设计判断明确"),
        ("通用事件源的接口设计", 5, 4, 4, 4, 4, "以接口立题"),
        ("可延展的事件投递", 5, 4, 4, 4, 4, "以投递立题"),
        ("接口原语的说明", 4, 5, 4, 4, 4, "以原语立题"),
        ("设计取舍的理由", 4, 3, 4, 3, 4, "以理由立题"),
    ]),
    ("V67.2.3.4", [
        ("设计文档晚于代码入树的分期", 5, 5, 5, 4, 4, "两项时序明确"),
        ("设计文档与实现的分期", 5, 4, 4, 4, 4, "以分期立题"),
        ("文本与实现不同步的判断", 5, 4, 4, 4, 4, "以不同步立题"),
        ("代码入树的提交记录", 4, 5, 4, 4, 4, "以记录立题"),
        ("文档发表的时点", 4, 4, 4, 4, 4, "以时点立题"),
    ]),
    ("V67.2.3.5", [
        ("首发时点与合入时点的分别定位", 5, 5, 5, 4, 4, "方法与要求明确"),
        ("会议首发与代码合入的时序", 5, 4, 4, 4, 4, "以时序立题"),
        ("不可由单一叙述推定的方法论", 5, 4, 4, 4, 4, "以方法论立题"),
        ("两时点的证据来源", 4, 5, 4, 4, 4, "以来源立题"),
        ("叙述冲突的裁定", 4, 3, 4, 3, 4, "以裁定立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/2/%'"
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
    with open(f"{BASE}/V67-ch2c.tsv", "w", encoding="utf-8", newline="\n") as fh:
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