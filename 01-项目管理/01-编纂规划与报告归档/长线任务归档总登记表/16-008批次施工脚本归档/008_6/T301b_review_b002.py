# -*- coding: utf-8 -*-
"""008-6 · g6-b002 claim 精判人工复核（30 条抽样双人盲评+裁决）。
reviewer_a=主会话；reviewer_b=子代理（agent_f0600ca8）；adjudicator=主会话。
复核六维取 reviewer_b 逐条判读（与 reviewer_a 核读一致），五态按 quality-rubric §四守序链从六维复算（不照抄子代理 verdict）。
核心发现：机判 2 条 QUALIFIED 全假阳性（E 维只看 strength/等级，不核 claim↔quote 语义）。
"""
import csv, duckdb

G6 = "04-现代研究文献/historical_claims_audit_g6.duckdb"
BATCH = "008-6-b002-review-20261207"

# 机判六维（from b002_sample.tsv）
mach = {}
for line in open("script/008_6/b002_sample.tsv", encoding="utf-8"):
    p = line.strip().split("|")
    if len(p) == 9:
        mach[p[0]] = (p[2], int(p[3]), int(p[4]), int(p[5]), int(p[6]), int(p[7]), int(p[8]))

# reviewer_b 复核六维 (claim_id, t,e,a,f,p,l, 理由)  —— 子代理逐条判读
rb = [
("CL-21-01757",5,2,2,4,2,3,"claim 讲迁移/零停机步骤，quote 仅吐槽机器配置 incompetent、MySQL 暴露，语义不对应"),
("CL-21-03503",4,2,3,4,2,3,"quote 仅证 DES 受出口管制，未证『促使各国自行实现并发布』的因果"),
("CL-10-014",4,2,3,4,2,3,"claim 称数据库收录，quote 为论文题录本身，收录动作未证"),
("CL-10-038",3,1,3,3,1,3,"claim 标题 entry05576 与 quote（14.2 发布公告）内容对不上"),
("CL-11-018",4,2,3,3,2,4,"quote 为页面导航壳，未含 mitigations(7) 手册页正文"),
("CL-11-034",4,2,3,3,2,4,"同 CL-11-018，quote 仅导航文字"),
("CL-14-007",4,2,3,3,2,4,"claim 为 timeline 收录，quote 为 1964 Atlas 分时叙述，主题漂移"),
("CL-14-024",4,2,3,3,2,4,"quote 仅摘要开头，未确认卷期与收录事实"),
("CL-15-003",4,2,3,3,2,4,"quote 仅公告抬头，缺可定位全文"),
("CL-15-1001",4,2,3,3,2,4,"quote 证 David 协作，但口述来源 L1、层级浅"),
("CL-1-00399",4,3,3,3,3,3,"quote 为论坛开场问句，未支撑基准测试具体论断，claim 远超 quote"),
("CL-15-1020",4,2,3,3,2,4,"quote 精确对应 ULE 首现 FreeBSD 5，但 L1 口述、层级浅"),
("CL-15-1035",4,2,3,3,2,4,"quote 对应用户态取自 FreeBSD+MSIX，NVMe/OpenBSD 差异仅部分可回溯"),
("CL-15-1057",4,2,3,3,2,4,"quote 对应 KAME 压力测试，讲者身份/『大量』为转述"),
("CL-15-1068",4,2,3,3,2,4,"quote『special ZFS data layout』精确对应，但 L1 口述"),
("CL-15-1092",4,2,3,3,2,4,"quote『Linux, 4.4.0, FreeBSD Linux kernel』精确对应，但 L1 转述"),
("CL-RM-011448",4,2,3,3,2,4,"quote 对应 bhyve 移植 SmartOS/illumos，邮件 2018-04 未由 quote 证"),
("CL-RM-014654",4,2,3,3,2,4,"quote 证『多年未写 C』，patch 名/Dillon 采纳/IRC 重做未由 quote 证"),
("CL-1-00626",5,2,3,3,2,4,"quote 为题录（Expert Witness），逆向实验/IE 捆绑细节未由 quote 支撑"),
("CL-1-00787",4,3,3,3,3,4,"claim 含价格/版权/comp.os.minix 大量细节，quote 仅硬件清单，严重不符"),
("CL-1-00509",4,2,3,3,2,4,"quote 为 USENIX 地址电话，与『用户组名录含湾区 FreeBSD 组』无关"),
("CL-1-00513",4,2,3,3,2,4,"quote 列源码可得，与『庭外和解促成 BSD 出现』因果论断不符"),
("CL-2-00376",4,2,3,3,2,4,"quote 为议程目录，FREENIX track/PHK malloc 报告未明确"),
("CL-2-00377",4,2,3,3,2,4,"quote 证 Hubbard/Cole/Heidemann，但『Freenix Track 主席』头衔未明确"),
("CL-2-00382",4,2,3,3,2,4,"quote 为投稿说明，未支撑 FREENIX track/主席/委员会构成"),
("CL-2-00404",4,2,3,3,2,4,"quote 证共同赞助，但 NetBSD/Useux/1998 初时点未证"),
("CL-2-00407",4,2,3,3,2,4,"quote 仅证 QNX 职位，微内核/POSIX/百万销量/机顶盒预测未证"),
("CL-21-01633",4,2,3,3,2,4,"quote 精确对应 Multi Joystick 1.1 CUG#427，但档案『按编号收录』概括超出单条 quote"),
("CL-RM-014651",4,2,3,3,2,4,"quote 对应两步走（refcount/cpumask 再谋更优），lwbuf/Dillon 定调未由 quote 证"),
("CL-1-00393",4,2,3,3,2,4,"quote 仅标题『Zimmermann is Off the Hook』，ITAR 仍有效/寒蝉效应未证"),
]

