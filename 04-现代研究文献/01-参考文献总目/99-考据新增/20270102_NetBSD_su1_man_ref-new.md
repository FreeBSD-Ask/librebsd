# su(1)：su -- substitute user identity（NetBSD 手册页） 引用卡

- **性质**：The NetBSD Foundation 页面（`https://man.netbsd.org/su.1`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b253；source_url 四键查重见考据注）
- **source_url**：<https://man.netbsd.org/su.1>
- **quote（逐字，2 处）**：
  1. If a group is specified and login is a member of
group, then the group is changed to group rather than to login's primary
group.
  2. TERM is
imported from your current environment. The invoked shell is the
target login's, and su will change directory to the target
login's home directory. The utmp(5), wtmp(5), and lastlog(5)
databases are not updated.
- **考据注**：NetBSD su(1) 手册页（man.netbsd.org，man-cgi HTML；2027-01-02 curl 直取，去标签抽取 6,908 字节文本；页脚 NetBSD 11.99／September 1, 2019）。查重：库内 man.netbsd.org/su 零条，新建。记：DESCRIPTION 记可指定组且目标登录为该组成员时改切该组；默认环境仅 LOGNAME、USER、HOME、SHELL、SU_FROM 例外；-l 除 HOME、SHELL、PATH、TERM、LOGNAME、USER、SU_FROM 外丢弃环境，且 utmp(5)、wtmp(5)、lastlog(5) 三个数据库不被更新；-l 与 -m 互斥。
- **考据日期**：2027-01-02（V60 补证批 b253；official_doc／L3）
