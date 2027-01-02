# shutdown(2) — FreeBSD Manual Pages 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=shutdown&sektion=2&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b229；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=shutdown&sektion=2&format=ascii>
- **quote（逐字，2 处）**：
  1.      The shutdown() system call disables sends or receives on a socket.  The how
     argument specifies the type of shutdown.  Possible values are:

     SHUT_RD	Further receives will be disallowed.

     SHUT_WR	Further sends will be disallowed.
  2.      The shutdown() system call appeared in 4.2BSD.  The SHUT_RD, SHUT_WR, and
     SHUT_RDWR constants appeared in IEEE Std 1003.1g-2000 ("POSIX.1").
- **考据注**：本件是 FreeBSD 手册页服务 shutdown(2) 的页面文本抽取件（format=ascii，FreeBSD 15.2）；卡目录与树内 grep 该 URL 0 命中（新源）。页面记 SHUT_RD／SHUT_WR／SHUT_RDWR 三值与 IMPLEMENTATION NOTES 的协议动作表，HISTORY 记 shutdown() 出现于 4.2BSD、三常量出现于 IEEE Std 1003.1g-2000。
- **考据日期**：2027-01-02（V60 补证批 b229；official_doc／L3）
