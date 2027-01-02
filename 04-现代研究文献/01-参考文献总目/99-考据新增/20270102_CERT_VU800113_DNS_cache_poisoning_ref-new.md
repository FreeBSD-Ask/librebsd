# Vulnerability Note VU#800113 — Multiple DNS implementations vulnerable to cache poisoning 引用卡

- **性质**：CERT Coordination Center (CERT/CC) 页面（`https://www.kb.cert.org/vuls/id/800113/`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b245；source_url 四键查重见考据注）
- **source_url**：<https://www.kb.cert.org/vuls/id/800113/>
- **quote（逐字，5 处）**：
  1. DNS cache poisoning (sometimes referred to as cache pollution) is an attack technique that allows an attacker to introduce forged DNS information into the cache of a caching nameserver. DNS cache poisoning is not a new concept; in fact, there are published articles that describe a number of inherent deficiencies in the DNS protocol and defects in common DNS implementations that facilitate DNS cache poisoning.
  2. Because attacks against these vulnerabilities all rely on an attacker's ability to predictably spoof traffic, the implementation of per-query source port randomization in the server presents a practical mitigation against these attacks within the boundaries of the current protocol specification.
  3. Older versions of BIND 9 and BIND 8 will not be
patched as they are EOL.
  4. The DNS protocol specification includes a transaction ID field of 16 bits. If the specification is correctly implemented and the transaction ID is randomly selected with a strong random number generator, an attacker will require, on average, 32,768 attempts to successfully predict the ID.
  5. Thanks to Dan Kaminsky of IOActive for identifying the effectiveness and practicality of DNS cache poisoning, and to Paul Vixie of Internet Systems Consortium (ISC) for raising the urgency of these issues. Daniel J. Bernstein is credited with the original idea and implementation of randomized source ports in the DNS resolver.
- **考据注**：本件是 CERT/CC 漏洞说明 VU#800113（Original Release Date 2008-07-08，Last Revised 2014-04-14；HTML 经页面抽取为文本）。查重：库内 source_url 无此 URL（新源）。说明记 DNS 缓存投毒之定义与既有文献、16 位事务 ID 与 32,768 次尝试之算、按查询随机化源端口之缓解，并载 ISC 声明（BIND 9.3/9.4/9.5 提供 -P1 补丁，旧版 BIND 9 与 BIND 8 因已 EOL 不再修补）与致谢（Kaminsky、Vixie、Bernstein）。
- **考据日期**：2027-01-02（V60 补证批 b245；official_doc／L3）
