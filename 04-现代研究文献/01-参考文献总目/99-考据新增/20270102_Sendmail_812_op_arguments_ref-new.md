# Sendmail Installation and Operation Guide (8.12) — ARGUMENTS 引用卡

- **性质**：Eric Allman 页面（`https://sendmail.org/~ca/email/doc8.12/op-sh-3.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b237；source_url 四键查重见考据注）
- **source_url**：<https://sendmail.org/~ca/email/doc8.12/op-sh-3.html>
- **quote（逐字，1 处）**：
  1. If you allow incoming mail over an IPC connection, you should have a daemon running. This should be set by your /etc/rc file using the -bd flag. The -bd flag and the -q flag may be combined in one call: /usr/sbin/sendmail -bd -q30m
- **考据注**：sendmail.org 所载 8.12 版《Sendmail 安装与操作指南》ARGUMENTS 章（op-sh-3.html；页面注 troff2html v0.21，2001-10-10；指南索引页注 THIS IS OUTDATED）。查重：库内 op-sh-3.html 零行（既有 ref11947 为同指南 op-sh-2.html，不同章），故新建。HTML 抽取后连续空白与换行并作单空格，字词未改（同 b224 r1 先例）。记 §3.2 Daemon Mode：-bd 守护由 /etc/rc 启动，-bd 与 -q 可合并为一次调用，inetd(8) 以 -bs 为替代；记 §3.1 Queue Interval 的 -q 间隔。
- **考据日期**：2027-01-02（V60 补证批 b237；official_doc／L3）
