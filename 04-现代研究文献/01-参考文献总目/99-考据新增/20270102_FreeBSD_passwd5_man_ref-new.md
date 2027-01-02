# PASSWD(5)：passwd, master.passwd, pwd.db, spwd.db -- format of the password file（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=passwd&sektion=5&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b255；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=passwd&sektion=5&format=ascii>
- **quote（逐字，5 处）**：
  1. The master.passwd file is readable only by root, and consists of newline
     separated records, one per user, containing ten colon (`:') separated
     fields.
  2. The passwd file is generated from the master.passwd file by pwd_mkdb(8),
     has the class, change, and expire fields removed, and the password field
     replaced by a `*' character.
  3. For consistency, none of these files should ever be modified manually.
  4. The NIS passwd file format first appeared in SunOS.

     The Hesiod support first appeared in FreeBSD 4.1.	It was imported from the
     NetBSD Project, where it first appeared in NetBSD 1.4.
  5. A passwd file format first appeared in Version 1 AT&T UNIX.
- **考据注**：FreeBSD 15.2 passwd(5) 手册页 ascii 本（2027-01-02 curl 直取，8,733 字节；页脚 FreeBSD 15.2／April 19, 2026）。查重：库内 source_url 无 query=passwd&sektion=5 行（命中为 vector 旧件 passwd.5），新建。记：master.passwd 仅 root 可读、每用户一条、十字段；passwd 文件由 pwd_mkdb(8) 派生、去 class/change/expire、口令字段换星号；不应手工修改；格式自 4.3BSD 起有变；HISTORY 记文件格式首见于 Version 1 AT&T UNIX、NIS 格式首见于 SunOS、Hesiod 自 NetBSD 1.4 导入。
- **考据日期**：2027-01-02（V60 补证批 b255；official_doc／L3）
