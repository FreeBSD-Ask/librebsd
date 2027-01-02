# socket(2) — FreeBSD 手册页（创建通信端点） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=socket&sektion=2`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b228；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=socket&sektion=2>
- **quote（逐字，7 处）**：
  1. The domain argument specifies a communications domain within which
communication will take place; this selects the protocol family which
should be used.  These families are defined in the include file
<sys/socket.h>.  The currently understood formats are:
  2. Each protocol family is connected to an address family, which has the same
name except that the prefix is "AF_" in place of "PF_".  Other protocol
families may be also defined, beginning with "PF_", with corresponding
address families.
  3. The socket has the indicated type, which specifies the semantics of
communication.  Currently defined types are:

	   SOCK_STREAM	   Stream socket,
	   SOCK_DGRAM	   Datagram socket,
	   SOCK_RAW	   Raw-protocol interface,
	   SOCK_SEQPACKET  Sequenced packet stream
  4. The protocol argument specifies a particular protocol to be used with the
socket.  Normally only a single protocol exists to support a particular
socket type within a given protocol family.  However, it is possible that
many protocols may exist, in which case a particular protocol must be
specified in this manner.	The protocol number to use is particular to the
"communication domain" in which communication is to take place; see
protocols(5).  The protocol argument may be set to zero (0) to request the
default implementation of a socket type for the protocol, if any.
  5. The SOCK_STREAM socket is supported by the following protocol families:
PF_INET, PF_INET6, PF_UNIX, PF_BLUETOOTH, PF_HYPERV, and PF_INET_SDP.  Out-
of-band data transmission mechanism is supported for stream sockets of
PF_INET and PF_INET6 protocol families.
  6. The SOCK_DGRAM socket is supported by the following protocol families:
PF_INET, PF_INET6, PF_UNIX, PF_NETGRAPH, and PF_NETLINK.
  7. The SOCK_SEQPACKET socket is supported by the following protocol families:
PF_INET, PF_INET6, and PF_UNIX.
- **考据注**：本件为 FreeBSD 15.2 手册页 socket(2) 的 ASCII 页面文本（页面日期 September 28, 2025）。查重：库内既有 socket 记载为 4.4BSD TUHS socket.2（b004 新建）与 POSIX.1-2017 socket() 页（b017 新建），均与 FreeBSD 15.2 手册页不同源；2027-01-02 在 99-考据新增 检索无 man.freebsd.org 的 socket(2) 卡片，故新建。页面记 domain／type／protocol 三参数的分工、各类型与协议族的支持矩阵、POSIX 一致性声明与 4.2BSD 首见。
- **考据日期**：2027-01-02（V60 补证批 b228；official_doc／L3）
