"""008-9 T317 标题五候选（V67 第 4 章 4.5，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C4e"

DATA = [
    ("V67.4.5.1", [
        ("整册论文集 PDF 的免费下载", 5, 5, 4, 4, 4, "对象与形式明确"),
        ("整册论文集的免费下载", 5, 4, 4, 4, 4, "以整册立题"),
        ("不设收费墙的开放政策", 5, 4, 4, 4, 4, "以收费墙立题"),
        ("下载入口与文件规格", 4, 5, 4, 4, 4, "以规格立题"),
        ("免费政策的由来", 4, 3, 4, 3, 4, "以由来立题"),
    ]),
    ("V67.4.5.2", [
        ("逐篇 PDF 与 DOI 的登记", 5, 5, 4, 4, 4, "两项标识明确"),
        ("逐篇 DOI 的登记方式", 5, 4, 4, 4, 4, "以登记立题"),
        ("议程页的链接结构", 5, 4, 4, 4, 4, "以结构立题"),
        ("DOI 前缀与注册机构", 4, 5, 4, 4, 4, "以注册立题"),
        ("引用可定位的验证", 4, 4, 4, 4, 4, "以验证立题"),
    ]),
    ("V67.4.5.3", [
        ("注册费含印刷论文集、电子版另公开", 5, 4, 4, 4, 4, "两项安排明确"),
        ("纸质论文集与注册包", 5, 4, 4, 4, 3, "以注册包立题"),
        ("电子版另行公开的渠道", 5, 4, 4, 4, 3, "以渠道立题"),
        ("注册包的内容清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("纸质与电子的取舍", 4, 3, 4, 3, 4, "以取舍立题"),
    ]),
    ("V67.4.5.4", [
        ("免费公开的成本承担与赞助依赖", 5, 5, 4, 4, 4, "两项判断明确"),
        ("免费模式的资金压力与赞助依赖", 5, 4, 4, 4, 4, "以资金立题"),
        ("未见外部补贴说明的限度", 5, 4, 4, 4, 4, "以限度立题"),
        ("成本项的分项估计", 4, 4, 4, 4, 4, "以分项立题"),
        ("赞助来源的调查", 4, 5, 4, 4, 4, "以调查立题"),
    ]),
    ("V67.4.5.5", [
        ("papers.freebsd.org 实测 502 与镜像未核", 5, 5, 4, 5, 4, "实测结果与限度可核"),
        ("论文站的取回阻断", 5, 4, 4, 4, 4, "以实测立题"),
        ("按届镜像之说的不可核", 5, 5, 4, 4, 4, "以不可核立题"),
        ("文档树与幻灯片的间接引用", 5, 5, 4, 4, 4, "以间接立题"),
        ("站点恢复后的复核计划", 4, 3, 4, 3, 4, "以复核立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/4/%'"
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
    with open(f"{BASE}/V67-ch4e.tsv", "w", encoding="utf-8", newline="\n") as fh:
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