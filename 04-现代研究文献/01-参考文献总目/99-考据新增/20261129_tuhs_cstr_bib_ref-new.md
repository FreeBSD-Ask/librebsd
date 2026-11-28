# 考据快照：TUHS 镜像“cstr.bib”（CSTR 全集合 bib 目录）

- URL：https://www.tuhs.org/Archive/Documentation/TechReports/Bell_Labs/CSTRs/cstr.bib
- 访问日：2026-11-29（curl 直取原文件，36 510 字节，2017-08-18 时戳；逐字录入）
- 定性：Bell Labs CSTR 全集合的 bib 式清单本体（TUHS 存档件）——目录级一手清单（L3／D2）。
- 著录：Bell Labs Computing Science Research Center. cstr.bib（CSTR 全集合目录，TUHS 存档件）[EB/OL]. [2026-11-29]. https://www.tuhs.org/Archive/Documentation/TechReports/Bell_Labs/CSTRs/cstr.bib.

## 逐字摘录（代表记录，码围栏保逐字）

```
%cstr 8
%keyword CSTR OBS
%report Comp. Sci. Tech. Rep. No. 8
%author S. C. Johnson
%author B. W. Kernighan
%title The Programming Language B
%date January 1973
%type techreport obsolete
```

```
%cstr 1
%author S. Lin
%author B. W. Kernighan
%title A Heuristic Algorithm for the Traveling Salesman Problem
%report Comp. Sci. Tech. Rep. No. 1
%date April 1972
%tm TM 71-1274-2, 71-1273-2
```

```
%cstr 31
%keyword CSTR OBS
%report Comp. Sci. Tech. Rep. No. 31
%author D. M. Ritchie
%author B. W. Kernighan
%author M. E. Lesk
%title The C Programming Language
%date October 1975
```

## 实测统计（2026-11-29 对本文件计数）

- 条目：`%cstr` 记录 164 条，编号 #1—#164 连续、无缺号无重号；其中 #69 头行编号为空（文件格式瑕疵），由其 %report 行补正为 No. 69；逐条含 %title，绝大多数含 %author／%report／%date。
- 交叉号：110 条带 `%tm`（Technical Memorandum 交叉号），74 条带 `CSTR OBS`／obsolete 标记。
- 题材分布（**关键词计数法**，规则见下）：语言／文本处理／编程工具类 40 条（含 M6、B、C、Yacc、Lex、Ratfor、AWK、SED、Tbl、PIC、TROFF、C++、EFL、GRAP、CHEM、AMPL、Newsqueak、sam 等）；UNIX／系统类 12 条（含 UNIX Shell 入门、4.2BSD TCP/IP 弱点、Research UNIX Reader、IX Multilevel Secure OS 等，与前者交叉 2 条）；数值数学类 32 条。
- 关键词计数规则：语言工具类正则＝language／compiler／grammar／parser／yacc／lex／typesetting／troff／nroff／eqn／tbl／preprocessor／macro processor／editor／editing／formatter／spelling／awk／sed／font／phototypesetting／typography／programming／processor（词边界）；系统类＝operating system／UNIX／time-sharing／shell／portable 等（词边界）；数值类＝numerical／quadrature／differential／equation／matrix／splines／floating／optimization 等（词边界）。计数为派生统计，非原文数字。

## 用途

- 承载 3.1.3 的分布可统计面：164 条连续编号、字段齐备；语言与文本工具类为最大单一家族（40），系统类次之（12），数值类（32）再之；110 条带 %tm 交叉号佐证早期文稿多以 Technical Memorandum 流传。
- #8（B 语言）与 #31（C 语言，Ritchie／Kernighan／Lesk）记录为系统与语言题材的代表 specimen。

## 披露

- bib 条目内嵌 troff 转义（如 Q\s-2ED\s0、\(em、\f2），摘录记录避开含转义字段；#1 记录含两条 %title（报告题＋期刊转载题），为原清单固有形态。
- 题名“系统与语言两类构成题材主体”的“主体”按最大单一家族解可立（52＞32）；按过半解不立（52／164 约三成）——留改题复核注记。
- 计数以本卡存档的文件副本为准；TUHS 原件如更新，统计应重算。
