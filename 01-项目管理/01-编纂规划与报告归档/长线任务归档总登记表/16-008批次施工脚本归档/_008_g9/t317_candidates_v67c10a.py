"""008-9 T317 标题五候选（V67 第 10 章 10.1，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C10a"

DATA = [
    ("V67.10.1.1", [
        ("北美会场集中于大学城与会议城市", 5, 4, 4, 4, 4, "集中判断明确"),
        ("北美会场的城市集中", 5, 4, 4, 4, 3, "以集中立题"),
        ("历届北美城市清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("集中度的量化", 4, 3, 4, 3, 4, "以量化立题"),
        ("场地选择的成因", 4, 3, 4, 3, 4, "以成因立题"),
    ]),
    ("V67.10.1.2", [
        ("逐年在不同国家巡游的欧洲会议", 5, 4, 4, 4, 4, "判断明确"),
        ("欧洲巡游的国家序列", 5, 4, 4, 4, 3, "以序列立题"),
        ("历届国家与城市表", 4, 5, 4, 4, 3, "以年表立题"),
        ("巡游制的组织理由", 4, 3, 4, 3, 4, "以理由立题"),
        ("未固定单城的证据", 4, 4, 4, 4, 4, "以证据立题"),
    ]),
    ("V67.10.1.3", [
        ("台北与东京之间的东西移动", 5, 4, 4, 4, 4, "两城与方向明确"),
        ("亚洲会场的东西移动", 5, 4, 4, 4, 3, "以移动立题"),
        ("两城主次的年表", 4, 5, 4, 4, 3, "以年表立题"),
        ("主办方轮换的机制", 4, 4, 4, 4, 4, "以机制立题"),
        ("其他亚洲城市的位置", 4, 3, 4, 3, 4, "以位置立题"),
    ]),
    ("V67.10.1.4", [
        ("并址会议的同城同周聚合", 5, 4, 4, 4, 4, "机制判断明确"),
        ("并址会议的地理聚合", 5, 4, 4, 4, 3, "以聚合立题"),
        ("并址案例的清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("场地共享的安排", 4, 4, 4, 4, 4, "以安排立题"),
        ("同城同周的对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    ("V67.10.1.5", [
        ("分布为历史层积而非规划", 5, 5, 4, 4, 4, "判断明确"),
        ("地理分布的历史层积", 5, 4, 4, 4, 4, "以层积立题"),
        ("各年代的分布形态", 4, 5, 4, 4, 4, "以形态立题"),
        ("规划痕迹的检查", 4, 3, 4, 3, 4, "以检查立题"),
        ("层积的证据链", 4, 4, 4, 4, 4, "以证据立题"),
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
    with open(f"{BASE}/V67-ch10a.tsv", "w", encoding="utf-8", newline="\n") as fh:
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