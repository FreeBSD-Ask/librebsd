"""008-9 T317 标题五候选（V67 第 9 章 9.5，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C9e"

DATA = [
    ("V67.9.5.1", [
        ("基金会线上办公时间的公开答疑", 5, 4, 4, 4, 4, "机制判断明确"),
        ("线上办公时间的新形态", 5, 4, 4, 4, 3, "以新形态立题"),
        ("开发者公开答疑的安排", 5, 4, 4, 4, 3, "以安排立题"),
        ("办公时间的频率与形式", 4, 4, 4, 4, 4, "以形式立题"),
        ("答疑内容的记录", 4, 3, 4, 3, 4, "以记录立题"),
    ]),
    ("V67.9.5.2", [
        ("一小时线上讲座成为常规", 5, 4, 4, 4, 4, "格式与时长明确"),
        ("线上讲座的短格式", 5, 4, 4, 4, 3, "以短格式立题"),
        ("成本低于线下的比较", 4, 3, 4, 3, 4, "以比较立题"),
        ("讲座主题的分布", 4, 4, 4, 4, 4, "以分布立题"),
        ("听众规模的统计", 4, 3, 4, 3, 4, "以统计立题"),
    ]),
    ("V67.9.5.3", [
        ("2022 年起部分会议线上线下并行", 5, 5, 4, 4, 4, "年份与模式可核"),
        ("混合会议的初步试验", 5, 4, 4, 4, 4, "以试验立题"),
        ("线上线下并行的配置", 4, 4, 4, 4, 4, "以配置立题"),
        ("试点会议的清单", 4, 5, 4, 4, 4, "以清单立题"),
        ("试点效果的评估", 4, 3, 4, 3, 4, "以评估立题"),
    ]),
    ("V67.9.5.4", [
        ("录制回放成为会后标准", 5, 4, 4, 4, 4, "制度化判断明确"),
        ("录制回放的制度化", 5, 4, 4, 4, 3, "以制度化立题"),
        ("一次性试验到标准的转变", 5, 4, 4, 4, 3, "以转变立题"),
        ("回放存档的去处", 4, 4, 4, 4, 4, "以去处立题"),
        ("回放制作的流程", 4, 4, 4, 4, 4, "以流程立题"),
    ]),
    ("V67.9.5.5", [
        ("新形态的会务负荷与技术依赖", 5, 4, 4, 4, 4, "两项代价明确"),
        ("会务工作量的增加", 4, 4, 4, 4, 4, "以增加立题"),
        ("技术依赖的具体面", 4, 4, 4, 4, 4, "以依赖立题"),
        ("人力投入的估算", 4, 3, 4, 3, 4, "以估算立题"),
        ("负担分担的机制", 4, 3, 4, 3, 4, "以机制立题"),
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
    with open(f"{BASE}/V67-ch9e.tsv", "w", encoding="utf-8", newline="\n") as fh:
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