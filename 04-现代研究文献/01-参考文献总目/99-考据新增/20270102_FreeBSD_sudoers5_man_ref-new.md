# SUDOERS(5)：sudoers -- default sudo security policy plugin（FreeBSD ports 手册页） 引用卡

- **性质**：Todd C. Miller 页面（`https://man.freebsd.org/cgi/man.cgi?query=sudoers&sektion=5&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b253；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=sudoers&sektion=5&format=ascii>
- **quote（逐字，7 处）**：
  1. The sudoers policy plugin determines a user's sudo privileges.  It is the
     default sudo policy plugin.  The policy is driven by the
     /usr/local/etc/sudoers file or, optionally, in LDAP.
  2. The sudoers file is composed of two types of entries: aliases (basically
     variables) and user specifications (which specify who may run what).
  3. The sudoers file grammar will be described below in Extended Backus-Naur
     Form (EBNF).  Don't despair if you are unfamiliar with EBNF; it is fairly
     simple, and the definitions below are annotated.
  4. There are four kinds of aliases: User_Alias, Runas_Alias, Host_Alias and
     Cmnd_Alias.
  5. When multiple entries match for a user, they are applied in order.  Where
     there are multiple matches, the last match is used (which is not
     necessarily the most specific match).
  6. By default, sudoers logs both successful and unsuccessful attempts (as well
     as errors).  The log_allowed and log_denied flags can be used to control
     this behavior.  Messages can be logged to syslog(3), a log file, or both.
  7. Certain configuration options may be changed from their default values at
     run-time via one or more Default_Entry lines.  These may affect all users
     on any host (`Defaults'), all users on a specific host (`Defaults@host'), a
     specific user (`Defaults:user'), a specific command (`Defaults!cmnd'), or
     commands being run as a specific user (`Defaults>runasuser').
- **考据注**：sudoers(5) 手册页 ascii 本（man.freebsd.org 的 ports 手册页，Sudo 1.9.17p2；2027-01-02 curl 直取，188,274 字节；页脚 Sudo 1.9.17p2／June 7, 2025）。查重：库内 sudoers&sektion=5 零条，新建。记：DESCRIPTION 逐字记策略由 /usr/local/etc/sudoers 文件驱动或可选 LDAP；SUDOERS FILE FORMAT 记两类条目（别名与用户规范）、多条匹配按序适用并取最后一条、语法以 EBNF 描述；四类别名 User_Alias／Runas_Alias／Host_Alias／Cmnd_Alias；Defaults 五种作用域；Logging 节记默认记录成功与失败尝试及错误、可写 syslog(3) 或日志文件；EVENT LOGGING 记命令日志字段（TTY、CHROOT、PWD、USER、GROUP、TSID、ENV、COMMAND）。
- **考据日期**：2027-01-02（V60 补证批 b253；official_doc／L3）
