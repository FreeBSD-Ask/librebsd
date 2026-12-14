"""V06 P1 triage 结果表（2026-12-08）：89 条 V-006 卷级 supported claim 逐条归节。

assign 值：
- V06.x.y.z  → 该 skeleton 小节的候选（按内容判读，非机判）
- filled:<节号> → 该小节已 filled，材料作补充候选
- none → 与本卷主题无涉或仅会议杂项/技术细节，不入纲
"""

import csv

ASSIGN = {
    # 3.1 课程建制
    "CL-21-03108": ("V06.3.1.1", "1974 多伦多大学并发语言教学，UNIX 进课堂的动因实例"),
    "CL-RM-499428": ("V06.3.1.1", "创设大学立法明文列教授职，课程骨架的法定来源"),
    "CL-RM-459888": ("V06.3.1.2", "lcc 仅限个人研究教学用途，教育许可约束实例"),
    "CL-RM-040768": ("V06.3.1.4", "学位取决于考试成绩而非掌握程度，汇编课五个程序值一次考试分"),
    "CL-RM-148248": ("V06.3.1.4", "课程项目需新增 setacl 等三系统调用，学生作业形态"),
    # 3.2 教材
    "CL-RM-499398": ("V06.3.2.5", "西语课程文《用 Minix 学习对称多处理》，教学影响的地域扩散"),
    # 3.3 实验与机时
    "CL-RM-033418": ("V06.3.3.2", "教学机停机两次、月均负载 5++、峰值 50（原 SS 级已判）"),
    "CL-RM-041318": ("V06.3.3.4", "shell 选型征询（原 SS 级落 3.3.2，内容更近平台裁剪，建议改宿）"),
    "CL-RM-423308": ("V06.3.3.1", "教 mount(8) 改用 nmount，以源码改动为教学对象"),
    "CL-RM-495028": ("V06.3.3.3", "11/70 装就后先装 V6 研究性装调，先于教学排程"),
    "CL-RM-401478": ("V06.3.3.4", "课程服务器以教师 UID 运行、apache 目录 700 的部署"),
    "CL-RM-034958": ("V06.3.3.4", "哑终端锁主机、教学生 cpio 备份，单用户重启得 root"),
    "CL-RM-378928": ("V06.3.3.4", "课程赶时间改用 Sun，实验平台取舍"),
    # 已 filled 小节：补充候选
    "CL-1-00498": ("filled:1.1", "1980 初 USENIX 首聘带薪兼职职员，办公在洛克菲勒大学"),
    "CL-RM-020018": ("filled:1.1", "USENIX 官方自我简介：1975 年创立、;login: 双月刊等"),
    "CL-4-00178": ("filled:1.2", "1976-12 采纳 Yale Shell 为用户组标准程序"),
    "CL-RM-013848": ("filled:1.2", "cpio 为某期 USENIX 磁带归档格式"),
    "CL-RM-030818": ("filled:1.2", "已向 USENIX 提交支持 RCS 的改版 make"),
    "CL-RM-011668": ("filled:2.4", "USENIX 冬季会与 UniForum 同城共享商展"),
    "CL-RM-013778": ("filled:2.4", "1982 冬季会预公告与征稿"),
    "CL-RM-018038": ("filled:2.4", "OSF 在 USENIX/UniForum 的“BOF”实为讲座之争"),
    "CL-RM-024808": ("filled:2.4", "1984 盐湖城 USENIX 与软件工具组大会议程"),
    "CL-RM-026998": ("filled:2.4", "八三年夏季会议录载 ksh 论文"),
    "CL-RM-045758": ("filled:2.4", "pax 论文：POSIX 版 tar 与 cpio 替代"),
    "CL-RM-018098": ("filled:2.2", "达拉斯 USENIX 筹备期对会议成本的抱怨"),
    "CL-RM-018208": ("filled:2.2", "拨号邮件中继设施 RFP"),
    "CL-RM-019758": ("filled:2.2", "Women's BOF 与女性午餐安排"),
    "CL-RM-019938": ("filled:2.5", "会员问卷首列反对软件专利的经费方向"),
    "CL-RM-019998": ("filled:2.5", "Bellovin 软件专利寒蝉效应论"),
    "CL-RM-031588": ("filled:2.5", "USENIX 标准报告 POSIX.1"),
    "CL-RM-031598": ("filled:2.5", "USENIX 标准报告 POSIX 一致性测试"),
    "CL-RM-031608": ("filled:2.5", "PASC 参与度下降、完成 27 项标准"),
    "CL-RM-036078": ("filled:2.5", "POSIX.0 会议亲述"),
    "CL-RM-036138": ("filled:2.5", "WG15 轮廓协调组会议亲述"),
    "CL-RM-041488": ("filled:2.5", "IEEE 1003.3 测试方法报告"),
    "CL-RM-041578": ("filled:2.5", "IEEE 1003.0 POSIX 指南报告"),
    "CL-RM-045158": ("filled:2.5", "USENIX 自 1986 年起派机构代表参与 IEEE P1003"),
    "CL-RM-045198": ("filled:2.5", "POSIX 信号替代方案讨论"),
    "CL-16-00068": ("filled:2.5", "Windows NT POSIX 子系统合规之争"),
    "CL-16-00078": ("filled:2.5", "IEEE P1003 误读竞赛经 ;login: 发起"),
    "CL-1-00128": ("filled:2.5", "WEIRDNIX 栏目对 POSIX 1003.1 的批评（正文为目录噪声，边缘）"),
    "CL-1-00278": ("filled:2.2", "1994 UniForum 与 SAGE 联合研讨班"),
    "CL-2-00158": ("filled:2.2", "SAGE 系统管理员组织支持模式之争"),
    "CL-2-00168": ("filled:2.4", "1995 USENIX 会议报道：AFS／RAMA／Schneier"),
    "CL-2-00198": ("filled:2.4", "首届电子商务研讨会"),
    "CL-2-00218": ("filled:2.4", "Pentium FDIV 与 USENIX 主席表态"),
    "CL-2-00268": ("filled:2.4", "tcp_wrappers 生产部署"),
    "CL-2-00418": ("filled:2.4", "1998 座谈会：集群计算"),
    "CL-2-00438": ("filled:2.4", "SAGE 就管制立法与倡导职能的内部辩论"),
    "CL-2-00448": ("filled:2.4", "Region Trap Library 论文"),
    "CL-2-00468": ("filled:2.4", "SAGE 行业目标转向"),
    "CL-2-00518": ("filled:2.4", "SAGE 职业分析项目"),
    "CL-2-00548": ("filled:2.4", "数字经济专题组：知识产权扩张"),
    "CL-2-00558": ("filled:2.4", "i18n 标准路线之争"),
    "CL-2-00578": ("filled:2.4", "libsafe／libverify 论文"),
    "CL-2-00598": ("filled:2.4", "Dan Geer 对网络安全战略草案的回应"),
    "CL-3-00108": ("filled:2.4", "DDoS 攻击工具的系统梳理"),
    "CL-RM-010048": ("filled:2.4", "USENIX 提醒 PDP-11 与 VAX 长整数字序相反"),
    "CL-RM-027718": ("filled:2.4", "Dan Klein 实测 CISC 指令比例"),
    "CL-RM-028688": ("filled:2.4", "socket→TPI 而非 TLI 的澄清"),
    "CL-RM-031308": ("filled:2.4", "O'Reilly 光盘在波士顿 Usenix 展出"),
    "CL-RM-071198": ("filled:2.4", "Dallas USENIX 能力机制讨论"),
    "CL-RM-076538": ("filled:2.4", "AT&T BOF：region 机制被 VM 取代"),
    "CL-RM-085598": ("filled:2.4", "可变权进程模型论文"),
    "CL-RM-089168": ("filled:2.4", "密码机十五天破解全小写口令"),
    "CL-RM-236048": ("filled:2.4", "1993 冬季 USENIX 的 LFS 论文"),
    "CL-RM-281528": ("filled:2.4", "StackGuard 演讲后的提问"),
    "CL-RM-298688": ("filled:2.4", "ALTQ 用户态 ppp 快照"),
    "CL-RM-322118": ("filled:2.4", "Seltzer USENIX 2000 论文"),
    "CL-RM-322168": ("filled:2.4", "FreeNIX 2002 投稿截止提醒"),
    "CL-RM-387678": ("filled:2.4", "Tcl/Tk BOF 与源码树替换建议"),
    "CL-21-00898": ("filled:2.4", "1992 冬季会 Perl 诗人诗集展示"),
    "CL-RM-018118": ("filled:2.4", "1985 丹佛教程演讲者征集"),
    "CL-RM-018198": ("filled:2.4", "1988 春询问下届排期"),
    "CL-RM-018218": ("none", "会后露营路线，非史料"),
    "CL-RM-196378": ("filled:2.4", "BoF 位置"),
    "CL-RM-258208": ("filled:2.4", "OS QA 志愿者无人应募"),
    "CL-RM-020008": ("filled:1.1", "UUNET/PSI 纠纷与董事利益冲突质疑"),
    "CL-RM-031608_x": ("none", ""),
}

NONE = [
    "CL-1-00288", "CL-1-00398", "CL-2-00448", "CL-RM-044038", "CL-RM-037908",
    "CL-21-01818", "CL-21-00108", "CL-21-00898", "CL-RM-040968", "CL-RM-408418",
    "CL-RM-242818", "CL-RM-496838", "CL-RM-497428", "CL-RM-499538", "CL-4-00178",
]


def main():
    rows = []
    with open("script/008_8/triage_v006.tsv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            cid = r["claim_id"]
            a = ASSIGN.get(cid)
            if a is None:
                a = ("none", "与 V06 主题无涉或无判别性" if cid in NONE else "会议杂项／技术细节，不入纲")
            rows.append((cid, a[0], a[1], r["evidence_level"], r["sdb"], r["pk"]))
    out = "specs/008-claim-doubt-evidence-base/wave1/008-8-V06-P1triage-20261208.tsv"
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("claim_id\tassign\tnote\tevidence_level\tsource_db\tlocal_pk\n")
        for row in rows:
            fh.write("\t".join(row) + "\n")
    from collections import Counter
    c = Counter(r[1] for r in rows)
    print("rows", len(rows))
    for k, v in sorted(c.items()):
        print(k, v)


if __name__ == "__main__":
    main()
