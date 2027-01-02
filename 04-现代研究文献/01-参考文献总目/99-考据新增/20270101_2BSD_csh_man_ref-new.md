# csh(1) — 2BSD 手册页（UCB，1979-02-24，TUHS 存档） 引用卡

- **性质**：The Regents of the University of California 页面（`https://www.tuhs.org/cgi-bin/utree.pl?file=2BSD/man/csh.u`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b219；source_url 四键查重见考据注）
- **source_url**：<https://www.tuhs.org/cgi-bin/utree.pl?file=2BSD/man/csh.u>
- **quote（逐字，5 处）**：
  1. History substitutions can be used to reintroduce sequences of words from previous commands, possibly performing modifications on these words.
  2. Any input line which contains history substitution is echoed on the terminal before it is executed as it could have been typed without history substitution.
  3. The left hand side of substitutions are not regular expressions in the sense of the editors, but rather strings.
  4. This sequence of words is placed on the command history list and then parsed.
  5. A sequence of pipelines may be executed without waiting for it to terminate by following it with an `&'.
- **考据注**：TUHS 2BSD 源码树 2BSD/man/csh.u 的 nroff 源文（2027-01-01 curl 直取，HTML pre 段抽取）；TH 行作 CSH UCB 2/24/79。库内 source_url 四键查重未见同 URL（10699 为 2BSD 源码树总览页、5814 为 2BSD tar.gz）。记 History substitutions 一节（重新引入词序列、输入行回显、左部为字符串、& 后台执行）；全文未见 Jobs 一节与挂起条款。
- **考据日期**：2027-01-01（V60 补证批 b219；official_doc／L3）
