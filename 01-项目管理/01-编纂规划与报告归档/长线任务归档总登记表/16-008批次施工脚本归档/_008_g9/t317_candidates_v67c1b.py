"""008-9 T317 标题五候选（V67 第 1 章 1.3—1.4，10 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C1b"

DATA = [
    # 1.3 会议录职能
    ("V67.1.3.1", [
        ("会议录作为成果首发渠道", 5, 4, 5, 4, 4, "职能判断明确"),
        ("会议录的优先发表职能", 5, 4, 4, 4, 4, "以优先立题"),
        ("BSD 组件论文进入公共记录", 5, 4, 4, 4, 4, "以公共记录立题"),
        ("首发与专著的先后", 4, 4, 4, 4, 4, "以先后立题"),
        ("可检索性变化的证据", 4, 3, 4, 3, 4, "以证据立题"),
    ]),
    ("V67.1.3.2", [
        ("1983 年 Sendmail 论文的会议首发", 5, 5, 5, 5, 4, "年份、专名与场合可核"),
        ("4.2BSD 组件论文的会议首发", 5, 5, 4, 4, 4, "版本与首发并列"),
        ("早期实例的地位", 5, 4, 4, 4, 4, "以实例立题"),
        ("论文出处与作者", 4, 5, 4, 4, 4, "以出处立题"),
        ("组件论文的后续", 4, 4, 4, 4, 4, "以后续立题"),
    ]),
    ("V67.1.3.3", [
        ("程序委员会审稿的发表门槛", 5, 5, 5, 4, 4, "机制与判断明确"),
        ("论文评审的程序委员会机制", 5, 4, 4, 4, 4, "以机制立题"),
        ("评审作为技术门槛", 5, 4, 4, 4, 4, "以门槛立题"),
        ("审稿流程的环节", 4, 4, 4, 4, 4, "以环节立题"),
        ("录用率的统计", 4, 3, 4, 3, 4, "以统计立题"),
    ]),
    ("V67.1.3.4", [
        ("选编与专题小册的现存书目", 5, 5, 5, 5, 4, "书目证据可核"),
        ("会议录选编的现存书目", 5, 4, 4, 4, 4, "以书目立题"),
        ("二次结集为专著之说不可核", 5, 5, 4, 4, 4, "以不可核立题"),
        ("USENIX 出版物索引的条目", 4, 5, 4, 4, 4, "以索引立题"),
        ("书目查证的路径", 4, 4, 4, 4, 4, "以路径立题"),
    ]),
    ("V67.1.3.5", [
        ("CSRG 论文的多源刊布路径", 5, 5, 5, 4, 4, "对象与判断明确"),
        ("CSRG 成果的跨会议刊布", 5, 4, 4, 4, 4, "以跨会议立题"),
        ("未见单一首发刊物的证据", 5, 4, 4, 4, 4, "以证据立题"),
        ("论文清单与出处表", 4, 5, 4, 4, 4, "以清单立题"),
        ("多源路径的影响", 4, 3, 4, 3, 4, "以影响立题"),
    ]),
    # 1.4 会议录检索
    ("V67.1.4.1", [
        ("1975 至 2000 年按年度会议的编目", 5, 5, 4, 4, 4, "年代与编目方式可核"),
        ("早期会议录的可检索范围", 5, 4, 4, 4, 4, "以范围立题"),
        ("目录页而非统一索引的检索", 5, 4, 4, 4, 4, "以检索立题"),
        ("目录页的结构", 4, 4, 4, 4, 4, "以结构立题"),
        ("检索工具的演进", 4, 3, 4, 3, 4, "以演进立题"),
    ]),
    ("V67.1.4.2", [
        ("年会与专题会议的分层编目", 5, 5, 4, 4, 4, "分层方式明确"),
        ("编目分层与检索入口", 5, 4, 4, 4, 4, "以入口立题"),
        ("先会议后年份的检索顺序", 5, 4, 4, 4, 4, "以顺序立题"),
        ("会议名称的规范", 4, 5, 4, 4, 4, "以规范立题"),
        ("专题会议清单", 4, 4, 4, 4, 4, "以清单立题"),
    ]),
    ("V67.1.4.3", [
        ("2008 年后的全面开放", 5, 5, 4, 4, 4, "年份���判断可核"),
        ("会员权限与公开取用的分期", 5, 4, 4, 4, 4, "以分期立题"),
        ("取用条件的前后对照", 5, 4, 4, 4, 4, "以对照立题"),
        ("付费墙的形态", 4, 4, 4, 4, 4, "以形态立题"),
        ("开放后的使用统计", 4, 3, 4, 3, 4, "以统计立题"),
    ]),
    ("V67.1.4.4", [
        ("单届会议网站的次级检索面", 5, 5, 4, 4, 4, "定位判断明确"),
        ("会议网站作为次级入口", 5, 4, 4, 4, 4, "以次级立题"),
        ("议程与论文链接的留存", 5, 4, 4, 4, 4, "以留存立题"),
        ("历年站点的存世清单", 4, 5, 4, 4, 4, "以清单立题"),
        ("站点与会议录的关系", 4, 4, 4, 4, 4, "以关系立题"),
    ]),
    ("V67.1.4.5", [
        ("开放获取后会议录与录像并列", 5, 5, 4, 4, 4, "两类载体明确"),
        ("检索路径由付费墙转公开", 5, 4, 4, 4, 4, "以路径立题"),
        ("录像材料的检索", 4, 4, 4, 4, 4, "以录像立题"),
        ("公开页面的组织", 4, 4, 4, 4, 4, "以组织立题"),
        ("旧链接的重定向", 4, 3, 4, 3, 4, "以重定向立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/1/%'"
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
    with open(f"{BASE}/V67-ch1b.tsv", "w", encoding="utf-8", newline="\n") as fh:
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