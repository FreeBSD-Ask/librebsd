# traceroute(8) — FreeBSD Manual Pages 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=traceroute&sektion=8&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b231；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=traceroute&sektion=8&format=ascii>
- **quote（逐字，9 处）**：
  1.      This program attempts to trace the route an IP packet would follow to some
     internet host by launching UDP probe packets with a small TTL (time to
     live) then listening for an ICMP "time exceeded" reply from a gateway.  We
     start our probes with a TTL of one and increase by one until we get an ICMP
     "port unreachable" (which means we got to "host") or hit a max (which
     defaults to the amount of hops specified by the net.inet.ip.ttl sysctl(8)
     and can be changed with the -m flag).
  2.      We don't want the destination host to process the UDP probe packets so the
     destination port is set to an unlikely value (if some clod on the
     destination is using that value, it can be changed with the -p flag).
  3.      The Internet is a large and complex aggregation of network hardware,
     connected together by gateways.  Tracking the route one's packets follow
     (or finding the miscreant gateway that's discarding your packets) can be
     difficult.  traceroute utilizes the IP protocol `time to live' field and
     attempts to elicit an ICMP TIME_EXCEEDED response from each gateway along
     the path to some host.
  4. Three probes (change with -q flag)
     are sent at each TTL setting and a line is printed showing the TTL, address
     of the gateway and round trip time of each probe.	If the probe answers
     come from different gateways, the address of each responding system will be
     printed.  If there is no response within a 5 sec. timeout interval (changed
     with the -w flag), a "*" is printed for that probe.
  5. Note that you have to
     guess what path the packets are taking cross-country since the NSFNet
     (129.140) doesn't supply address-to-name translations for its NSSes.
  6.      This program is intended for use in network testing, measurement and
     management.  It should be used primarily for manual fault isolation.
     Because of the load it could impose on the network, it is unwise to use
     traceroute during normal operations or from automated scripts.
  7.      Note that the gateways 12, 14, 15, 16 & 17 hops away either don't send ICMP
     "time exceeded" messages or send them with a TTL too small to reach us.  14
     - 17 are running the MIT C Gateway code that doesn't send "time exceeded"s.
     God only knows what's going on with 12.
  8.      The silent gateway 12 in the above may be the result of a bug in the
     4.[23]BSD network code (and its derivatives):  4.x (x <= 3) sends an
     unreachable message using whatever TTL remains in the original datagram.
     Since, for gateways, the remaining TTL is zero, the ICMP "time exceeded" is
     guaranteed to not make it back to us.
  9. A reply that returns with a TTL of 1
     is a clue this problem exists.  traceroute prints a "!" after the time if
     the TTL is <= 1.  Since vendors ship a lot of obsolete (DEC's Ultrix, Sun
     3.x) or non-standard (HP-UX) software, expect to see this problem
     frequently and/or take care picking the target host of your probes.
- **考据注**：本件是 FreeBSD 手册页服务 traceroute(8) 的页面文本抽取件（format=ascii，FreeBSD 15.2，2025-05-14）；卡目录与 references_fulltext.duckdb 以 source_url 查重 0 命中（新源）。页面记以 UDP 探测包、TTL 从一逐跳加一、侦听 ICMP time exceeded 的做法；每跳三探、印 TTL／网关／往返时间、超时印“*”；静默网关（12、14—17 跳）、4.[23]BSD 的 TTL 缺陷与 TTL=1 时印“!”的线索。
- **考据日期**：2027-01-02（V60 补证批 b231；official_doc／L3）
