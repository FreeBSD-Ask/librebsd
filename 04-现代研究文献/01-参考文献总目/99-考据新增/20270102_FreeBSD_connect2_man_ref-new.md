# connect(2) — FreeBSD Manual Pages 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=connect&sektion=2&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b229；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=connect&sektion=2&format=ascii>
- **quote（逐字，2 处）**：
  1.      The s argument is a socket.  If it is of type SOCK_DGRAM, this call
     specifies the peer with which the socket is to be associated; this address
     is that to which datagrams are to be sent, and the only address from which
     datagrams are to be received.  If the socket is of type SOCK_STREAM, this
     call attempts to make a connection to another socket.
  2. Generally, stream sockets may
     successfully connect() only once; datagram sockets may use connect()
     multiple times to change their association.  Datagram sockets may dissolve
     the association by connecting to an invalid address, such as a null
     address.
- **考据注**：本件是 FreeBSD 手册页服务 connect(2) 的页面文本抽取件（format=ascii，FreeBSD 15.2）；卡目录与 V60／V56 树内 grep 该 URL 0 命中（新源；apply 时按 sha256／source_url 二次查重）。页面记 connect() 对 SOCK_DGRAM 与 SOCK_STREAM 的分支、连接次数、EISCONN／EINPROGRESS／ECONNREFUSED 等错误，HISTORY 记 connect() 出现于 4.2BSD。
- **考据日期**：2027-01-02（V60 补证批 b229；official_doc／L3）
