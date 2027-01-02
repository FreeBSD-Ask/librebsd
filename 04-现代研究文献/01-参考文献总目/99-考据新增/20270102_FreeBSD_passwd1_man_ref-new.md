# PASSWD(1)：passwd, yppasswd -- modify a user's password（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=passwd&sektion=1&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b255；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=passwd&sektion=1&format=ascii>
- **quote（逐字，4 处）**：
  1. When entering the new password, the characters entered do not echo, in
     order to avoid the password being seen by a passer-by.  The passwd utility
     prompts for the new password twice in order to detect typing errors.
  2. The passwd utility changes the user's local, Kerberos, or NIS password.  If
     the user is not the super-user, passwd first prompts for the current
     password and will not continue unless the correct password is entered.
  3. The total length of the password must be less than _PASSWORD_LEN (currently
     128 characters).
  4. A passwd command appeared in Version 6 AT&T UNIX.
- **考据注**：FreeBSD 15.2 passwd(1) 手册页 ascii 本（2027-01-02 curl 直取，5,371 字节；页脚 FreeBSD 15.2／February 14, 2014）。查重：库内 source_url 无 query=passwd&sektion=1 行（passwd 相关命中为 vector.comm.sfu.ca 的 passwd.1 与 passwd.5 旧件），新建。记：新口令字符不回显以免被旁人看见，两次提示以检出打字错误；非超级用户先提示当前口令，不正确即不继续；总长须小于 _PASSWORD_LEN（现 128 字符）；-l 选项只改本地口令并以 pwd_mkdb(8) 更新；HISTORY 记出现于 Version 6 AT&T UNIX。
- **考据日期**：2027-01-02（V60 补证批 b255；official_doc／L3）
