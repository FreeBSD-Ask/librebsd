# RFC 1393: Traceroute Using an IP Option（Malkin，1993） 引用卡

- **性质**：Malkin G 页面（`https://www.rfc-editor.org/rfc/rfc1393.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b232；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc1393.txt>
- **quote（逐字，3 处）**：
  1. The disadvantages are the number of packets generated (2n, where n is
   the number of hops), the time it takes to duplicate all the nearer
   hops with each successive packet, and the fact that the path may
   change during this process.  Also, this algorithm does not trace the
   return path, which may differ from the outbound path.
  2. This document specifies a new IP option and ICMP message type which
   duplicates the functionality of the existing traceroute method while
   generating fewer packets and completing in a shorter time.
  3. The disadvantage of this method is that the traceroute function will
   have to be put into the routers.  To counter this disadvantage,
   however, is the fact that this mechanism may be easily ported to a
   new IP version.
- **考据注**：本件是 RFC 1393 全文（IETF 托管文本）的抓取件；文自标为实验协议，记既有 traceroute 的缺点（2n 报文、路径可能改变、不追踪回程路径）与以新 IP 选项加 ICMP 消息类型替代的提案（n+1 报文、可移植到新 IP 版本）。库内 source_url 与题名查重 0 行（新源）。
- **考据日期**：2027-01-02（V60 补证批 b232；official_doc／L3）
