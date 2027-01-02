# INETD(8)：inetd -- internet "super-server"（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=inetd&sektion=8&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b250；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=inetd&sektion=8&format=ascii>
- **quote（逐字，9 处）**：
  1. NAME
     inetd -- internet "super-server"

SYNOPSIS
     inetd [-dlWw] [-a address] [-C rate] [-c maximum] [-p pidfile] [-R rate]
	   [-s maximum] [configuration_file]
  2. The inetd utility should be run at boot time by /etc/rc (see rc(8)).  It
     then listens for connections on certain internet sockets.	When a
     connection is found on one of its sockets, it decides what service the
     socket corresponds to, and invokes a program to service the request.  The
     server program is invoked with the service socket as its standard input,
     output and error descriptors.
  3. After the program is finished, inetd
     continues to listen on the socket (except in some cases which will be
     described below).
  4. Essentially, inetd allows running one daemon to invoke
     several others, reducing load on the system.
  5. The inetd utility appeared in 4.3BSD.  TCPMUX is based on code and
     documentation by Mark Lottor.  Support for ONC RPC-based services is
     modeled after that provided by SunOS 4.1.
  6. The wait/nowait entry specifies whether the server that is invoked by inetd
     will take over the socket associated with the service access point, and
     thus whether inetd should wait for the server to exit before listening for
     new service requests.
  7. Upon execution, inetd reads its configuration information from a
     configuration file which, by default, is /etc/inetd.conf.
  8. The inetd utility rereads its configuration file when it receives a hangup
     signal, SIGHUP.  Services may be added, deleted or modified when the
     configuration file is reread.  Except when started in debugging mode, or
     configured otherwise with the -p option, inetd records its process ID in
     the file /var/run/inetd.pid to assist in reconfiguration.
  9. There must be an entry for each field.  The fields of
     the configuration file are as follows:

	   service-name
	   socket-type
	   protocol
	   {wait|nowait}[/max-child[/max-connections-per-ip-per-minute[/max-child-per-ip]]]
	   user[:group][/login-class]
	   server-program
	   server-program-arguments
- **考据注**：FreeBSD 15.2 inetd(8) 手册页 ascii 本（2027-01-02 curl 直取，21,961 字节；页脚 FreeBSD 15.2／June 10, 2026）。查重：库内既有 ref10974（query=inetd&sektion=8，HTML 本）与 ref10783（TUHS 4.4BSD inetd.8）均无 fulltext 抽取，不能供逐字引文；本件 URL 带 format=ascii 参数，source_url 不重合，新建。记：NAME 行 inetd -- internet "super-server"；DESCRIPTION 记引导时由 /etc/rc 运行、监听 internet 套接字、按连接判定服务并调用程序、以服务套接字为标准输入输出错误；一句总括 running one daemon to invoke several others, reducing load on the system；HISTORY 记 appeared in 4.3BSD；wait/nowait 字段、SIGHUP 重读、-c／-R／-C 限额。
- **考据日期**：2027-01-02（V60 补证批 b250；official_doc／L3）
