# nc(1) - OpenBSD manual pages 引用卡

- **性质**：The OpenBSD Project 页面（`https://man.openbsd.org/nc.1`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b234；source_url 四键查重见考据注）
- **source_url**：<https://man.openbsd.org/nc.1>
- **quote（逐字，3 处）**：
  1. The nc (or netcat) utility is used for just about anything under the sun involving TCP, UDP, or Unix-domain sockets. It can open TCP connections, send UDP packets, listen on arbitrary TCP and UDP ports, do port scanning, and deal with both IPv4 and IPv6. Unlike telnet(1), nc scripts nicely, and separates error messages onto standard error instead of sending them to standard output, as telnet(1) does with some.
  2. Only scan for listening daemons, without sending any data to them. Cannot be used together with -l.
  3. Use TLS to connect or listen. Cannot be used together with any of the options -FuU.
- **考据注**：本件是 OpenBSD 手册页服务 nc(1) 的页面文本抽取件（OpenBSD-current，页脚署 June 24, 2025）；卡目录与树内 grep 该 URL 0 命中（新源）。页面记 NAME 行、DESCRIPTION、常见用途、-l／-z／-c 等选项与 CAVEATS。
- **考据日期**：2027-01-02（V60 补证批 b234；official_doc／L3）
