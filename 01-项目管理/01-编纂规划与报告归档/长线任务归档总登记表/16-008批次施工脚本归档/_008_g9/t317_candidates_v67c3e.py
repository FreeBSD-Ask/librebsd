"""008-9 T317 标题五候选（V67 第 3 章 3.5，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C3e"

DATA = [
    ("V67.3.5.1", [
        ("议程与视频公开、论文与幻灯片无统一存档", 5, 5, 5, 4, 4, "两类对照明确"),
        ("议程与视频的公开分层", 5, 4, 4, 4, 4, "以分层立题"),
        ("公开面的不均", 5, 4, 4, 4, 4, "以不均立题"),
        ("各类资料的可得清单", 5, 5, 4, 4, 4, "以清单立题"),
        ("存档缺口的成因", 4, 3, 4, 3, 4, "以成因立题"),
    ]),
    ("V67.3.5.2", [
        ("2002／2004／2005 三届站点逐届复原", 5, 5, 5, 5, 4, "三届与内容可核"),
        ("早期届次存档的可复原性", 5, 4, 4, 4, 4, "以复原立题"),
        ("征稿、论文页与参会统计三类存档", 5, 5, 4, 4, 4, "三类并列"),
        ("2003 年无届次的注记", 4, 4, 4, 4, 4, "以注记立题"),
        ("站点快照的来源", 4, 5, 4, 4, 4, "以来源立题"),
    ]),
    ("V67.3.5.3", [
        ("视频托管于第三方平台的依赖", 5, 4, 4, 4, 4, "依赖判断明确"),
        ("视频托管的外部依赖", 5, 4, 4, 4, 3, "以依赖立题"),
        ("长期可用性的风险", 4, 3, 4, 3, 4, "以风险立题"),
        ("平台迁移的记录", 4, 4, 4, 4, 4, "以记录立题"),
        ("视频清单与链接表", 4, 5, 4, 4, 3, "以链接表立题"),
    ]),
    ("V67.3.5.4", [
        ("基金会站点的资助与公告职能", 5, 4, 4, 4, 4, "职能判断明确"),
        ("基金会站点的资料范围", 5, 4, 4, 4, 3, "以范围立题"),
        ("不承担论文存档的边界", 5, 4, 4, 4, 3, "以边界立题"),
        ("站点栏目清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("存档职能的归属", 4, 4, 4, 4, 4, "以归属立题"),
    ]),
    ("V67.3.5.5", [
        ("介于全面开放与封闭之间的部分公开", 5, 4, 4, 4, 4, "评估判断明确"),
        ("资料开放的现状评估", 5, 4, 4, 4, 3, "以评估立题"),
        ("部分公开的三档定位", 4, 3, 4, 3, 4, "以三档立题"),
        ("开放程度的指标", 4, 4, 4, 4, 4, "以指标立题"),
        ("改进空间的建议", 4, 3, 4, 3, 4, "以建议立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/3/%'"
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
    with open(f"{BASE}/V67-ch3e.tsv", "w", encoding="utf-8", newline="\n") as fh:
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