"""008-9 T317 标题五候选（V67 第 9 章 9.4，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C9d"

DATA = [
    ("V67.9.4.1", [
        ("音视频与实时字幕的成本", 5, 4, 4, 4, 4, "两项成本明确"),
        ("混合模式的技术成本", 5, 4, 4, 4, 3, "以技术立题"),
        ("普及受阻的成因", 4, 3, 4, 3, 4, "以成因立题"),
        ("成本项的分项估计", 4, 4, 4, 4, 4, "以估计立题"),
        ("低成本替代方案", 4, 3, 4, 3, 4, "以替代立题"),
    ]),
    ("V67.9.4.2", [
        ("酒馆与走廊环节难以线上复制", 5, 4, 4, 4, 4, "两场景明确"),
        ("社交环节的不可替代", 5, 4, 4, 4, 3, "以不可替代立题"),
        ("线上社交的替代尝试", 4, 4, 4, 4, 4, "以尝试立题"),
        ("社交形式的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("参与者评价", 4, 3, 4, 3, 4, "以评价立题"),
    ]),
    ("V67.9.4.3", [
        ("集中写码对同处一室的依赖", 5, 4, 4, 4, 4, "判断明确"),
        ("现场写码的功能独占", 5, 4, 4, 4, 3, "以功能立题"),
        ("线上协作的限度", 4, 3, 4, 3, 4, "以限度立题"),
        ("写码活动的形态对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("远程参与的实际效果", 4, 4, 4, 4, 4, "以效果立题"),
    ]),
    ("V67.9.4.4", [
        ("由参与者经验而非技术判定的边界", 5, 5, 4, 4, 4, "判断依据明确"),
        ("替代边界的经验判定", 5, 4, 4, 4, 4, "以经验立题"),
        ("技术能力与经验的分离", 5, 4, 4, 4, 4, "以分离立题"),
        ("判定标准的说明", 4, 4, 4, 4, 4, "以说明立题"),
        ("经验证据的采集", 4, 3, 4, 3, 4, "以采集立题"),
    ]),
    ("V67.9.4.5", [
        ("线上发表与线下协作的分工", 5, 4, 4, 4, 4, "两项职能明确"),
        ("线上与线下的功能划分", 5, 4, 4, 4, 3, "以功能立题"),
        ("分工大致稳定的判断", 4, 3, 4, 3, 4, "以稳定立题"),
        ("两类场合的对照表", 4, 4, 4, 4, 4, "以对照表立题"),
        ("分工的例外", 4, 4, 4, 4, 4, "以例外立题"),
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
    with open(f"{BASE}/V67-ch9d.tsv", "w", encoding="utf-8", newline="\n") as fh:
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