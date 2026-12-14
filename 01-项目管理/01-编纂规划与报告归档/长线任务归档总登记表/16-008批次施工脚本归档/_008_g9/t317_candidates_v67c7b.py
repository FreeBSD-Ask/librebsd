"""008-9 T317 标题五候选（V67 第 7 章 7.2，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C7b"

DATA = [
    ("V67.7.2.1", [
        ("c2k 加年份缩写的时间编码", 5, 5, 4, 4, 4, "命名规则明确"),
        ("c2k 命名的时间编码", 5, 4, 4, 4, 4, "以命名立题"),
        ("可排序命名的设计", 5, 4, 4, 4, 4, "以设计立题"),
        ("历届命名的序列", 4, 5, 4, 4, 4, "以序列立题"),
        ("缩写的解读方法", 4, 4, 4, 4, 4, "以解读立题"),
    ]),
    ("V67.7.2.2", [
        ("首届完成的 IPv6 与 IPSEC 集成", 5, 5, 5, 4, 4, "两项技术成果可核"),
        ("早期实践的技术产出", 5, 4, 4, 4, 4, "以产出立题"),
        ("网络栈集成的工程过程", 4, 4, 4, 4, 4, "以过程立题"),
        ("IPv6 支持的范围", 4, 4, 4, 4, 4, "以范围立题"),
        ("IPSEC 实现的组件", 4, 4, 4, 4, 4, "以组件立题"),
    ]),
    ("V67.7.2.3", [
        ("限受邀者的参与边界", 5, 4, 4, 4, 4, "边界判断明确"),
        ("邀请制的人员边界", 5, 4, 4, 4, 3, "以邀请立题"),
        ("核心成员掌握的名额", 4, 4, 4, 4, 4, "以核心立题"),
        ("受邀者名单的规模", 4, 5, 4, 4, 3, "以规模立题"),
        ("边界对开放性的影响", 4, 3, 4, 3, 4, "以影响立题"),
    ]),
    ("V67.7.2.4", [
        ("同室集中写码近乎全天候的节律", 5, 4, 4, 4, 4, "两项判断明确"),
        ("房间共处的开发节律", 5, 4, 4, 4, 3, "以节律立题"),
        ("跨时区的接力式参与", 5, 4, 4, 4, 3, "以跨时区立题"),
        ("作息与工作强度的记录", 4, 4, 4, 4, 4, "以记录立题"),
        ("集中写码的产出效率", 4, 3, 4, 3, 4, "以效率立题"),
    ]),
    ("V67.7.2.5", [
        ("延续至 2026 届次的命名传统", 5, 5, 4, 4, 4, "时间跨度可核"),
        ("命名传统的长期延续", 5, 4, 4, 4, 4, "以延续立题"),
        ("未见中断的证据", 5, 4, 4, 4, 4, "以证据立题"),
        ("历届名称年表", 4, 5, 4, 4, 4, "以年表立题"),
        ("传统延续的原因", 4, 3, 4, 3, 4, "以原因立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/7/%'"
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
    with open(f"{BASE}/V67-ch7b.tsv", "w", encoding="utf-8", newline="\n") as fh:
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