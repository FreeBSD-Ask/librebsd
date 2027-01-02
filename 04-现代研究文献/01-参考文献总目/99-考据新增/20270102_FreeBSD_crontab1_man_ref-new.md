# CRONTAB(1)：crontab -- maintain crontab files for individual users (V3)（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=crontab&sektion=1&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b249；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=crontab&sektion=1&format=ascii>
- **quote（逐字，2 处）**：
  1.      The crontab utility is the program used to install, deinstall or list the
     tables used to drive the cron(8) daemon in Vixie Cron.  Each user can have
     their own crontab, and though these are files in /var/cron/tabs, they are
     not intended to be edited directly.
  2.      -l      Display the current crontab on standard output.
- **考据注**：FreeBSD 15.2 crontab(1) 手册页 ascii 本（2027-01-02 curl 直取，3,160 字节；页脚 FreeBSD 15.2／December 20, 2016；作者 Paul Vixie）。查重：库内 crontab(1) 相关行零条，新建。记：crontab 安装、卸载或列举驱动 cron(8) 的表；/var/cron/tabs 下的文件不供直接编辑；allow／deny 名单控制使用；-l 显示当前表、-e 编辑后自动安装、-u 指定用户。
- **考据日期**：2027-01-02（V60 补证批 b249；official_doc／L3）
