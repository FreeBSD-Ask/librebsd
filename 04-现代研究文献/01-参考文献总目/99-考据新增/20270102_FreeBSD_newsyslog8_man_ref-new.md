# NEWSYSLOG(8)：newsyslog -- rotate system message log files to maintain manageable sizes（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=newsyslog&sektion=8&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b252；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=newsyslog&sektion=8&format=ascii>
- **quote（逐字，2 处）**：
  1. When it is executed it archives log files if necessary.  If a log file is
     determined to require archiving, newsyslog rearranges the files so that
     "logfile" is empty, "logfile.0" has the last period's logs in it,
     "logfile.1" has the next to last period's logs in it, and so on, up to a
     user-specified number of archived logs.
  2. A log can be archived for three reasons:

	   1.	It is larger than the configured size (in kilobytes).

	   2.	A configured number of hours have elapsed since the log was last
		archived.

	   3.	This is the specific configured hour for rotation of the log.
- **考据注**：FreeBSD 15.2 newsyslog(8) 手册页 ascii 本（2027-01-02 curl 直取，8,061 字节；页脚 FreeBSD 15.2／March 8, 2026）。查重：库内 newsyslog 关键词零条，新建。记：NAME 行 newsyslog -- rotate system message log files to maintain manageable sizes；轮转后 logfile 空、logfile.0 为上一周期、logfile.1 为再上一周期，至用户指定份数；归档三因（尺寸、小时数、指定时刻）；-t 以时间命名归档；-C 建立日志文件；-R 由守护进程触发轮转；-s 不发信号；HISTORY 记源自 NetBSD、FreeBSD 2.2 首见；AUTHORS 记 Theodore Ts'o、MIT Project Athena、Copyright 1987。
- **考据日期**：2027-01-02（V60 补证批 b252；official_doc／L3）
