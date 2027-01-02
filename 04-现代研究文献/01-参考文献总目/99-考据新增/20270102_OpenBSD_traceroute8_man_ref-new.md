# traceroute(8) — OpenBSD manual pages 引用卡

- **性质**：The OpenBSD Project 页面（`https://man.openbsd.org/traceroute.8`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b232；source_url 四键查重见考据注）
- **source_url**：<https://man.openbsd.org/traceroute.8>
- **quote（逐字，5 处）**：
  1. The probe datagram length. The default is 40 bytes for IPv4 UDP and 60
      bytes for ICMP, IPv6 UDP and ICMP6.
  2. Display the TTL or hop limit value of the returned packet. This is useful
      for checking for asymmetric routing.
  3. The very first traceroute (never released)
    used ICMP ECHO_REQUEST datagrams as probe packets. During the first night of
    testing it was discovered that more than half the router vendors of the time
    would not return an ICMP TIME_EXCEEDED for an ECHO_REQUEST.
    traceroute was then changed to use UDP probe
    packets. Most modern TCP/IP implementations will now generate an ICMP error
    message to ICMP query messages, and the option to use ECHO_REQUEST probes
    was re-implemented.
  4. Change the protocol being used from UDP to a numeric protocol or a name as
      specified in /etc/protocols. This will not work
      reliably for most protocols. If set to 1 (ICMP), then ICMP Echo Request
      messages will be used (same as
      ping(8)).
  5. The traceroute command first appeared in
    4.3BSD-Reno. The traceroute6
    command first appeared in the WIDE Hydrangea IPv6 protocol stack kit.
- **考据注**：本件是 OpenBSD 手册页服务 traceroute(8) 页面（OpenBSD-current，2024-03-24）的正文抽取件；页面记 traceroute 与 traceroute6 两命令，含 datalen 默认值（IPv4 UDP 40 字节、ICMP 与 IPv6 60 字节）、-l 查非对称路由、-P 改协议、HISTORY 节（首版用 ICMP ECHO_REQUEST、改用 UDP、后重新实现 ECHO_REQUEST）与 traceroute6 出自 WIDE Hydrangea IPv6 协议栈套件。库内 source_url 查重 0 行（新源）。
- **考据日期**：2027-01-02（V60 补证批 b232；official_doc／L3）
