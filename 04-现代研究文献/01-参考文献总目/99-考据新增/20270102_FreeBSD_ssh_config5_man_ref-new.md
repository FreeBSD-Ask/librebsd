# SSH_CONFIG(5): OpenSSH client configuration file（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=ssh_config&sektion=5&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b257；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=ssh_config&sektion=5&format=ascii>
- **quote（逐字，2 处）**：
  1. ssh(1) obtains configuration data from the following sources in the
     following order:

	   1.	command-line options
	   2.	user's configuration file (~/.ssh/config)
	   3.	system-wide configuration file (/etc/ssh/ssh_config)
  2. Since the first obtained value for each directive is used, more host-
     specific declarations should be given near the beginning of the file, and
     general defaults at the end.
- **考据注**：本件是 FreeBSD 15.2 ssh_config(5) 手册页 ascii 本（2027-01-02 curl 直取，73,196 字节；页脚 FreeBSD 15.2／September 20, 2026）；库内 source_url 查重 0 行（新源）。记：DESCRIPTION 首段记 ssh(1) 取得配置数据的三类来源与次序（命令行选项、用户配置文件、系统级配置文件），并记每个指令取首个指定值、主机专用声明前置、通用默认置末。
- **考据日期**：2027-01-02（V60 补证批 b257；official_doc／L3）
