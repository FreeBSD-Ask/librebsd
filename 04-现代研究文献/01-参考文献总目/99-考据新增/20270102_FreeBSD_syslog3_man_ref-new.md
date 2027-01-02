# SYSLOG(3)：syslog, vsyslog, openlog, closelog, setlogmask -- control system message log（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=syslog&sektion=3&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b252；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=syslog&sektion=3&format=ascii>
- **quote（逐字，1 处）**：
  1. LOG_AUTHPRIV  The same as LOG_AUTH, but logged to a file readable only by
		   selected individuals.
- **考据注**：FreeBSD 15.2 syslog(3) 手册页 ascii 本（2027-01-02 curl 直取，6,061 字节；页脚 FreeBSD 15.2／March 8, 2026）。查重：库内 query=syslog&sektion=3 相关行零条，新建。记：syslog() 写消息到系统日志器，消息写入控制台、日志文件、已登录用户或转发到别机；优先级由 facility 与 level 组成；level 八级（LOG_EMERG 至 LOG_DEBUG）；facility 列表含 LOG_AUTH（login(1)、su(1)、getty(8) 等）与 LOG_AUTHPRIV（同 LOG_AUTH 但写入仅对选定个人可读的文件）；openlog 的 LOG_PID 在 FreeBSD 默认开启且不可关；HISTORY 记 4.2BSD 首见。
- **考据日期**：2027-01-02（V60 补证批 b252；official_doc／L3）
