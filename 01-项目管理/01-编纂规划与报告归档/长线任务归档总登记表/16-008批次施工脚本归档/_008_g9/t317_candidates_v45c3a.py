"""008-9 T317 标题五候选（V45 第 3 章 3.1—3.3，9 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V45C3a"

DATA = [
    # 3.1 特权分离起点
    ("V45.3.1.1", [
        ("预认证阶段的固定 chroot 落点", 5, 5, 5, 4, 4, "阶段与落点明确"),
        ("chroot 目录的固定位置", 4, 4, 4, 3, 3, "现题，隔离未点"),
        ("文件系统视图起于隔离", 5, 4, 4, 4, 4, "以视图立题"),
        ("chroot 目录的建立与权限", 4, 5, 4, 4, 4, "以权限立题"),
        ("预认证环境的最小化", 5, 4, 4, 4, 4, "以最小化立题"),
    ]),
    ("V45.3.1.2", [
        ("降权后由特权子进程代劳的残余操作", 5, 5, 5, 4, 4, "主体与职责明确"),
        ("特权子进程的残余职责", 4, 4, 4, 3, 3, "现题，清单未点"),
        ("残余操作的职责清单", 5, 5, 4, 4, 4, "以清单立题"),
        ("降权与保留的边界", 5, 4, 4, 4, 4, "以边界立题"),
        ("代劳进程的最小化", 4, 4, 4, 4, 4, "以最小化立题"),
    ]),
    ("V45.3.1.3", [
        ("X 服务器与控制台的权限分离转向", 5, 5, 5, 4, 4, "两对象与转向可核"),
        ("图形服务的隔离转向", 5, 4, 4, 4, 4, "以转向立题"),
        ("旧式降权到权限分离的换轨", 5, 4, 4, 4, 4, "以换轨立题"),
        ("控制台权限的再分配", 4, 4, 4, 4, 4, "以再分配立题"),
        ("图形栈隔离的实现", 4, 5, 4, 4, 4, "以实现立题"),
    ]),
    # 3.2 分离模型推广
    ("V45.3.2.1", [
        ("2002 年 3 月提交、随 3.2 发布的 OpenSSH 权限分离", 5, 5, 5, 5, 4, "时间、版本与项目可核"),
        ("分离模型的首个落地", 5, 4, 4, 4, 4, "以首落立题"),
        ("OpenSSH 的权限分离", 5, 5, 4, 4, 4, "以项目立题"),
        ("提交记录与发布时点", 4, 5, 4, 4, 4, "两项可核"),
        ("分离设计的动机", 4, 3, 4, 3, 4, "以动机立题"),
    ]),
    ("V45.3.2.2", [
        ("3.2 起默认生效、不再由选项开启", 5, 5, 5, 4, 4, "版本与方式可核"),
        ("默认启用的版本节点", 4, 4, 4, 3, 3, "现题，选项未点"),
        ("选项开启到默认的转变", 5, 4, 4, 4, 4, "以转变立题"),
        ("配置项的前后对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("默认化后的兼容处理", 4, 4, 4, 4, 4, "以兼容立题"),
    ]),
    ("V45.3.2.3", [
        ("系统日志守护进程采用同一分离模型", 5, 5, 5, 4, 4, "主体与扩展可核"),
        ("守护进程的第二例", 4, 4, 4, 3, 3, "现题，模型未点"),
        ("单程序到通用范式的扩展", 5, 4, 4, 4, 4, "以扩展立题"),
        ("syslogd 的分离改造", 5, 5, 4, 4, 4, "以专名为题"),
        ("范式扩散的路径", 4, 4, 4, 4, 4, "以扩散立题"),
    ]),
    # 3.3 通信收敛
    ("V45.3.3.1", [
        ("根权限动作前置后立即弃权的安排", 5, 5, 5, 4, 4, "两步顺序明确"),
        ("早期弃权的操作安排", 4, 3, 4, 3, 3, "现题，前置未点"),
        ("前置与弃权两步骤", 5, 4, 4, 4, 4, "两步骤并列"),
        ("保留 setuid 的程序清单", 5, 5, 4, 4, 4, "以清单立题"),
        ("弃权时机的风险", 4, 3, 4, 3, 4, "以风��立题"),
    ]),
    ("V45.3.3.2", [
        ("反复修补后压缩的两进程通信", 5, 5, 5, 4, 4, "对象与结果明确"),
        ("特权与无权的通信收敛", 5, 4, 4, 4, 4, "以收敛立题"),
        ("通信通道的修补记录", 5, 5, 4, 4, 4, "以记录立题"),
        ("信息交换量的压缩", 4, 4, 4, 4, 4, "以压缩立题"),
        ("通道协议的演进", 4, 4, 4, 4, 4, "以演进立题"),
    ]),
    ("V45.3.3.3", [
        ("以套接字与主进程传日志的 chroot 内改造", 5, 5, 5, 5, 4, "机制与两方明确"),
        ("chroot 内的日志桥梁", 5, 4, 4, 4, 4, "以桥梁立题"),
        ("日志设备的移除", 5, 4, 4, 4, 4, "以移除立题"),
        ("预认证日志路径的改造", 5, 5, 4, 4, 4, "以路径立题"),
        ("套接字通信的实现", 4, 4, 4, 4, 4, "以实现立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/45/3/%'"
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
    with open(f"{BASE}/V45-ch3a.tsv", "w", encoding="utf-8", newline="\n") as fh:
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