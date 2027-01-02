# CHPASS(1)：chpass, chfn, chsh, ypchpass, ypchfn, ypchsh -- add or change user database information（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=chpass&sektion=1&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b255；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=chpass&sektion=1&format=ascii>
- **quote（逐字，5 处）**：
  1. The chpass utility allows editing of the user database information
     associated with user or, by default, the current user.
  2. The chfn, chsh, ypchpass, ypchfn and ypchsh utilities behave identically to
     chpass.  (There is only one program.)
  3. The information is formatted and supplied to an editor for changes.
  4. Once the information has been verified, chpass uses pwd_mkdb(8) to update
     the user database.
  5. The chpass utility appeared in 4.3BSD-Reno.
- **考据注**：FreeBSD 15.2 chpass(1) 手册页 ascii 本（2027-01-02 curl 直取，11,308 字节；页脚 FreeBSD 15.2／May 25, 2021）。查重：库内 source_url 无 chpass 行（0 条），新建。记：chfn/chsh/ypchpass/ypchfn/ypchsh 行为与 chpass 相同，只有一个程序；信息交编辑器修改；核实后用 pwd_mkdb(8) 更新；只有用户本人或超级用户可改；HISTORY 记出现于 4.3BSD-Reno。
- **考据日期**：2027-01-02（V60 补证批 b255；official_doc／L3）
