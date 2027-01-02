# SUDO(8)：sudo, sudoedit -- execute a command as another user（FreeBSD ports 手册页） 引用卡

- **性质**：Todd C. Miller 页面（`https://man.freebsd.org/cgi/man.cgi?query=sudo&sektion=8&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b253；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=sudo&sektion=8&format=ascii>
- **quote（逐字，2 处）**：
  1. Security policies and audit plugins may log successful and failed attempts
     to run sudo.  If an I/O plugin is configured, the running command's input
     and output may be logged as well.
  2. On systems where sudo is the primary method of gaining superuser
     privileges, it is imperative to avoid syntax errors in the security policy
     configuration files.  For the default security policy, sudoers(5), changes
     to the configuration files should be made using the visudo(8) utility which
     will ensure that no syntax errors are introduced.
- **考据注**：sudo(8) 手册页 ascii 本（man.freebsd.org 的 ports 手册页，Sudo 1.9.17p2；2027-01-02 curl 直取，38,710 字节；页脚 Sudo 1.9.17p2／June 7, 2025）。查重：库内 sudo&sektion=8 零条，新建。记：DESCRIPTION 记默认安全策略为 sudoers、配置文件 /usr/local/etc/sudoers 或 LDAP；策略与审计插件可记录成功与失败的 sudo 尝试、I/O 插件可记命令输入输出；须避免策略配置语法错误，默认策略的配置应经 visudo(8) 修改。
- **考据日期**：2027-01-02（V60 补证批 b253；official_doc／L3）
