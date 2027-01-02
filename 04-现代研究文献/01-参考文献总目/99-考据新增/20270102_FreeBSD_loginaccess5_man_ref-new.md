# LOGIN.ACCESS(5)：login.access -- login access control table（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=login.access&sektion=5&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b255；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=login.access&sektion=5&format=ascii>
- **quote（逐字，5 处）**：
  1. The login.access file specifies (user, host) combinations and/or (user,
     tty) combinations for which a login will be either accepted or refused.
  2. When someone logs in, the login.access is scanned for the first entry that
     matches the (user, host) combination, or, in case of non-networked logins,
     the first entry that matches the (user, tty) combination.	The permissions
     field of that table entry determines whether the login will be accepted or
     refused.
  3. Each line of the login access control table has three fields separated by a
     `:' character: permission:users:origins
  4. The third field should be a list of one or more tty names (for non-
     networked logins), host names, domain names (begin with "."), host
     addresses, internet network numbers (end with "."), ALL (always matches) or
     LOCAL (matches any string that does not contain a "." character).	If you
     run NIS you can use @netgroupname in host or user patterns.
  5. The EXCEPT operator makes it possible to write very compact rules.
- **考据注**：FreeBSD 15.2 login.access(5) 手册页 ascii 本（2027-01-02 curl 直取，2,040 字节；页脚 FreeBSD 15.2／January 30, 2020）。查重：库内 source_url 无 login.access 行（0 条），新建。此件即 8.7.3 提要所记“login.access 文档未取”者，本批取到。记：表列 (user, host) 与 (user, tty) 组合；三字段 permission:users:origins；首条命中；第三字段列 tty 名、主机名、域名、主机地址、网络号、ALL、LOCAL，NIS 可用 @netgroupname；AUTHORS 署 Guido van Rooij。
- **考据日期**：2027-01-02（V60 补证批 b255；official_doc／L3）
