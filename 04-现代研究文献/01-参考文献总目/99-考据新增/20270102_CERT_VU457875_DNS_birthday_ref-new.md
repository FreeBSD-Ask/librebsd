# Vulnerability Note VU#457875 — Various DNS service implementations generate multiple simultaneous queries for the same resource record 引用卡

- **性质**：CERT Coordination Center (CERT/CC) 页面（`https://www.kb.cert.org/vuls/id/457875/`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b245；source_url 四键查重见考据注）
- **source_url**：<https://www.kb.cert.org/vuls/id/457875/>
- **quote（逐字，3 处）**：
  1. Various implementations of DNS services may allow multiple simultaneous queries for the same resource record, allowing an attacker to apply probabilistic techniques to improve their odds of successful DNS spoofing.
  2. When performed against a caching nameserver, this can result in cache poisoning; however, similar techniques could be applied to some stub resolvers as well.
  3. The only distinction between this attack and the traditional brute-force approach (1 query with multiple spoofed replies) is the generation of multiple simultaneous queries.
- **考据注**：本件是 CERT/CC 漏洞说明 VU#457875（Original Release Date 2002-11-19，Last Revised 2004-10-18；HTML 经页面抽取为文本）。查重：库内 source_url 无此 URL（新源；库内 ref13073 为 CERT 漏洞库总页，非本条）。说明记多种 DNS 实现可对同一资源记录生成多个同时在途查询，攻击者得以用生日攻击提高欺骗几率，对缓存域名服务器可致缓存投毒。
- **考据日期**：2027-01-02（V60 补证批 b245；official_doc／L3）
