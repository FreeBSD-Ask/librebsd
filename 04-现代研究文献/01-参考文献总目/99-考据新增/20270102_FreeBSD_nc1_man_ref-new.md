# nc(1) — FreeBSD Manual Pages 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=nc&sektion=1&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b234；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=nc&sektion=1&format=ascii>
- **quote（逐字，10 处）**：
  1.      nc -- arbitrary TCP and UDP connections and listens

SYNOPSIS
     nc [-46DdEFhklMNnrStUuvz] [-e IPsec_policy] [-I length] [-i interval]
	[--lb] [--no-tcpopt] [--sctp] [--crlf] [-O length] [-P proxy_username]
	[-p source_port] [-s source] [-T toskeyword] [--tun tundev] [-V rtable]
	[-w timeout] [-X proxy_protocol] [-x proxy_address[:port]] [destination]
	[port]

DESCRIPTION
     The nc (or netcat) utility is used for just about anything under the sun
     involving TCP, UDP, or Unix-domain sockets.  It can open TCP connections,
     send UDP packets, listen on arbitrary TCP and UDP ports, do port scanning,
     and deal with both IPv4 and IPv6.	Unlike telnet(1), nc scripts nicely, and
     separates error messages onto standard error instead of sending them to
     standard output, as telnet(1) does with some.

     Common uses include:
  2.      -l      Used to specify that nc should listen for an incoming connection
	     rather than initiate a connection to a remote host.  It is an error
	     to use this option in conjunction with the -p, -s, or -z options.
	     Additionally, any timeouts specified with the -w option are
	     ignored.
  3.      Common uses include:

	   *   simple TCP proxies
	   *   shell-script based HTTP clients and servers
	   *   network daemon testing
	   *   a SOCKS or HTTP ProxyCommand for ssh(1)
	   *   and much, much more

  4.      -z      Specifies that nc should just scan for listening daemons, without
	     sending any data to them.	It is an error to use this option in
	     conjunction with the -l option.
  5. PORT SCANNING
     It may be useful to know which ports are open and running services on a
     target machine.  The -z flag can be used to tell nc to report open ports,
     rather than initiate a connection.  For example:

	   $ nc -z host.example.com 20-30
	   Connection to host.example.com 22 port [tcp/ssh] succeeded!
	   Connection to host.example.com 25 port [tcp/smtp] succeeded!

     The port range was specified to limit the search to ports 20 - 30.

     Alternatively, it might be useful to know which server software is running,
     and which versions.  This information is often contained within the
  6.      It is quite simple to build a very basic client/server model using nc.  On
     one console, start nc listening on a specific port for a connection.  For
     example:

	   $ nc -l 1234

     nc is now listening on port 1234 for a connection.  On a second console (or
     a second machine), connect to the machine and port being listened on:

	   $ nc 127.0.0.1 1234

     There should now be a connection between the ports.  Anything typed at the
     second console will be concatenated to the first, and vice-versa.	After
     the connection has been set up, nc does not really care which side is being
     used as a `server' and which side is being used as a `client'.  The
     connection may be terminated using an EOF (`^D').

  7. CAVEATS
     UDP port scans using the -uz combination of flags will always report
     success irrespective of the target machine's state.  However, in
     conjunction with a traffic sniffer either on the target machine or an
     intermediary device, the -uz combination could be useful for communications
     diagnostics.  Note that the amount of UDP traffic generated may be limited
     either due to hardware resources and/or configuration settings.
  8.      -x proxy_address[:port]
	     Requests that nc should connect to destination using a proxy at
	     proxy_address and port.  If port is not specified, the well-known
	     port for the proxy protocol is used (1080 for SOCKS, 3128 for
	     HTTPS).

  9.      -X proxy_protocol
	     Requests that nc should use the specified protocol when talking to
	     the proxy server.	Supported protocols are "4" (SOCKS v.4), "5"
	     (SOCKS v.5) and "connect" (HTTPS proxy).  If the protocol is not
	     specified, SOCKS version 5 is used.

  10. AUTHORS
     Original implementation by *Hobbit* <hobbit@avian.org>.
     Rewritten with IPv6 support by Eric Jackson <ericj@monkey.org>.

- **考据注**：本件是 FreeBSD 手册页服务 nc(1) 的页面文本抽取件（format=ascii，FreeBSD 15.2，页脚署 May 14, 2025）；卡目录与树内 grep 该 URL 0 命中（新源；apply 时按 sha256／source_url 二次查重）。页面记 NAME 行、SYNOPSIS、DESCRIPTION 的常见用途、-l／-z／-x／-X 等选项、CLIENT/SERVER MODEL、PORT SCANNING、AUTHORS 与 CAVEATS。
- **考据日期**：2027-01-02（V60 补证批 b234；official_doc／L3）
