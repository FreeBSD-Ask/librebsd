# 1BSD READ_ME（ref10942 复用）与 2BSD 通告（ref1994 复用）本批引文卡——1BSD 技术取向域

- **性质 A**：JOY B. Berkeley UNIX Software Tape: 1BSD READ_ME（1977-11-23，TUHS utree 逐字，库内全文块 ftid 1685634）——发行文书自述（L3 官方文档；D1 块锚 ref10942#0）
- **性质 B**：UNIVERSITY OF CALIFORNIA, BERKELEY. 2 BSD: The Second Berkeley Software Distribut（1979 通告，库内全文块 ftid 1685720）——发行通告条款（L3 学术记载〔表定 academic_work〕；D1 块锚 ref1994#1）
- **quote A（磁带构成自述清单；逐字，制表符保留）**（原书"Directory contents"表前五行，制表符分隔，逐字照录）：

```
pi	Pascal translator source
px	Pascal interpreter
pxp	Pascal execution profiler
eyacc	Modified yacc for Pascal
assubs	Assembly stuff for Pascal
```
- **quote B（运行条件自述；逐字）**：The binaries in "ex" will run directly on standard or Berkeley-type version 6 UNIX systems.
- **quote C（文档面自述；逐字）**：Machine readable documentation is included for all programs. The "Pascal User's Manual" and the "Ex reference manual" need a phototypesetter if readable copies are to be produced.
- **quote D（2BSD 协议条款；逐字）**：2. We declare that we will use this software for in-house applications, research and development only. 3. We commit ourselves not to pass the specified software and documentation or parts of it to other parties outside our establishment.
- **考据注**：A＝发行构成以语言工具与编译辅助为主体（2.9.2）；B＝ex 二进制直行于标准／Berkeley 型 v6 系统、软件集合不动系统本体（2.9.3）；C＝全部程序带机读文档、两类手册需照相排版（2.9.6 支点二）；D＝2BSD 协议限定院内使用并禁外传，与 1BSD 免费副本发放（CL-RM-496262）并置为渠道风格（2.9.5）。quotecheck 4/4 逐字命中（空白归一）。
- **绑定通道（8 处，claim 零写入）**：CL-RM-496236／496196→2.9.1；CL-RM-496288→2.9.3；CL-RM-496376／496378→2.9.4；CL-RM-496262／496238→2.9.5／2.9.6——均单宿主 claim 依 §82 绑定通道落第 2 宿主，树锚承源宿主形（ref10864#url／ref1575#url／ref10898#url）；2.9.4 两块同 ref 异锚（ref10864#url／ref10864#2，J73 同文件同 ref 编号规则）。
- **本批落点**：V12.2.9.1—V12.2.9.6 六题（11 块＝4 新 claim＋7 绑定；DOC_MINE）
- **考据日期**：2026-11-29（supp-V12-b077；发行文书自述／L3，通告条款／L3）
