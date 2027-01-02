# 4.4BSD cron.8：cron - clock daemon（TUHS utree 收录 roff 源） 引用卡

- **性质**：The Regents of the University of California 页面（`https://www.tuhs.org/cgi-bin/utree.pl?file=4.4BSD/usr/src/usr.sbin/cron/cron.8`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b249；source_url 四键查重见考据注）
- **source_url**：<https://www.tuhs.org/cgi-bin/utree.pl?file=4.4BSD/usr/src/usr.sbin/cron/cron.8>
- **quote（逐字，1 处）**：
  1. The sixth field is a user name: the
command will be run with that user's uid and permissions.
The seventh field consists of all the text
on a line following the sixth field,
including spaces and tabs;
this text is treated as a command
which is executed by the Shell at the
specified times.
- **考据注**：TUHS utree 所载 4.4BSD/usr/src/usr.sbin/cron/cron.8 roff 源（@(#)cron.8 8.1 (Berkeley) 6/6/93；版权 1986、1993 The Regents of the University of California）。查重：库内 tuhs.org 的 4.4BSD cron.8 行零条（ref3271 为 1977 年 AT&T cron.8 PDF，不同源），新建。记：cron 依 /etc/crontab 与 /etc/crontab.local 的指令执行命令；crontab 每行七字段，前五段为时间式，第六段为用户名，第七段为命令文本；两文件每分钟查一次。引文取自 roff 源，保留原行断。
- **考据日期**：2027-01-02（V60 补证批 b249；official_doc／L3）
