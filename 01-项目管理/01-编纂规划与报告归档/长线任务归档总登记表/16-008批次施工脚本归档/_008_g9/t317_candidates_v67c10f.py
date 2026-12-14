"""008-9 T317 标题五候选（V67 第 10 章 10.6，5 小节×5 候选，补漏）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C10f"

DATA = [
    ("V67.10.6.1", [
        ("录像覆盖的届次差异", 5, 4, 4, 4, 4, "判断明确"),
        ("早期多缺的录像材料", 5, 4, 4, 4, 3, "以早期立题"),
        ("覆盖率的年度统计", 4, 5, 4, 4, 3, "以统计立题"),
        ("缺失届次的清单", 4, 4, 4, 4, 4, "以清单立题"),
        ("差异成因的说明", 4, 3, 4, 3, 4, "以成因立题"),
    ]),
    ("V67.10.6.2", [
        ("讲者自愿的幻灯片上传", 5, 4, 4, 4, 4, "机制判断明确"),
        ("上传覆盖不全的证据", 4, 4, 4, 4, 4, "以证据立题"),
        ("自愿与强制的对照", 4, 3, 4, 3, 4, "以对照立题"),
        ("上传渠道的说明", 4, 4, 4, 4, 4, "以渠道立题"),
        ("覆盖率统计", 4, 4, 4, 4, 4, "以统计立题"),
    ]),
    ("V67.10.6.3", [
        ("讲题清单作为最小记录", 5, 4, 4, 4, 4, "判断明确"),
        ("最小记录形态的界定", 4, 4, 4, 4, 4, "以界定立题"),
        ("清单字段的说明", 4, 4, 4, 4, 4, "以字段立题"),
        ("清单与其他载体的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("记录不足的后果", 4, 3, 4, 3, 4, "以后果立题"),
    ]),
    ("V67.10.6.4", [
        ("会务资源与讲者意愿的取舍", 5, 4, 4, 4, 4, "两因明确"),
        ("记录取舍的制度原因", 5, 4, 4, 4, 3, "以制度立题"),
        ("资源约束的分析", 4, 3, 4, 3, 4, "以分析立题"),
        ("意愿因素的证据", 4, 4, 4, 4, 4, "以证据立题"),
        ("改进措施的讨论", 4, 3, 4, 3, 4, "以讨论立题"),
    ]),
    ("V67.10.6.5", [
        ("覆盖差异所致的不均与早期尤甚", 5, 5, 4, 4, 4, "两项判断明确"),
        ("会议史呈现不均的后果", 5, 4, 4, 4, 4, "以后果立题"),
        ("早期不均的证据", 5, 4, 4, 4, 4, "以证据立题"),
        ("叙事偏倚的校正", 4, 4, 4, 4, 4, "以校正立题"),
        ("史料分级的应用", 4, 3, 4, 3, 4, "以分级立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/10/%'"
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
    with open(f"{BASE}/V67-ch10f.tsv", "w", encoding="utf-8", newline="\n") as fh:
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