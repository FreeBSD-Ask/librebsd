# RC.CONF(5)：rc.conf -- system configuration information（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=rc.conf&sektion=5&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b256；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=rc.conf&sektion=5&format=ascii>
- **quote（逐字，2 处）**：
  1. The /etc/rc.conf file is included from the file /etc/defaults/rc.conf,
     which specifies the default settings for all the available options.
     Options need only be specified in /etc/rc.conf when the system
     administrator wishes to override these defaults.
  2. The sysrc(8) command provides a scripting interface to modify system config
     files.
- **考据注**：FreeBSD 15.2 rc.conf(5) 手册页 ascii 本（2027-01-02 curl 直取，105,540 字节；页脚 FreeBSD 15.2／October 22, 2026；作者 Jordan K. Hubbard）。查重：库内 query=rc.conf 零条，新建。记：/etc/rc.conf 由 /etc/defaults/rc.conf 引入，后者给出全部选项的默认值；/etc/rc.conf 只写要覆盖的选项；/etc/defaults/vendor.conf 供厂商覆盖；/etc/rc.conf.local 因历史原因覆盖 rc.conf；sysrc(8) 提供修改系统配置文件的脚本接口；rc.conf.d 目录按 rc(8) 脚本分文件。
- **考据日期**：2027-01-02（V60 补证批 b256；official_doc／L3）
