# Port Scanning Techniques | Nmap Network Scanning 引用卡

- **性质**：Gordon Fyodor Lyon (Nmap Project) 页面（`https://nmap.org/book/man-port-scanning-techniques.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b234；source_url 四键查重见考据注）
- **source_url**：<https://nmap.org/book/man-port-scanning-techniques.html>
- **quote（逐字，1 处）**：
  1. TCP connect scan is the default TCP scan type when SYN scan is not an option. This is the case when a user does not have raw packet privileges. Instead of writing raw packets as most other scan types do, Nmap asks the underlying operating system to establish a connection with the target machine and port by issuing the connect system call. This is the same high-level system call that web browsers, P2P clients, and most other network-enabled applications use to establish a connection. It is part of a programming interface known as the Berkeley Sockets API. Rather than read raw packet responses off the wire, Nmap uses this API to obtain status information on each connection attempt.
- **考据注**：本件是 Nmap 官方站点《Nmap Network Scanning》第 15 章 Port Scanning Techniques 页面文本抽取件；卡目录与树内 grep 该 URL 0 命中（新源）。页面 -sT 段记 TCP connect scan 由操作系统 connect 系统调用建立连接，是未获原始套接字权限时的默认 TCP 扫描类型。
- **考据日期**：2027-01-02（V60 补证批 b234；official_doc／L3）
