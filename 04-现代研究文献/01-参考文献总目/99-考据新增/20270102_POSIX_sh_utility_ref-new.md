# sh — POSIX.1-2017（IEEE Std 1003.1-2017）Shell and Utilities 引用卡

- **性质**：The Open Group / IEEE 页面（`https://pubs.opengroup.org/onlinepubs/9699919799/utilities/sh.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b222；source_url 四键查重见考据注）
- **source_url**：<https://pubs.opengroup.org/onlinepubs/9699919799/utilities/sh.html>
- **quote（逐字，2 处）**：
  1. The sh utility is a command language interpreter that shall execute commands read from a command line string, the standard input, or a specified file. The application shall ensure that the commands to be executed are expressed in the language described in Shell Command Language.
  2. If the -i option is present, or if there are no operands and the shell's standard input and standard error are attached to a terminal, the shell is considered to be interactive.
- **考据注**：pubs.opengroup.org 的 POSIX.1-2017 sh 实用程序页（2027-01-02 curl 直取，HTML 段落抽取）；库内 source_url 四键查重未见同 URL（2027-01-02 references_fulltext.duckdb 的 reference 表查重 0 行）。记 DESCRIPTION 的 sh 定义与“命令须以 Shell Command Language 表达”，以及 OPTIONS 中 -i 与终端连接判定交互式的条款。
- **考据日期**：2027-01-02（V60 补证批 b222；official_doc／L3）
