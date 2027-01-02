# FreeBSD-SA-14:11 sendmail improper close-on-exec flag handling 引用卡

- **性质**：FreeBSD Security Team 页面（`https://www.freebsd.org/security/advisories/FreeBSD-SA-14:11.sendmail.asc`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b239；source_url 四键查重见考据注）
- **source_url**：<https://www.freebsd.org/security/advisories/FreeBSD-SA-14:11.sendmail.asc>
- **quote（逐字，1 处）**：
  1. There is a programming error in sendmail(8) that prevented open file
descriptors have close-on-exec properly set.  Consequently a subprocess
will be able to access all open files that the parent process have open.
- **考据注**：FreeBSD 安全公告 FreeBSD-SA-14:11（2014-06-03 发布），PGP 签名纯文本（.asc）。查重：库内 source_url 含 FreeBSD-SA-14:11 0 条，V60 树 0 命中（新源）。记 sendmail(8) 未正确设置 close-on-exec，子进程可访问父进程打开的文件。
- **考据日期**：2027-01-02（V60 补证批 b239；official_doc／L3）