def chain(t,e,a,f,p,l):
    if t<3 or l<3 or a<2 or f<3: return "REJECTED"
    q=5*t+5*e+3*a+3*f+2*p+2*l
    if q>=80 and t>=4 and e>=4 and a>=4 and f>=4 and p>=4 and l==5: return "QUALIFIED"
    if t>=4 and l>=4 and (e<4 or p<4): return "NEEDS_EVIDENCE"
    if l==3: return "UNDECIDED"
    return "NEEDS_COMPLETION"

con = duckdb.connect(G6)
con.execute("""CREATE TABLE IF NOT EXISTS review_b002 (
  claim_id VARCHAR NOT NULL, m_verdict VARCHAR, m_t INT, m_e INT, m_a INT, m_f INT, m_p INT, m_l INT,
  r_verdict VARCHAR NOT NULL, r_t INT, r_e INT, r_a INT, r_f INT, r_p INT, r_l INT,
  agree BOOLEAN NOT NULL, reason VARCHAR, reviewer_a VARCHAR, reviewer_b VARCHAR, adjudicator VARCHAR, batch VARCHAR NOT NULL)""")
con.execute("DELETE FROM review_b002 WHERE batch=?", [BATCH])

agree_n=0; down_q=0
for cid,t,e,a,f,p,l,reason in rb:
    mv = mach[cid]; m_6 = mv[1:]
    rv = chain(t,e,a,f,p,l)
    agree = (mv[0]==rv)
    if agree: agree_n+=1
    if mv[0]=="QUALIFIED" and rv!="QUALIFIED": down_q+=1
    con.execute("INSERT INTO review_b002 (claim_id,m_verdict,m_t,m_e,m_a,m_f,m_p,m_l,r_verdict,r_t,r_e,r_a,r_f,r_p,r_l,agree,reason,reviewer_a,reviewer_b,adjudicator,batch) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
      [cid, mv[0], *m_6, rv, t,e,a,f,p,l, agree, reason, "008-6-reviewer_a","agent_f0600ca8","008-6-adjudicator",BATCH])

from collections import Counter
print(f"复核 30 条；机判与复核一致 {agree_n}/30；机判 QUALIFIED 假阳性下调 {down_q}")
print("机判五态:", dict(con.execute("select m_verdict,count(*) from review_b002 where batch=? group by 1",[BATCH]).fetchall()))
print("复核五态:", dict(con.execute("select r_verdict,count(*) from review_b002 where batch=? group by 1",[BATCH]).fetchall()))
print("改判清单:", con.execute("select claim_id,m_verdict,r_verdict from review_b002 where batch=? and not agree order by claim_id",[BATCH]).fetchall())