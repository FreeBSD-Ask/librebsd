# 4.2BSD sendmail(8)（sendmail 手册页，TUHS 收录） 引用卡

- **性质**：The Regents of the University of California 页面（`https://www.tuhs.org/cgi-bin/utree.pl?file=4.2BSD/usr/man/man8/sendmail.8`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b237；source_url 四键查重见考据注）
- **source_url**：<https://www.tuhs.org/cgi-bin/utree.pl?file=4.2BSD/usr/man/man8/sendmail.8>
- **quote（逐字，4 处）**：
  1. Sendmail is not intended as a user interface routine; other programs provide user-friendly front ends; sendmail is used only to deliver pre-formatted messages.
  2. With no flags, sendmail reads its standard input up to a control-D or a line with a single dot and sends a copy of the letter found there to all of the addresses listed.
  3. -q[ time ] Processed saved messages in the queue at given intervals. If time is omitted, process the queue once.
  4. -bd Run as a daemon. This requires Berkeley IPC.
- **考据注**：TUHS utree 所载 4.2BSD usr/man/man8/sendmail.8 的 roff 源（TH 行 SENDMAIL 8；文件头 @(#)sendmail.8 4.2 7/28/83）。查重：库内 source_url 零行（既有 ref10842 为 4.4BSD sendmail.8，不同版本；ref10973／11531 为 FreeBSD 现时手册页，不同源）；卡目录与树内 grep 该 URL 0 命中，故新建。引文按 roff 句读渲染（去掉 .B／.I／.BI 等宏与换行，字词未改，同 b224 r2 4.3BSD termcap(5) 先例），不以源码字面充逐字。记：无标志时读标准输入至 control-D 或单点行并投递；不作界面例程、只投递预先格式化报文；-bd 以 Berkeley IPC 为前提；-q 按间隔处理队列；队列目录 /usr/spool/mqueue。
- **考据日期**：2027-01-02（V60 补证批 b237；official_doc／L3）
