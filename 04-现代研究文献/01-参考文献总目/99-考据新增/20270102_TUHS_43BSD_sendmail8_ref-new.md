# 4.3BSD sendmail(8)（邮件传输代理手册页源，TUHS 收录） 引用卡

- **性质**：The Regents of the University of California 页面（`https://www.tuhs.org/cgi-bin/utree.pl?file=4.3BSD/usr/man/man8/sendmail.8`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b236；source_url 四键查重见考据注）
- **source_url**：<https://www.tuhs.org/cgi-bin/utree.pl?file=4.3BSD/usr/man/man8/sendmail.8>
- **quote（逐字，6 处）**：
  1. .\"	@(#)sendmail.8	6.2 (Berkeley) 5/22/86
.\"
.\"	@(#)sendmail.8	4.2		7/28/83
  2. Local addresses are looked up in a file
and aliased appropriately.
Aliasing can be prevented by preceding the address
with a backslash.
  3. In aliases,
the first character of a name may be
a vertical bar to cause interpretation of
the rest of the name as a command
to pipe the mail to.
  4. Always instantiate the queue file,
even under circumstances where it is not strictly necessary.
This provides safety against system crashes during delivery.
  5. reads its standard input
up to an end-of-file
or a line consisting only of a single dot
and sends a copy of the message found there
to all of the addresses listed.
  6. Set the timeout on undelivered messages in the queue to the specified time.
After delivery has failed
(e.g., because of a host being down)
for this amount of time,
failed messages will be returned to the sender.
The default is three days.
- **考据注**：本件是 TUHS utree 所收 4.3BSD 手册页树中 sendmail(8) 的 roff 源（usr/man/man8/sendmail.8）。查重：库内 sendmail(8) 有 FreeBSD 版（ref10973／ref11531）与 4.4BSD 版（ref10842），4.3BSD 版 0 命中；卡目录、specs 与树内 grep 该 URL 0 命中（apply 时按 sha256／source_url 二次查重）。页首修订行记 sendmail.8 6.2（Berkeley，5/22/86）与 4.2（7/28/83）；正文记本地地址查表别名化与反斜杠、竖线管道别名、:include:、-q[time] 队列间隔、选项 s 实例化队列文件、选项 T 队列时限（默认三天）、以 newaliases／mailq 调用等。引文照录 roff 源文行（.PP／.TP 等宏行不入引）。
- **考据日期**：2027-01-02（V60 补证批 b236；official_doc／L3）
