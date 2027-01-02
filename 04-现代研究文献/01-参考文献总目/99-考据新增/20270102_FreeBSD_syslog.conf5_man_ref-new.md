# SYSLOG.CONF(5)：syslog.conf -- syslogd system message log configuration file（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=syslog.conf&sektion=5&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b252；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=syslog.conf&sektion=5&format=ascii>
- **quote（逐字，3 处）**：
  1. A hostname (preceded by an at ("@") sign).  Selected messages are
	 forwarded to the syslogd(8) program on the named host.  If a port
	 number is added after a colon (`:') then that port will be used as the
	 destination port rather than the usual syslog port.  IPv6 addresses can
	 be used by surrounding the address portion with square brackets (`['
	 and `]').
  2. In networked environments, note that not all operating systems implement
     the same set of facilities.  The facilities authpriv, cron, ftp, and ntp
     that are known to this implementation might be absent on the target system.
     Even worse, DEC UNIX uses facility number 10 (which is authpriv in this
     implementation) to log events for their AdvFS file system.
  3. To ensure that kernel messages are written to disk promptly,
	 syslog.conf calls fsync(2) after writing messages from the kernel.
	 Other messages are not synced explicitly.
- **考据注**：FreeBSD 15.2 syslog.conf(5) 手册页 ascii 本（2027-01-02 curl 直取，13,980 字节；页脚 FreeBSD 15.2／March 8, 2026）。查重：库内 syslog.conf 关键词零条，新建。记：选择器与动作两字段；动作五形（路径、@主机名转发、用户列表、星号、竖线管道）；以空格分隔可能与别家 Unix 不兼容；hostname 规格 +hostname／-hostname；内核消息写后 fsync(2)，其他消息不显式同步；管道命令以调用 syslogd 的 UID 启动；SIGHUP 后管道进程至多 60 秒宽限；BUGS 记各系统 facility 集合不一、DEC UNIX 以编号 10 记 AdvFS。
- **考据日期**：2027-01-02（V60 补证批 b252；official_doc／L3）
