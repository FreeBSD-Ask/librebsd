# PW(8)：pw -- create, remove, modify & display system users and groups（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=pw&sektion=8&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b255；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=pw&sektion=8&format=ascii>
- **quote（逐字，4 处）**：
  1. The pw utility is a command-line based editor for the system user and group
     files, allowing the superuser an easy to use and standardized way of
     adding, modifying and removing users and groups.
  2. The pw utility handles updating the
     passwd(5), master.passwd(5), group(5) and the secure and insecure password
     database files, and must be run as root (except when using -R or -V).
  3. The first one or two keywords provided to pw on the command line provide
     the context for the remainder of the arguments.  The keywords user and
     group may be combined with add, del, mod, show, or next in any order.
  4. The pw utility was written to mimic many of the options used in the SYSV
     shadow support suite, but is modified for passwd and group fields specific
     to the 4.4BSD operating system, and combines all of the major elements into
     a single command.
- **考据注**：FreeBSD 15.2 pw(8) 手册页 ascii 本（2027-01-02 curl 直取，26,708 字节；页脚 FreeBSD 15.2／April 19, 2026）。查重：库内 source_url 无 query=pw&sektion=8 行（ILIKE 命中 vipw(8) 13260，非同件），新建。记：pw 是系统用户与组文件的命令行编辑器；处理 passwd(5)、master.passwd(5)、group(5) 与双数据库，须 root；关键字 user/group 与 add/del/mod/show/next 任意组合；HISTORY 记仿 SYSV shadow 支持套件选项、按 4.4BSD 字段修改。
- **考据日期**：2027-01-02（V60 补证批 b255；official_doc／L3）
