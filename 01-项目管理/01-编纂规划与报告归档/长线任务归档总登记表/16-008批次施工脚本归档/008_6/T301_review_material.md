# 008-6 · T301 V17 第 4 章 claim 精判材料（reviewer_b 盲判用）

## 一、判读对象
本批仅 V17 第 4 章（12 小节，改题后题名）。判读 10 条候选 claim：判落点 target_id、六维 t/e/a/f/p/l、五态 verdict、reason。

## 二、12 小节（target_id / target_uid / thesis）
| target_id | target_uid | 题名 | thesis |
| --- | --- | --- | --- |
| 17.4.1.1 | SS-0003368 | 学位与修业年限 | 北欧学制学位与年限框架，供人物章铺陈 |
| 17.4.1.2 | SS-0003369 | 赫尔辛基大学计算机教学 | 该校计算机教育课程条件，校史与回忆为据 |
| 17.4.1.3 | SS-0003370 | 教学机型的平台更替 | 教学用机从主机转向新平台，时点与课程对应 |
| 17.4.1.4 | SS-0003371 | 学生资助与购机条件 | 学生资助制度影响购机，当事人回忆 |
| 17.4.1.5 | SS-0003372 | 学程错位与工程窗口 | 服役与学业错位，工程起跑窗口 |
| 17.4.1.6 | SS-0003373 | 校方资料中的学制记载 | 学制叙述以校方资料为出处（方法节） |
| 17.4.2.1 | SS-0003374 | 早年、家世与求学起点 | 人物早年行迹以出生与就学为骨架 |
| 17.4.2.2 | SS-0003375 | 从医学到计算机 | 1988 年入学后专业转向，自述见访谈 |
| 17.4.2.3 | SS-0003376 | 首门系统课程 | 首门系统课程带来初遇，本人回忆 |
| 17.4.2.4 | SS-0003377 | 购机与工程起跑 | 1991 年购机是工程起跑节点，自述日期 |
| 17.4.2.5 | SS-0003378 | 家庭与母语环境 | 家庭与母语环境影响，评估克制 |
| 17.4.2.6 | SS-0003379 | 行迹材料的交叉核验 | 行迹叙述以多源互证为准（方法节） |

## 三、六维锚点（quality-rubric v2.1）
- T 主题相符：5=锚定卷核心论题直接相关；4=相关论题可唯一指定小节；3=弱相关或多义(2-3节)；2=仅比较/挪用须论证；1=纯 Linux 无 BSD 钩子或无关
- E 证据充分：5=一手+四层哈希一致+等级达标；4=一手但定位器部分缺失，或高质量二手三源交叉；3=二手可交叉，或哈希一致但等级低；2=单一来源部分可回溯；1=无法回溯
- A 史实准确：5=与一手完全一致；4=准确；3=小误差可修；2=明显误差；1=硬错
- F 格式合规：5=五字段齐备术语合规；4=合规；3=小缺可补；2=缺项多；1=不可修
- P 溯源完整：5=evidence→raw_source→原件四层哈希一致；4=可回溯定位器部分缺失；3=可回溯但层级浅；2=部分可回溯；1=断裂
- L 可填充：5=可唯一落位一小节且主题相符；4=可落位需小调整；3=可落位多义；2=难落位；1=不可填充

## 四、五态守序链（按序判定，命中即止）
1. REJECTED：T<3 或 L<3 或 A<2 或 (F<3 且不可修)
2. QUALIFIED：Q20≥80 且 T≥4 且 E≥4 且 A≥4 且 F≥4 且 P≥4 且 L=5
3. NEEDS_EVIDENCE：非上两态 且 T≥4 且 L≥4 且 (E<4 或 P<4)
4. UNDECIDED：非上三态 且 L=3
5. NEEDS_COMPLETION：其余
Q20 = 5T+5E+3A+3F+2P+2L（满分100）
reason_code ∈ COMPLETE_FIELDS / COMPLETE_CITATION / CORRECT_ACCURACY / REPAIR_PROVENANCE / SPLIT_TARGET

## 五、10 条候选 claim（claim_id | 等级 | 全文 | evidence 摘）
1. CL-4-107 | L4 | Torvalds 自述是"偶然的革命者"，开始 Linux 是因为在电脑上玩耍有乐趣，且当时其他选择不够吸引人。| EV-DB-000907 supporting strong: "The accidental revolutionary started Linux because playing on a computer was fun…"
2. CL-15-1320 | L1 | 据来源不详讲者口述：到 1991 年，Torvalds 决定开发一个 unix-like 系统。| EV-youtube:O9upVbGSBFo:4 supporting: "by 1991 when Torvalds decided he was going to do a unix-like…"
3. CL-RM-031634 | L4 | Sascha Bohnenkamp 转引 Linus Torvalds 1991 年两则 comp.os.minix 原始帖（7 月 3 日问 POSIX 定义、8 月 25 日征求 Minix 改进意见并声明新系统不含 Minix 代码），以证 Linux 与 Minix 之关系 | EV-RM-031634 strong: "From: torvalds@klaava.Helsinki.FI … Newsgroups: comp.os…"
4. CL-RM-498854 | L3 | Torvalds 在 1991-08-25 的 comp.os.minix 公告中自述正在写一个免费操作系统，自陈"只是爱好，不会像 GNU 那样大而专业"，并称项目自 4 月起已在酝酿 | EV-SUP-004842 primary: "I'm doing a (free) operating system (just a hobby, won't be big and professional…"
5. CL-RM-499208 | L4 | 0.01 源码包为单人署名的 10,239 行小规模代码（(C) 1991 Linus Torvalds），物质记录与"个人实验"的定位相合 | EV-SUP-004941 primary: "包内源文件合计 10,239 行（本机统计：C 5,929／H 2,484／汇编 1,464／其他 362）"
6. CL-RM-497664 | L2 | Salus 记 386/486 机上四类系统（含不用 CSRG 代码、由 Torvalds 所写的 Linux）均大量采用 FSF 为近完成 GNU 系统所写程序 | EV-SUP-003488 primary: "All four systems employ many of the programs that the Free Software Foundation…"
7. CL-RM-498082 | L2 | Salus 记 Torvalds 所写 Linux 不用 CSRG 代码亦运行于 386/486 机，接纳的实例面有学术二手为据 | EV-SUP-003885 primary: "Linux, written by Linus Torvalds, also runs on 386/486 machines and uses no CSRG…"
8. CL-RM-064404 | L3 | Linus Torvalds 述 386BSD 与 Linux 起因：因 386BSD 未及时可用才自行开发，非 BSD/SysV 之争 | EV-RM-064404 strong
9. CL-3-00091 | L4 | 1995年10月;login:刊文介绍 SSH：由 Tatu Ylonen 在赫尔辛基理工大学编写的 rlogin/rsh/rcp 安全替代工具… | EV-login:2873:1 strong
10. CL-RM-337539 | L4 | 发帖人 Dag-Erling 以 VRFY 探测芬兰赫尔辛基大学 sendmail 发现欢迎语曾泄露版本号 | EV-RM-337539 strong

## 六、判读要求
对每条输出一行 TSV：claim_id、落点 target_id（落 V17 第 4 章某小节则填；不属本卷填 NONE）、t、e、a、f、p、l、verdict、reason_code、一句理由。
注意：V17 是"Minix 的世界"卷，第 4 章讲芬兰大学制度与 Torvalds 生平行迹；纯 Linux 技术/法律/比较主题不属本卷。
