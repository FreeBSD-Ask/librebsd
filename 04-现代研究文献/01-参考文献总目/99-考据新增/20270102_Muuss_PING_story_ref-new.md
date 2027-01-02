# The Story of the PING Program（Mike Muuss） 引用卡

- **性质**：Mike Muuss 页面（`https://web.archive.org/web/20241209123243/https://ftp.arl.army.mil/~mike/ping.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b231；source_url 四键查重见考据注）
- **source_url**：<https://web.archive.org/web/20241209123243/https://ftp.arl.army.mil/~mike/ping.html>
- **quote（逐字，8 处）**：
  1. I was insanely jealous when Van Jacobson of LBL used my
kernel ICMP support to write TRACEROUTE, by realizing that he could get
ICMP Time-to-Live Exceeded messages when pinging by modulating the IP
time to life (TTL) field.  I wish I had thought of that! :-)
Of course, the real traceroute uses UDP datagrams because
routers aren't supposed to generate ICMP error messages for ICMP messages.
  2. In December of 1983 I encountered some odd behavior of
the IP network at BRL.
Recalling Dr. Mills' comments, I quickly coded up the PING
program, which revolved around opening an ICMP style SOCK_RAW AF_INET
Berkeley-style socket().
  3. The best ping story I've ever heard was told to me at a USENIX conference,
where a network administrator with an intermittent Ethernet had linked
the ping program to his vocoder program, in essence writing:

ping goodhost | sed -e 's/.*/ping/' | vocoder

He wired the vocoder's output into his office stereo and turned up
the volume as loud as he could stand.  The computer sat there shouting
"Ping, ping, ping..." once a second,
and he wandered through the building wiggling Ethernet
connectors until the sound stopped.  And that's how he found the
intermittent failure.
  4. The folks at Berkeley eagerly took back my kernel modifications and the
PING source code, and it's been a standard part of Berkeley UNIX ever since.
Since it's free, it has been ported to many systems since then,
including Microsoft Windows95 and WindowsNT.
  5. Ping is a little thousand-line hack that I wrote in an evening which
practically everyone seems to know about. :-)
  6. I named it after the sound that a
sonar makes, inspired by the whole principle of echo-location.
In college I'd done a lot of modeling of sonar and radar systems,
so the "Cyberspace" analogy seemed very apt.
It's exactly the same paradigm applied to a new problem domain:
ping uses timed IP/ICMP ECHO_REQUEST and ECHO_REPLY packets
to probe the "distance" to the target machine.
  7.  My original impetus for writing PING for 4.2a BSD UNIX came from
an offhand remark in July 1983 by Dr. Dave Mills while we were attending
a DARPA meeting in Norway, in which he described some work that he
had done on his "Fuzzball" LSI-11 systems to measure path latency
using timed ICMP Echo packets.
  8.  Phil Dykstra added ICMP Record Route support to PING, but in those
early days few routers processed them, making this feature almost
useless. The limitation on the number of hops that could be recorded
in the IP header precluded this from measuring very long paths.
- **考据注**：本件是 Wayback Machine 对 ftp.arl.army.mil/~mike/ping.html 的 2024-12-09 快照文本抽取件（原站 ftp.arl.army.mil 已不可直连，改取存档）；卡目录与 references_fulltext.duckdb 以 source_url 查重 0 命中（新源）。页面记 ping 起于 1983 年 12 月 BRL 的排障、命名取自声纳回声、伯克利取回源码、Van Jacobson 借内核 ICMP 支持写出 traceroute，以及声码器找断线的运维故事。
- **考据日期**：2027-01-02（V60 补证批 b231；talk_interview／L3）
