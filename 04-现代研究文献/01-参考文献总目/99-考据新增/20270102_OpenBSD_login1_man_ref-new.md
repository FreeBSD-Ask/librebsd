# LOGIN(1)：login -- log into the computer（OpenBSD-current 手册页） 引用卡

- **性质**：The OpenBSD Project 页面（`https://man.openbsd.org/login.1`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b254；source_url 四键查重见考据注）
- **source_url**：<https://man.openbsd.org/login.1>
- **quote（逐字，5 处）**：
  1. login then records an entry in the wtmp(5) and utmp(5) files and executes the user's command interpreter.
  2. If the file /var/log/failedlogin exists, login will record failed login attempts in this file.
  3. If the file /etc/nologin exists (and the “ignorenologin” boolean is not set in the user's login class), login displays its contents to the user and exits.
  4. Authentication of users is normally done via passwords, though external authentication mechanisms may be used (see login.conf(5) ).
  5. A login utility appeared in Version 2 AT&T UNIX .
- **考据注**：OpenBSD-current login(1) 手册页（HTML；2027-01-02 curl 直取，15,557 字节；页脚 OpenBSD-current／December 16, 2026；标签剥离、空白归一后读出）。查重：库内 man.openbsd.org/login 零条，新建。记：DESCRIPTION 记 login 把用户与伪用户登录到计算机系统；/etc/nologin 存在时显示其内容并退出；/var/log/failedlogin 存在时记失败登录尝试；登录后显示版权、上次登录与上次失败登录时间、当日消息；随后在 wtmp(5) 与 utmp(5) 记一条记录并执行命令解释器；环境 HOME／SHELL／PATH／TERM／LOGNAME／USER；HISTORY 记出现于 Version 2 AT&T UNIX。
- **考据日期**：2027-01-02（V60 补证批 b254；official_doc／L3）
