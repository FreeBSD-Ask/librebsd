# ssh(1) — FreeBSD Manual Pages（OpenSSH remote login client） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=ssh&sektion=1&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b233；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=ssh&sektion=1&format=ascii>
- **quote（逐字，2 处）**：
  1. ssh (SSH client) is a program for logging into a remote machine and for
     executing commands on a remote machine.  It is intended to provide secure
     encrypted communications between two untrusted hosts over an insecure
     network.  X11 connections, arbitrary TCP ports and Unix-domain sockets can
     also be forwarded over the secure channel.
  2. [Note to the administrator: /etc/hosts.equiv, ~/.rhosts, and the
     rlogin/rsh protocol in general, are inherently insecure and should be
     disabled if security is desired.]
- **考据注**：本件是 FreeBSD 手册页服务 ssh(1) 的页面文本抽取件（format=ascii，FreeBSD 15.2）；references_fulltext 按该 URL 查重 0 命中（新源；apply 时按 sha256／source_url 二次查重）。页面记 ssh 以安全加密通信接替远程登录，并注 /etc/hosts.equiv、~/.rhosts 与 rlogin/rsh 协议本身不安全。
- **考据日期**：2027-01-02（V60 补证批 b233；official_doc／L3）
