# ping(8) — FreeBSD Manual Pages 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=ping&sektion=8&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b231；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=ping&sektion=8&format=ascii>
- **quote（逐字，8 处）**：
  1.      The ping utility invoked with an IPv4 target (IPv4-host or
     IPv4-mcast-group) uses the ICMP protocol's mandatory ECHO_REQUEST datagram
     to elicit an ICMP ECHO_RESPONSE from a host or gateway.
  2.      When invoked with an IPv6 target (IPv6-host), it uses the ICMPv6 protocol's
     mandatory ICMP6_ECHO_REQUEST datagram to elicit an ICMP6_ECHO_REPLY.
     ICMP6_ECHO_REQUEST datagrams have an IPv6 header and ICMPv6 header
     formatted as documented in RFC 2463.
  3.      When using ping for fault isolation, it should first be run on the local
     host, to verify that the local network interface is up and running.  Then,
     hosts and gateways further and further away should be "pinged".  Round-trip
     times and packet loss statistics are computed.
  4.      This program is intended for use in network testing, measurement and
     management.  Because of the load it can impose on the network, it is unwise
     to use ping during normal operations or from automated scripts.
  5.      The original ping utility was written by Mike Muuss while at the US Army
     Ballistics Research Laboratory.
  6.      The ping utility appeared in 4.3BSD.  The ping6 utility with IPv6 support
     first appeared in the WIDE Hydrangea IPv6 protocol stack kit.
  7.      The ping6 utility was merged to ping in Google Summer of Code 2019.
  8.      The maximum possible value of this field is 255, and some Unix systems set
     the TTL field of ICMP ECHO_REQUEST packets to 255.  This is why you will
     find you can "ping" some hosts, but not reach them with telnet(1) or
     ftp(1).
- **考据注**：本件是 FreeBSD 手册页服务 ping(8) 的页面文本抽取件（format=ascii，FreeBSD 15.2，2025-12-04）；卡目录与 references_fulltext.duckdb 以 source_url 查重 0 命中（新源）。页面记 IPv4 用 ICMP 强制的 ECHO_REQUEST、IPv6 用 ICMPv6 强制的 ICMP6_ECHO_REQUEST、故障隔离的逐段次序与“不宜日常运行或自动脚本”的限定，HISTORY 记 ping 出现于 4.3BSD、ping6 于 2019 年 GSoC 并入 ping。
- **考据日期**：2027-01-02（V60 补证批 b231；official_doc／L3）
