"""008-9 T317 标题五候选（V45 第 2 章 2.14—2.16，10 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V45C2e"

DATA = [
    # 2.14 架构差异
    ("V45.2.14.1", [
        ("取指与取数陷阱差异用作判定依据", 5, 5, 5, 5, 4, "机制与受益面可核"),
        ("架构陷阱差异的利用", 5, 4, 4, 4, 4, "以利用立题"),
        ("缺执行位平台亦可受益", 5, 4, 4, 4, 4, "以受益面立题"),
        ("陷阱判定的实现", 4, 4, 4, 4, 4, "以实现立题"),
        ("各架构的差异清单", 4, 4, 4, 4, 4, "以清单立题"),
    ]),
    ("V45.2.14.2", [
        ("随判据转入只执行二进制的 loongson", 5, 5, 5, 5, 4, "平台、判据与结果可核"),
        ("loongson 平台转入只执行二进制", 5, 4, 4, 4, 4, "以平台立题"),
        ("后续补入者的批次位置", 5, 4, 4, 4, 4, "以批次立题"),
        ("龙芯平台的架构特征", 4, 4, 4, 4, 4, "以特征立题"),
        ("转入时点与验证", 4, 4, 4, 4, 4, "以验证立题"),
    ]),
    ("V45.2.14.3", [
        ("为匿名映射腾址的 i386 brk 收缩", 5, 5, 5, 4, 4, "平台与手段明确"),
        ("i386 的 brk 区收缩", 5, 4, 4, 4, 4, "以收缩立题"),
        ("brk 预留与匿名映射的争址", 5, 4, 4, 4, 4, "以争址立题"),
        ("地址空间布局的调整表", 4, 4, 4, 4, 4, "以布局表立题"),
        ("收缩的兼容代价", 4, 3, 4, 3, 4, "以代价立题"),
    ]),
    # 2.15 VM 加固
    ("V45.2.15.1", [
        ("拒绝读取未执行页面的 VM 约束", 5, 5, 5, 5, 4, "约束内容明确"),
        ("VM 的不先读后执行约束", 5, 4, 4, 4, 4, "以约束立题"),
        ("与库重链接的补强关系", 5, 4, 4, 4, 4, "以补强立题"),
        ("页面状态机的实现", 4, 4, 4, 4, 4, "以实现立题"),
        ("越界读取的拦截案例", 4, 4, 4, 4, 4, "以案例立题"),
    ]),
    ("V45.2.15.2", [
        ("禁止相关页面写入核心转储的 mmap 标志", 5, 5, 5, 5, 4, "标志与效果可核"),
        ("核心转储的页面隐藏", 5, 4, 4, 4, 4, "以隐藏立题"),
        ("私密数据落盘的防止", 5, 4, 4, 4, 4, "以防止立题"),
        ("标志的命名与语义", 4, 5, 4, 4, 4, "以语义立题"),
        ("转储内容的对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    ("V45.2.15.3", [
        ("6.3 前备妥、随后全架构铺开的 mmap 标志", 5, 5, 5, 4, 4, "时点与范围可核"),
        ("mmap 标志的架构铺开", 5, 4, 4, 4, 4, "以铺开立题"),
        ("准备与推开两阶段", 5, 4, 4, 4, 4, "以两阶段立题"),
        ("标志清单与架构矩阵", 4, 4, 4, 4, 4, "以矩阵立题"),
        ("推行中的兼容问题", 4, 3, 4, 3, 4, "以问题立题"),
    ]),
    # 2.16 随机源
    ("V45.2.16.1", [
        ("按平台实现的共享对象级 cookie", 5, 5, 5, 5, 4, "层次、机制与平台性可核"),
        ("共享对象级的独立 cookie", 5, 4, 4, 4, 4, "以独立立题"),
        ("随机数据段与每对象 cookie", 5, 4, 4, 4, 4, "以数据段立题"),
        ("平台实现的差异", 4, 4, 4, 4, 4, "以差异立题"),
        ("cookie 生成的安全性", 4, 4, 4, 4, 4, "以安全性立题"),
    ]),
    ("V45.2.16.2", [
        ("纳入硬件随机数指令的熵来源", 5, 5, 5, 5, 4, "来源与架构择用可核"),
        ("硬件随机指令的接入", 5, 4, 4, 4, 4, "以接入立题"),
        ("Intel 处理器的指令来源", 5, 5, 4, 4, 4, "厂商与指令可核"),
        ("按架构择用的判据", 4, 4, 4, 4, 4, "以判据立题"),
        ("熵质量评估", 4, 3, 4, 3, 4, "以评估立题"),
    ]),
    ("V45.2.16.3", [
        ("UEFI 随机数协议的启动熵补充", 5, 5, 5, 4, 4, "协议与阶段可核"),
        ("EFI 随机源的启动接入", 5, 4, 4, 4, 4, "以接入立题"),
        ("新式固件平台的服务面", 5, 4, 4, 4, 4, "以服务面立题"),
        ("启动阶段熵的时序", 4, 4, 4, 4, 4, "以时序立题"),
        ("固件差异的处理", 4, 3, 4, 3, 4, "以差异立题"),
    ]),
    ("V45.2.16.4", [
        ("随机数据段的语义底座", 5, 5, 5, 4, 4, "语义与作用明确"),
        ("语义固定后的共同底座", 5, 4, 4, 4, 4, "以固定立题"),
        ("各架构随机化件的统一", 5, 4, 4, 4, 4, "以统一立题"),
        ("数据段的接口定义", 4, 5, 4, 4, 4, "以接口立题"),
        ("语义演进的版本", 4, 4, 4, 4, 4, "以版本立题"),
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
    with open(f"{BASE}/V45-ch2e.tsv", "w", encoding="utf-8", newline="\n") as fh:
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