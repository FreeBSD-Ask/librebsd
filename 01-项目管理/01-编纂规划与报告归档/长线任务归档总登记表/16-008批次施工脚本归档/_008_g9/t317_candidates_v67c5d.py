"""008-9 T317 标题五候选（V67 第 5 章 5.4，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C5d"

DATA = [
    ("V67.5.4.1", [
        ("白金金银铜与实物五级赞助", 5, 5, 4, 4, 4, "层级点名"),
        ("赞助层级的划分口径", 5, 4, 4, 4, 4, "以口径立题"),
        ("层级与权益的对应", 5, 4, 4, 4, 4, "以对应立题"),
        ("层级价目表", 4, 5, 4, 4, 4, "以价目表立题"),
        ("权益差异的说明", 4, 4, 4, 4, 4, "以说明立题"),
    ]),
    ("V67.5.4.2", [
        ("企业赞助与个人差旅赞助并列", 5, 4, 4, 4, 4, "两类主体明确"),
        ("企业与个人的混合出资", 5, 4, 4, 4, 3, "以混合立题"),
        ("出资主体结构分析", 4, 4, 4, 4, 4, "以结构立题"),
        ("赞助者名单", 4, 5, 4, 4, 3, "以名单立题"),
        ("两类出资的比例", 4, 3, 4, 3, 4, "以比例立题"),
    ]),
    ("V67.5.4.3", [
        ("直播流媒体的专门赞助档", 5, 5, 4, 4, 4, "档位与用途明确"),
        ("流媒体赞助的专门档位", 5, 4, 4, 4, 4, "以档位立题"),
        ("技术成本单列成档的理路", 5, 4, 4, 4, 4, "以单列立题"),
        ("直播服务的成本", 4, 4, 4, 4, 4, "以成本立题"),
        ("流媒体赞助者", 4, 3, 4, 3, 4, "以赞助者立题"),
    ]),
    ("V67.5.4.5", [
        ("赞助不入议程、商业提案被排除", 5, 4, 4, 4, 4, "两项判断明确"),
        ("赞助与议程的界线", 5, 4, 4, 4, 3, "以界线立题"),
        ("商业提案排除的证据", 5, 4, 4, 4, 3, "以证据立题"),
        ("议程独立性的维护", 4, 4, 4, 4, 4, "以维护立题"),
        ("赞助方与议程的接触面", 4, 3, 4, 3, 4, "以接触面立题"),
    ]),
    ("V67.5.4.4", [
        ("二十年组织投入的未计价", 5, 5, 4, 4, 4, "时间与判断可核"),
        ("长期组织者投入的折算", 5, 4, 4, 4, 4, "以折算立题"),
        ("赞助名单不载其值的限度", 5, 4, 4, 4, 4, "以限度立题"),
        ("投入的工时估计", 4, 4, 4, 4, 4, "以估计立题"),
        ("未计价的解释", 4, 3, 4, 3, 4, "以解释立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/5/%'"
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
    with open(f"{BASE}/V67-ch5d.tsv", "w", encoding="utf-8", newline="\n") as fh:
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