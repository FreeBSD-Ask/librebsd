# DNS Survey: October 2007 引用卡

- **性质**：The Measurement Factory 页面（`http://dns.measurement-factory.com/surveys/200710.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b246；source_url 四键查重见考据注）
- **source_url**：<http://dns.measurement-factory.com/surveys/200710.html>
- **quote（逐字，2 处）**：
  1. BIND 9 | 160,925 | 84.60%

BIND 8 | 12,521 | 6.58%

Microsoft Windows DNS 2000 | 8,741 | 4.60%

PowerDNS | 2,957 | 1.55%
  2. Note that 61,684 additional nameservers could not be identified.
The percentages in the above table are based on the number of
nameservers that could be identified. Additionally, the above
table is based on distinct nameserver addresses rather
than names. This eliminates biases caused by large domain
owners that use different nameserver names, but a single
nameserver address.
- **考据注**：查重：references_fulltext 库无 measurement-factory 域名；V60 树内 grep 0 命中。本件为 2007 年 10 月 DNS 调查（Infoblox 委托），Dataset II 为权威域名服务器（251,898 个不同地址）；表格经 HTML 抽取，单元格以“ | ”分隔。Dataset II 可识别者中 BIND 9 占 84.60%、BIND 8 占 6.58%；另 61,684 台未能识别，百分比只按可识别者计。HTTPS 取源证书校验失败，故用 HTTP。
- **考据日期**：2027-01-02（V60 补证批 b246；official_doc／L3）
