# PWD_MKDB(8)：pwd_mkdb -- generate the password databases（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=pwd_mkdb&sektion=8&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b255；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=pwd_mkdb&sektion=8&format=ascii>
- **quote（逐字，5 处）**：
  1. The pwd_mkdb utility creates db(3) style secure and insecure databases for
     the specified file.  These databases are then installed into /etc/spwd.db
     and /etc/pwd.db respectively.  The file is installed into
     /etc/master.passwd.
  2. The two databases differ in that the secure version contains the user's
     encrypted password and the insecure version has an asterisk (``*'')
  3. Because of the necessity for atomic update of the password files, pwd_mkdb
     uses rename(2) to install them.
  4. The front-ends to pwd_mkdb,
     chpass(1), passwd(1) and vipw(8), handle the locking necessary to avoid
     this problem.
  5. Previous versions of the system had a program similar to pwd_mkdb,
     mkpasswd, which built dbm(3) style databases for the password file but
     depended on the calling programs to install them.	The program was renamed
     in order that previous users of the program not be surprised by the changes
     in functionality.
- **考据注**：FreeBSD 15.2 pwd_mkdb(8) 手册页 ascii 本（2027-01-02 curl 直取，4,179 字节；页脚 FreeBSD 15.2／April 19, 2025）。查重：库内 source_url 无 pwd_mkdb 行（0 条），新建。记：为指定文件建 db(3) 式安全与不安全两库，装入 /etc/spwd.db 与 /etc/pwd.db，源文件装入 /etc/master.passwd；两库之别在口令字段；以 rename(2) 原子安装；前端 chpass(1)/passwd(1)/vipw(8) 负责加锁；COMPATIBILITY 记旧名 mkpasswd 更名经过。
- **考据日期**：2027-01-02（V60 补证批 b255；official_doc／L3）
