# -*- coding: utf-8 -*-
"""008-6 首跑 changelog 写入（id 动态 max+1；entry_order 当日 max+1）。"""
import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
con = duckdb.connect(DB)
mx = con.execute("select max(id) from entries").fetchone()[0]
order = con.execute("select max(entry_order) from entries where date='2026-12-06'").fetchone()[0]
nid, norder = mx + 1, order + 1

summary = ("008-6 首跑（domain_group 6，八卷 V02／V12／V17／V36／V51／V53／V54／V74）："
           "V17 第 4 章 12 节改题五候选择优＋T301 claim 精判（judge 引擎 46 199 条入 _g6，人工双人判读 10 条）；"
           "第三十九件 Rust 版补 status_pre008／title_version 扩展列")

content = (
"按 ykla 2026-12-06 令负责 domain_group6＝008-6。\n"
"【改题批 T121→T317→T311】T121 按卷惰性置空：V17.tsv 加 status_pre008 列存原 final（60 行），第4章12行 status 置空；第1—3章48行保留。"
"T317 五候选择优：V17 第4章 12 节各拟 5 候选（去公式化四式·去『的』·同节平行·8—12字题 7/12≤60%·尾簇无重复），五维 T/C/S/D/R 打分，选中 12 题（T≥4 且 S≥4）："
"学位与修业年限／赫尔辛基大学计算机教学／教学机型的平台更替／学生资助与购机条件／学程错位与工程窗口／校方资料中的学制记载／早年、家世与求学起点／从医学到计算机／首门系统课程／购机与工程起跑／家庭与母语环境／行迹材料的交叉核验；"
"落 _g6.title_candidate 60 行（batch 008-6-t317-v17c4）。T311 落账：V17.tsv 第4章 title→选中题、status=final、旧题靠 git/title_candidate/approvals 留史；"
"target_identity／target_set 第4章12行 title 同步、title_version=2；重签 V17.title.ok＋approvals 三行（supersedes d9e34ac4→2f4e6cf7→ef675c03→f1016ae4）。"
"【claim 精判 T301】claimaudit judge 引擎修两处后跑通 008-6：①无强特征词不再 bail、仍判 v0 已归卷 NEEDS_COMPLETION（V36 42 932 条）；②补 g6 八卷强特征词（V02 同意令/反垄断/出口管制、V12 1BSD/2BSD/3BSD/bill joy、V17 minix/tanenbaum/helsinki/芬兰、V36 freebsd/committer、V51 dragonfly/dillon、V53 横向比较、V54 人物志、V74 史学理论/认识论）。"
"判 46 199 条（来源 NEEDS_COMPLETION 42 932＋UNDECIDED 3 267）入输出库 04-现代研究文献/historical_claims_audit_g6.duckdb 表 slot_assignment_g6（batch 008-6-b001）；"
"五态 NEEDS_COMPLETION 35 437／NEEDS_EVIDENCE 1 856／UNDECIDED 8 904／QUALIFIED 2／REJECTED 0；卷分布 V36 44 207／V51 1 427／V12 221／V17 176／V2 160／V53 4／V54 1／V74 3。"
"V17 第4章另做人工双人盲判（reviewer_a 主会话／reviewer_b 子代理 agent_42477767／adjudicator）：10 条候选（Torvalds 生平＋芬兰制度）裁决 REJECTED 5／UNDECIDED 3／NEEDS_COMPLETION 1／NEEDS_EVIDENCE 1／QUALIFIED 0；"
"裁决要点：V17（Minix 世界1987-1991）与 V18（Linux 形成1991-2026）边界，『开始写 Linux』类落 4.2.4（购机/起跑）需跨卷裁量 T=3，纯 Linux 技术/比较 T≤2 判 REJECTED；10 行覆盖入 _g6（batch 008-6-t301-v17c4），主库不写（各组写本组输出库契约）。\n"
"【T313／T314】无 QUALIFIED → fill_link 零入纲（REJECTED／UNDECIDED／NEEDS_* 零入纲）。T314 四判据（覆盖 10/10＋一致＋可复算 Q20/守序链＋留痕）全 PASS（_g6）。\n"
"【门禁】第三十九件 dbtool audit-title-consistency：V17 相关全 PASS；3 FAIL 全属 V07（B6 长度 5 字／C8b 尾簇依据/分布/对勘×4／H3 20 条 draft 残留）＝008-7 他线，只披露不代改。"
"第三十九件 Rust 移植补口：DESIGN_HDR_EXT 由空改为 [status_pre008, title_version]，表头/行级校验改为『前 10 列==schema＋尾部扩展列⊆白名单』（对齐已退役 Python 版并容纳 008 改题扩展），"
"重编译 dbtool release。第五十件 audit-rust-unsafe PASS（92 .rs unsafe 0，含本轮改的 claimaudit/judge.rs 与 dbtool/audit_title_consistency.rs）。"
"第四十九件 audit-spec-pairing PASS；常备 sync-baseline 零漂移／longline-status PASS（2 过期告警）／audit-gate-registry 0 FAIL／audit-sidecar-backup 零残留／audit-rule-dup 0 FAIL。"
"guard：historical_claims_audit PASS、historical_claims_audit_g6 guard-path PASS。"
"【边界】本批仅 V17 第4章改题＋claim 精判（含 008-6 全卷域 judge 机判 46 199 条）；008-6 余下卷的改题（T121/T317/T311）、疑库（T302）、对账（T303）、入纲填充（T307/T318）待后续章批。"
)

con.execute("INSERT INTO entries (id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,now())",
            [nid, "2026-12-06", norder, summary, content])
print(f"写入 changelog id={nid} order={norder}")
print(con.execute("select id,date,entry_order,substr(summary,1,60) from entries order by id desc limit 2").fetchall())
