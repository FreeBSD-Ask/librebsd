# listen(2) — FreeBSD Manual Pages 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=listen&sektion=2&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b229；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=listen&sektion=2&format=ascii>
- **quote（逐字，1 处）**：
  1.      To accept connections, a socket is first created with socket(2), a
     willingness to accept incoming connections and a queue limit for incoming
     connections are specified with listen(), and then the connections are
     accepted with accept(2).  The listen() system call applies only to sockets
     of type SOCK_STREAM or SOCK_SEQPACKET.
- **考据注**：本件是 FreeBSD 手册页服务 listen(2) 的页面文本抽取件（format=ascii，FreeBSD 15.2）；卡目录与树内 grep 该 URL 0 命中（新源）。页面记 socket→listen→accept 的次序、backlog 队列上限与 ECONNREFUSED／静默丢弃，listen() 仅适用于 SOCK_STREAM 或 SOCK_SEQPACKET。
- **考据日期**：2027-01-02（V60 补证批 b229；official_doc／L3）
