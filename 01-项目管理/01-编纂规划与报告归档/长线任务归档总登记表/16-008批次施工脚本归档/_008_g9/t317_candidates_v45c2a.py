"""008-9 T317 标题五候选（V45 第 2 章 2.1—2.3，9 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V45C2a"

DATA = [
    # 2.1 全树审计
    ("V45.2.1.1", [
        ("以逐文件分析为单位的审计覆盖面", 5, 4, 5, 4, 4, "单位与范围明确"),
        ("逐文件分析的覆盖面", 3, 3, 4, 3, 3, "现题，成分未点"),
        ("关键软件成分的覆盖范围", 5, 4, 4, 4, 4, "以范围立题"),
        ("逐文件作业的方法", 4, 4, 4, 4, 4, "以方法立题"),
        ("覆盖率的统计与缺口", 4, 4, 4, 4, 4, "以缺口立题"),
    ]),
    ("V45.2.1.2", [
        ("缺陷遍及全系统、无明显安全区的分布", 5, 5, 5, 4, 4, "判断与方法明确"),
        ("缺陷分布的普遍性", 3, 3, 4, 3, 3, "现题，安全区未点"),
        ("无明显安全区的审计结论", 5, 4, 4, 4, 4, "以结论立题"),
        ("缺陷密度的区域统计", 4, 5, 4, 4, 4, "以密度立题"),
        ("分布不均的成因", 4, 3, 4, 3, 4, "以成因立题"),
    ]),
    ("V45.2.1.3", [
        ("同口径处理内核、库与用户态的全树审计", 5, 5, 5, 5, 4, "三类对象点名"),
        ("内核与用户态的合并审计", 3, 3, 4, 3, 3, "现题，口径未点"),
        ("统一口径下的三类代码", 5, 4, 4, 4, 4, "三类并列"),
        ("合并审计的口径说明", 4, 4, 4, 4, 4, "以说明立题"),
        ("分域审计与全树审计之别", 4, 4, 4, 4, 4, "以区别立题"),
    ]),
    # 2.2 W^X
    ("V45.2.2.1", [
        ("6.0 起默认强制的写执行互斥", 5, 5, 5, 5, 4, "版本、机制与例外可核"),
        ("W^X 的默认强制", 4, 4, 4, 3, 3, "现题，版本未点"),
        ("例外标记与挂载选项的配套", 5, 5, 4, 4, 4, "两项配套措施"),
        ("默认强制的时点", 4, 4, 4, 4, 4, "以时点立题"),
        ("强制后的兼容问题", 4, 3, 4, 3, 4, "以问题立题"),
    ]),
    ("V45.2.2.2", [
        ("Ports 树违例与专用挂载放行", 5, 5, 5, 4, 4, "两处措施并列"),
        ("Ports 树违例与放行挂载", 3, 4, 4, 3, 3, "现题，安装器未点"),
        ("违例程序清单与放行方式", 5, 5, 4, 4, 4, "清单与方式可核"),
        ("安装器的挂载选项", 4, 5, 4, 4, 4, "以选项立题"),
        ("违例的清理进度", 4, 4, 4, 4, 4, "以进度立题"),
    ]),
    ("V45.2.2.3", [
        ("先在四个处理器平台落地的 W^X", 5, 5, 5, 4, 4, "平台数与时间跨度可核"),
        ("W^X 的平台起始", 3, 3, 4, 3, 3, "现题，全平台未点"),
        ("数年后转为全平台默认", 5, 4, 4, 4, 4, "以时间跨度立题"),
        ("四平台的清单", 4, 4, 4, 4, 4, "以清单立题"),
        ("逐平台推进的次序", 4, 4, 4, 4, 4, "以次序立题"),
    ]),
    # 2.3 链接器加固
    ("V45.2.3.1", [
        ("GOT 与 PLT 移出可写区、ld.so 保权", 5, 5, 5, 5, 4, "两表与保权主体可核"),
        ("GOT 与 PLT 的只读区", 5, 5, 4, 4, 4, "以两表立题"),
        ("两张跳转表的保护", 5, 4, 4, 4, 4, "以保护立题"),
        ("ld.so 写权限的例外", 4, 5, 4, 4, 4, "以例外立题"),
        ("链接器加固的技术细节", 4, 4, 4, 4, 4, "以细节立题"),
    ]),
    ("V45.2.3.2", [
        ("3.4 起纳入只读保护的 init 与 fini 段", 5, 5, 5, 5, 4, "版本与两段可核"),
        ("保护范围向构造段延伸", 3, 3, 4, 3, 3, "现题，版本未点"),
        ("构造与析构入口的覆盖", 5, 4, 4, 4, 4, "以入口立题"),
        ("段保护的范围表", 4, 5, 4, 4, 4, "以范围表立题"),
        ("扩展保护的动因", 4, 3, 4, 3, 4, "以动因立题"),
    ]),
    ("V45.2.3.3", [
        ("承担跳转表保护的 ld.so 特权位置", 5, 5, 5, 4, 4, "主体与位置明确"),
        ("动态链接器的特权位置", 3, 3, 4, 3, 3, "现题，署名未点"),
        ("与 W^X 工作同批的署名", 5, 4, 4, 4, 4, "以署名立题"),
        ("作者与批次的对应", 4, 5, 4, 4, 4, "以对应立题"),
        ("ld.so 的权限边界", 4, 4, 4, 4, 4, "以边界立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/45/2/%'"
    ).fetchall()
    con.close()
    uid = {}
    for tu, path in rows:
        p = path.split("/")
        uid[f"V45.{p[2]}.{p[3]}.{p[4]}"] = tu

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
    with open(f"{BASE}/V45-ch2a.tsv", "w", encoding="utf-8", newline="\n") as fh:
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