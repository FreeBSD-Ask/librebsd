# CRON(8)：cron -- daemon to execute scheduled commands (Vixie Cron)（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=cron&sektion=8&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b250；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=cron&sektion=8&format=ascii>
- **quote（逐字，2 处）**：
  1. The cron utility then wakes up every minute, examining all stored crontabs,
     checking each command to see if it should be run in the current minute.
  2. The cron utility should be started from /etc/rc or /etc/rc.local.	It will
     return immediately, so you do not need to start it with '&'.
- **考据注**：FreeBSD 15.2 cron(8) 手册页 ascii 本（2027-01-02 curl 直取，6,165 字节；页脚 FreeBSD 15.2／April 29, 2026；作者 Paul Vixie）。查重：库内 cron(8)／Vixie Cron 关键词零条，新建。记：cron 由 /etc/rc 或 /etc/rc.local 启动；每分钟醒来检查全部 crontab；per-account crontab 命令前以 pam(3) 查账户状态，/etc/crontab 命令跳过该检查；时间抖动 -j／-J；SEE ALSO 列 crontab(1)、crontab(5)、periodic(8)。
- **考据日期**：2027-01-02（V60 补证批 b250；official_doc／L3）
