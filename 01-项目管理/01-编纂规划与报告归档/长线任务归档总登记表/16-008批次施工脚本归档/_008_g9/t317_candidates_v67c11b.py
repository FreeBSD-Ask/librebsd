"""008-9 T317 标题五候选（V67 第 11 章 11.2，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C11b"

DATA = [
    ("V67.11.2.1", [
        ("录像为主体的视频资源及其分发", 5, 4, 4, 4, 4, "主体与渠道明确"),
        ("录像作为主要载体", 5, 4, 4, 4, 3, "以载体立题"),
        ("官网与视频站两处分发", 5, 4, 4, 4, 3, "以分发立题"),
        ("视频资源清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("视频存档的格式", 4, 3, 4, 3, 4, "以格式立题"),
    ]),
    ("V67.11.2.2", [
        ("论文、幻灯片与讲题清单三载体", 5, 5, 4, 4, 4, "三类并列"),
        ("论文与幻灯片的并存", 5, 4, 4, 4, 4, "以并存立题"),
        ("三类载体的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("各载体的存世比例", 4, 3, 4, 3, 4, "以比例立题"),
        ("载体之间的互补", 4, 4, 4, 4, 4, "以互补立题"),
    ]),
    ("V67.11.2.3", [
        ("讲题清单的议程索引功能", 5, 4, 4, 4, 4, "功能判断明确"),
        ("讲题清单的索引作用", 5, 4, 4, 4, 3, "以索引立题"),
        ("回溯检索的便利", 4, 4, 4, 4, 4, "以便利立题"),
        ("清单格式的说明", 4, 4, 4, 4, 4, "以格式立题"),
        ("清单与议程的对应", 4, 3, 4, 3, 4, "以对应立题"),
    ]),
    ("V67.11.2.4", [
        ("录像偏情境、论文偏结论的差异", 5, 4, 4, 4, 4, "两类载体明确"),
        ("载体差异与史料价值", 5, 4, 4, 4, 3, "以价值立题"),
        ("史料价值的等级", 4, 4, 4, 4, 4, "以等级立题"),
        ("取材时的载体选择", 4, 3, 4, 3, 4, "以选择立题"),
        ("情境与结论的互补", 4, 4, 4, 4, 4, "以互补立题"),
    ]),
    ("V67.11.2.5", [
        ("载体形态的届次与主办地差异", 5, 4, 4, 4, 4, "差异判断明确"),
        ("载体形态随届次变化", 5, 4, 4, 4, 3, "以变化立题"),
        ("主办地差异的表现", 4, 4, 4, 4, 4, "以表现立题"),
        ("形态年表", 4, 5, 4, 4, 3, "以年表立题"),
        ("差异成因的分析", 4, 3, 4, 3, 4, "以成因立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/11/%'"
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
    with open(f"{BASE}/V67-ch11b.tsv", "w", encoding="utf-8", newline="\n") as fh:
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