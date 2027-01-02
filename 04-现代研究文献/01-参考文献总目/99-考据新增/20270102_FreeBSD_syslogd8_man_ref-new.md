# SYSLOGD(8)：syslogd -- log systems messages（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=syslogd&sektion=8&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b252；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=syslogd&sektion=8&format=ascii>
- **quote（逐字，9 处）**：
  1. Allow allowed_peer to log to this syslogd using UDP datagrams.
	     Multiple -a options may be specified.
  2. Operate in secure mode.  Do not log messages from remote machines.
	     If specified twice, no network socket will be opened at all, which
	     also disables logging to remote machines.
  3. When logging remote messages use hostname from the message (if
	     supplied) instead of using address from which the message was
	     received.
  4. Select the output format of generated log messages.  The values bsd
	     and rfc3164 are used to generate legacy RFC 3164 log messages.  The
	     value rfc3164-strict is used to generate log messages using the RFC
	     3164 recommended format, where messages sent over the network
	     include the hostname, and messages forwarded by a relay exclude the
	     "Forwarded from" field.  The values syslog and rfc5424 are used to
	     generate RFC 5424 log messages, having RFC 3339 timestamps with
	     microsecond precision.  The default is to generate legacy RFC 3164
	     log messages.
  5. The message sent to syslogd should consist of a single line.  The message
     can contain a priority code, which should be a preceding decimal number in
     angle braces, for example, `<5>'.	This priority code should map into the
     priorities defined in the include file <sys/syslog.h>.
  6. The date and time are taken from the received message.  If the format of
     the timestamp field is incorrect, time obtained from the local host is used
     instead.  This can be overridden by the -T flag.
  7. The ability to log messages received in UDP packets is equivalent to an
     unauthenticated remote disk-filling service, and should probably be
     disabled by default.
  8. Some sort of inter-syslogd authentication mechanism
     ought to be worked out.
  9. For security reasons, syslogd will not append to log files that do not
     exist (unless -C option is specified); therefore, they must be created
     manually before running syslogd.
- **考据注**：FreeBSD 15.2 syslogd(8) 手册页 ascii 本（2027-01-02 curl 直取，10,748 字节；页脚 FreeBSD 15.2／July 2, 2018）。查重：库内 source_url 无 syslogd 相关行（syslogd、syslog.conf、newsyslog 关键词皆零条；syslog 仅两行无关条目 108 eurobsdcon2017-syslog-slides 与 5308 bsdtalk138），新建。记：NAME 行 syslogd -- log systems messages；-a allowed_peer 允许以 UDP 数据报写入；-s 安全模式不记远端消息，指定两次不开网络套接字；-H 远端消息用消息自带主机名；-T 用本机时间；-O format 五值（bsd、rfc3164、rfc3164-strict、syslog、rfc5424）；-M fwd_length 转发长度上限 480—1024 字节；-c 重复行压缩开关；-C 建立不存在的日志文件（权限 0600）；-v 记录 facility/priority；-b 绑定地址端口；HISTORY 记 syslogd 出现于 4.3BSD；BUGS 记 UDP 接收等同未认证远端填盘服务、syslogd 之间认证机制待想出、不存在文件不追加。
- **考据日期**：2027-01-02（V60 补证批 b252；official_doc／L3）
