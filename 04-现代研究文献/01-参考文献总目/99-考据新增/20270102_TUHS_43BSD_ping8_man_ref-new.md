# 4.3BSD ping(8) manual page (TUHS archive) 引用卡

- **性质**：Mike Muuss; The Regents of the University of California 页面（`https://www.tuhs.org/cgi-bin/utree.pl?file=4.3BSD/usr/man/man8/ping.8`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b230；source_url 四键查重见考据注）
- **source_url**：<https://www.tuhs.org/cgi-bin/utree.pl?file=4.3BSD/usr/man/man8/ping.8>
- **quote（逐字，2 处）**：
  1. Ping utilizes the ICMP protocol's mandatory ECHO_REQUEST datagram to elicit an ICMP ECHO_RESPONSE from a host or gateway. ECHO_REQUEST datagrams (“pings”) have an IP and ICMP header, followed by a struct timeval, and then an arbitrary number of “pad” bytes used to fill out the packet.
  2. Ping sends one datagram per second, and prints one line of output for every ECHO_RESPONSE returned. No output is produced if there is no response. If an optional count is given, only that number of requests is sent. Round-trip times and packet loss statistics are computed.
- **考据注**：本件是 TUHS utree 所载 4.3BSD 的 ping(8) 手册页 roff 源（文件头注 ping.8 6.2 (Berkeley) 5/23/86，署 1986 年 5 月 23 日，AUTHOR 段署 Mike Muuss）；卡目录与树内 grep 该 URL 0 命中（新源）。页面记 ping 以 ICMP 强制的 ECHO_REQUEST 引出 ECHO_RESPONSE、ECHO_REQUEST 带 IP／ICMP 首部后跟 struct timeval 与 pad 字节、每秒一包、对每个 ECHO_RESPONSE 打印一行并计算往返时间与丢包统计；未载命名之说。引文按 roff 宏渲染读出（同 ref10841 先例）。
- **考据日期**：2027-01-02（V60 补证批 b230；official_doc／L3）
