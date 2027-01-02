# LOGIN(1)：login -- log into the computer（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=login&sektion=1&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b254；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=login&sektion=1&format=ascii>
- **quote（逐字，7 处）**：
  1. login -- log into the computer
  2. The login utility logs users (and pseudo-users) into the computer system.
  3. The login utility enters information into the environment (see environ(7))
     specifying the user's home directory (HOME), command interpreter (SHELL),
     search path (PATH), terminal type (TERM) and user name (both LOGNAME and
     USER).
  4. The login utility will submit an audit record when login succeeds or fails.
     Failure to determine the current auditing state will result in an error
     exit from login.
  5. If no user is specified, or if a user is specified and authentication of
     the user fails, login prompts for a user name.  Authentication of users is
     configurable via pam(8).  Password authentication is the default.
  6. Login access can be controlled via login.access(5) or the login class in
     login.conf(5), which provides allow and deny records based on time, tty and
     remote host name.
  7. A login utility appeared in Version 6 AT&T UNIX.
- **考据注**：FreeBSD 15.2 login(1) 手册页 ascii 本（2027-01-02 curl 直取，3,316 字节；页脚 FreeBSD 15.2／December 14, 2025）。查重：库内 query=login&sektion=1 零条（login 命中为 rlogind(8)、login.conf(5) 等无关件）；b255 批计划同 URL 同文件名（20270102_FreeBSD_login1_man_ref-new.md），apply 时按 file_path 复用同一 ref 号。记：NAME 行 login -- log into the computer；DESCRIPTION 记 login 把用户与伪用户登录到计算机系统；记环境 HOME／SHELL／PATH／TERM／LOGNAME／USER；记登录后显示上次登录时间与当日消息；记 -f／-h／-p 选项；记登录成功或失败提交审计记录；FILES 列 /etc/fbtab、/etc/login.conf、/etc/pam.d/login 等；HISTORY 记出现于 Version 6 AT&T UNIX。
- **考据日期**：2027-01-02（V60 补证批 b254；official_doc／L3）
