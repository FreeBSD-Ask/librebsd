# FreeBSD-SA-01:57 sendmail contains local root vulnerability 引用卡

- **性质**：FreeBSD Security Team 页面（`https://www.freebsd.org/security/advisories/FreeBSD-SA-01:57.sendmail.asc`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b239；source_url 四键查重见考据注）
- **source_url**：<https://www.freebsd.org/security/advisories/FreeBSD-SA-01:57.sendmail.asc>
- **quote（逐字，1 处）**：
  1. Sendmail contains an input validation error which may lead to the
execution of arbitrary code with elevated privileges by local users.
Due to the improper use of signed integers in code responsible for the
processing of debugging arguments, a local user may be able to supply
the signed integer equivalent of a negative value supplied to
sendmail's "trace vector".  This may allow a local user to write data
anywhere within a certain range of locations in process memory.
Because the '-d' command-line switch is processed before the program
drops its elevated privileges, the attacker may be able to cause
arbitrary code to be executed with root privileges.
- **考据注**：FreeBSD 安全公告 FreeBSD-SA-01:57（2001-08-27 发布，2001-08-30 修订），PGP 签名纯文本（.asc）。查重：库内 source_url 含 FreeBSD-SA-01:57 0 条，V60 树 grep 0 命中（新源）。记调试参数处理中有符号整数之误，-d 开关在降权之前被处理，本地用户可得以 root 执行任意代码。
- **考据日期**：2027-01-02（V60 补证批 b239；official_doc／L3）
