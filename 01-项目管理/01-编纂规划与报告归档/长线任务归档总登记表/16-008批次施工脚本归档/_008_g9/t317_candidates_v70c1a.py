"""008-9 T317 标题五候选（V70 第 1 章 1.1，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V70C1a"

DATA = [
    ("V70.1.1.1", [
        ("1973 年 UNIX 论文引来的取件意向", 5, 5, 4, 4, 4, "年份、文献与判断可核"),
        ("贝尔实验室与伯克利的最初接触", 5, 4, 4, 4, 4, "以接触立题"),
        ("会议而非正式合作的起点", 5, 4, 4, 4, 4, "以起点立题"),
        ("两方通信的档案", 4, 5, 4, 4, 4, "以档案立题"),
        ("取件意向后的事序", 4, 4, 4, 4, 4, "以事序立题"),
    ]),
    ("V70.1.1.2", [
        ("电话线远程调试的日常化", 5, 5, 4, 4, 4, "场景与惯例明确"),
        ("远程调试启动的协作惯例", 5, 4, 4, 4, 4, "以惯例立题"),
        ("崩溃转储调试的技术细节", 4, 4, 4, 4, 4, "以细节立题"),
        ("两地协作的时间跨度", 4, 4, 4, 4, 4, "以跨度立题"),
        ("当事人回忆的等级", 4, 3, 4, 3, 4, "以等级立题"),
    ]),
    ("V70.1.1.3", [
        ("三系联合购机的出资安排", 5, 5, 4, 4, 4, "主体与条件明确"),
        ("三系联合购机的权宜安排", 5, 4, 4, 4, 4, "以权宜立题"),
        ("装上 UNIX 的现实条件", 5, 4, 4, 4, 4, "以条件立题"),
        ("出资比例与设备清单", 4, 5, 4, 4, 4, "以清单立题"),
        ("三系关系的制度背景", 4, 3, 4, 3, 4, "以背景立题"),
    ]),
    ("V70.1.1.4", [
        ("1980 年 18 个月 DARPA 合同", 5, 5, 5, 4, 4, "年份、期限与机构可核"),
        ("DARPA 合同与 CSRG 的设立", 5, 4, 4, 4, 4, "以设立立题"),
        ("法布里组建并命名 CSRG", 5, 5, 4, 4, 4, "以人名立题"),
        ("资助框架的条款", 4, 5, 4, 4, 4, "以条款立题"),
        ("正式组织的章程", 4, 4, 4, 4, 4, "以章程立题"),
    ]),
    ("V70.1.1.5", [
        ("行政发行与研究生开发的分工", 5, 4, 4, 4, 4, "两项分工明确"),
        ("行政与开发的初次分工", 5, 4, 4, 4, 3, "以分工立题"),
        ("分工早于成文制度", 5, 4, 4, 4, 3, "以时序立题"),
        ("人员与职责表", 4, 5, 4, 4, 3, "以职责表立题"),
        ("成文制度的迟到", 4, 3, 4, 3, 4, "以迟到立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/70/1/%'"
    ).fetchall()
    con.close()
    uid = {}
    for tu, path in rows:
        p = path.split("/")
        uid[f"V70.{p[2]}.{p[3]}.{p[4]}"] = tu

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
    with open(f"{BASE}/V70-ch1a.tsv", "w", encoding="utf-8", newline="\n") as fh:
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