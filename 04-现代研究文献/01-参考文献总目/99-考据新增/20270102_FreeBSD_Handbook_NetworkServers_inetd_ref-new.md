# FreeBSD Handbook: Network Servers - 33.2 The inetd Super-Server 引用卡

- **性质**：FreeBSD Documentation Project 页面（`https://docs.freebsd.org/en/books/handbook/network-servers/`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b251；source_url 四键查重见考据注）
- **source_url**：<https://docs.freebsd.org/en/books/handbook/network-servers/>
- **quote（逐字，4 处）**：
  1. The inetd(8) daemon is sometimes referred to as a Super-Server because it manages connections for many services. Instead of starting multiple applications, only the inetd service needs to be started.
  2. When a connection is received for a service that is managed by inetd, it determines which program the connection is destined for, spawns a process for that program, and delegates the program a socket.
  3. Using inetd for services that are not heavily used can reduce system load, when compared to running each daemon individually in stand-alone mode.
  4. wait|nowait indicates whether or not the service is able to handle its own socket. dgram socket types must use wait while stream daemons, which are usually multi-threaded, should use nowait. wait usually hands off multiple sockets to a single daemon, while nowait spawns a child daemon for each new socket.
- **考据注**：本件是 FreeBSD 手册 Network Servers 章第 33.2 节 The inetd Super-Server（HTML，2027-01-02 curl 直取；经 script/_008_1_html2txt.py 抽取：块级元素分段、段内空白归并，引文按抽取文本逐字）。查重：库内同 URL 已有 ref13566（b247，33.7 DNS 节卡，全文仅该节两引文）；本卡为同页 33.2 inetd 节，按同页分节另立（库内 docs.freebsd.org 手册根 URL 已有 7 件、man 页同 URL 2—3 件之先例），apply 会提示 dup，非内容重复。页面记：inetd 因管理众多服务连接而称 Super-Server，只须启动 inetd 一项服务；连接到来时判定程序、派生进程并交付套接字；对不常使用的服务可降低系统负载（相比各守护进程以独立模式常驻）；默认每一行以 # 开头即不监听任何应用；wait|nowait 的套接字交出方式；许多受管守护进程无安全意识。
- **考据日期**：2027-01-02（V60 补证批 b251；official_doc／L3）
