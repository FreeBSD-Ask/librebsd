# 4.3BSD aliases(5)（sendmail 别名文件手册页源，TUHS 收录） 引用卡

- **性质**：The Regents of the University of California 页面（`https://www.tuhs.org/cgi-bin/utree.pl?file=4.3BSD/usr/man/man5/aliases.5`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b236；source_url 四键查重见考据注）
- **source_url**：<https://www.tuhs.org/cgi-bin/utree.pl?file=4.3BSD/usr/man/man5/aliases.5>
- **quote（逐字，3 处）**：
  1. After aliasing has been done, local and valid recipients who have a
``.forward'' file in their home directory have messages forwarded to the
list of users defined in that file.
  2. Aliasing occurs only on local names.
Loops can not occur, since no message will be sent to any person more than once.
  3. .\"	@(#)aliases.5	6.1 (Berkeley) 5/15/85
- **考据注**：本件是 TUHS utree 所收 4.3BSD 手册页树中 aliases(5) 的 roff 源（usr/man/man5/aliases.5）。查重：库内 aliases(5) 0 命中；卡目录、specs 与树内 grep 该 URL 0 命中。页首修订行记 aliases.5 6.1（Berkeley，5/15/85）；正文记别名文件格式、别名只在本地名上发生、别名后按 “.forward” 转发、别名信息经 newaliases(1) 排为二进制 aliases.dir／aliases.pag、dbm(3X) 约 1000 字节之限与 chaining。引文照录 roff 源文行。
- **考据日期**：2027-01-02（V60 补证批 b236；official_doc／L3）
