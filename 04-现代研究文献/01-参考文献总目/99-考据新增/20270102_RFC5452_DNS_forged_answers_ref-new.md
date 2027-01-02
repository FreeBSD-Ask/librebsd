# RFC 5452: Measures for Making DNS More Resilient against Forged Answers 引用卡

- **性质**：A. Hubert, R. van Mook 页面（`https://www.rfc-editor.org/rfc/rfc5452.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b245；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc5452.txt>
- **quote（逐字，3 处）**：
  1. If accepted uncritically, the resolver stands the chance of accepting
   data from an untrusted source.  Care must be taken to only accept
   data if it is known that the originator is authoritative for the
   QNAME or a parent of the QNAME.
  2. measures can already be taken to harden the DNS to make
   'spoofing' a recursing nameserver many orders of magnitude harder.
  3. Responses from authoritative nameservers often contain information
   that is not part of the zone for which we deem it authoritative.
- **考据注**：本件是 RFC 5452（2009 年 1 月，Standards Track，Updates 2181）的纯文本抽取件（rfc-editor.org）。查重：库内 source_url 无此 URL（新源；库内 ref11525 为 RFC 1034，非本条）。摘要记在 DNS 协议得以更全面保护之前已有措施可让欺骗解析器难上多个数量级；第 6 节记须只在确知来源对 QNAME 或其父域有权威时才接受数据。
- **考据日期**：2027-01-02（V60 补证批 b245；official_doc／L3）
