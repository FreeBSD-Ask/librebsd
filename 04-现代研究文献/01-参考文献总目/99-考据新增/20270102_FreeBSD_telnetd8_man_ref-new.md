# telnetd(8) — FreeBSD Manual Pages 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=telnetd&sektion=8&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b232；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=telnetd&sektion=8&format=ascii>
- **quote（逐字，2 处）**：
  1. Telnetd operates by allocating a pseudo-terminal device (see pty(4)) for a
     client, then creating a login process which has the slave side of the
     pseudo-terminal as stdin, stdout and stderr.  Telnetd manipulates the
     master side of the pseudo-terminal, implementing the TELNET protocol and
     passing characters between the remote client and the login process.
  2. The telnetd command is a server which supports the DARPA standard TELNET
     virtual terminal protocol.
- **考据注**：本件是 FreeBSD 手册页服务 telnetd(8) 页面（format=ascii，FreeBSD 15.2，2025-03-05）的正文抽取件；页面记 telnetd 支持 DARPA 标准 TELNET 虚拟终端协议、为客户端分配伪终端并创建登录进程、以主端实现 TELNET 协议并在客户端与登录进程间传递字符。库内 source_url 查重 0 行（新源）。
- **考据日期**：2027-01-02（V60 补证批 b232；official_doc／L3）
