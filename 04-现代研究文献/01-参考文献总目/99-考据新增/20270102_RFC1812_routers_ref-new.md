# RFC 1812: Requirements for IP Version 4 Routers（Baker 编，1995） 引用卡

- **性质**：F. Baker (Ed.) 页面（`https://www.rfc-editor.org/rfc/rfc1812.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b231；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc1812.txt>
- **quote（逐字，5 处）**：
  1.    A router MUST generate a Time Exceeded message Code 0 (In Transit)
   when it discards a packet due to an expired TTL field.  A router MAY
   have a per-interface option to disable origination of these messages
   on that interface, but that option MUST default to allowing the
   messages to be originated.
  2.    If the TTL is reduced to zero (or less), the packet MUST be
   discarded, and if the destination is not a multicast address the
   router MUST send an ICMP Time Exceeded message, Code 0 (TTL Exceeded
   in Transit) message to the source.
  3.    A router SHOULD have a configuration option that, if enabled, causes
   the router to silently ignore all ICMP echo requests; if provided,
   this option MUST default to allowing responses.
  4.       ICMP Time Exceeded messages are required because the traceroute
      diagnostic tool depends on them.
  5.    A router MUST implement an ICMP Echo server function that receives
   Echo Requests sent to the router, and sends corresponding Echo
   Replies.  A router MUST be prepared to receive, reassemble and echo
   an ICMP Echo Request datagram at least as the maximum of 576 and the
   MTUs of all the connected networks.
- **考据注**：本件为 RFC Editor 的 RFC 1812 纯文本抽取件（1995 年 6 月，Standards Track，取代 RFC 1716 与 1009）；卡目录与 references_fulltext.duckdb 以 source_url 查重 0 命中（新源）。页面 §5.2.7.3 记路由器须发 Time Exceeded（Code 0）但可设逐接口选项禁用（默认允许）；§5.3.1 记 TTL 减至零须丢弃并须回送 Time Exceeded；§4.3.3.6 记路由器须实现 Echo 服务器、可静默忽略全部回显请求（默认允许）。
- **考据日期**：2027-01-02（V60 补证批 b231；official_doc／L3）
