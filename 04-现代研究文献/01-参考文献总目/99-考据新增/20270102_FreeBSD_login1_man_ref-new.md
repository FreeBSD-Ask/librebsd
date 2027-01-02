# LOGIN(1)：login -- log into the computer（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=login&sektion=1&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b255；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=login&sektion=1&format=ascii>
- **quote（逐字，4 处）**：
  1. If no user is specified, or if a user is specified and authentication of
     the user fails, login prompts for a user name.  Authentication of users is
     configurable via pam(8).  Password authentication is the default.
  2. Login access can be controlled via login.access(5) or the login class in
     login.conf(5), which provides allow and deny records based on time, tty and
     remote host name.
  3. The login utility will submit an audit record when login succeeds or fails.
     Failure to determine the current auditing state will result in an error
     exit from login.
  4. A login utility appeared in Version 6 AT&T UNIX.
- **考据注**：FreeBSD 15.2 login(1) 手册页 ascii 本（2027-01-02 curl 直取，3,316 字节；页脚 FreeBSD 15.2／December 14, 2025）。查重：库内 source_url 无 query=login&sektion=1 行（login 相关命中为 rlogind(8)、login.1 等无关件），新建。记：NAME 行列 login -- log into the computer；DESCRIPTION 记未给用户名或认证失败时提示用户名、认证可经 pam(8) 配置、口令认证默认；记登录访问可由 login.access(5) 或 login.conf(5) 的登录类控制（按 time、tty 与 remote host name）；记登录成功或失败时提交审计记录；HISTORY 记出现于 Version 6 AT&T UNIX。
- **考据日期**：2027-01-02（V60 补证批 b255；official_doc／L3）
