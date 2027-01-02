# RFC 792: Internet Control Message Protocol（Postel，1981） 引用卡

- **性质**：J. Postel 页面（`https://www.rfc-editor.org/rfc/rfc792.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b231；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc792.txt>
- **quote（逐字，7 处）**：
  1. ICMP, uses the basic support of IP as if it were a higher
   level protocol, however, ICMP is actually an integral part of IP, and
   must be implemented by every IP module.
  2.       The address of the source in an echo message will be the
      destination of the echo reply message.  To form an echo reply
      message, the source and destination addresses are simply reversed,
      the type code changed to 0, and the checksum recomputed.
  3.       Time to live in seconds; as this field is decremented at each
      machine in which the datagram is processed, the value in this
      field should be at least as great as the number of gateways which
      this datagram will traverse.
  4.    The ICMP messages typically report errors in the processing of
   datagrams.  To avoid the infinite regress of messages about messages
   etc., no ICMP messages are sent about ICMP messages.
  5.       is zero it must discard the datagram.  The gateway may also notify
      the source host via the time exceeded message.
  6.       The data received in the echo message must be returned in the echo
      reply message.
  7.       The internet header plus the first 64 bits of the original


[Page 4]                                                                


September 1981                                                          
RFC 792



      datagram's data.  This data is used by the host to match the
      message to the appropriate process.  If a higher level protocol
      uses port numbers, they are assumed to be in the first 64 data
      bits of the original datagram's data.
- **考据注**：本件为 RFC Editor 的 RFC 792 纯文本抽取件（1981 年 9 月，Postel／ISI）。卡目录与 references_fulltext.duckdb 以 source_url 四键查重：rfc792 0 命中（新源）；V60／V56 树内同 URL 亦未检得。页面记 ICMP 为 IP 的一体部分、须由每个 IP 模块实现；类型 8／0 为 Echo／Echo Reply；类型 11 为 Time Exceeded；不发关于 ICMP 报文的 ICMP 报文。
- **考据日期**：2027-01-02（V60 补证批 b231；official_doc／L3）
