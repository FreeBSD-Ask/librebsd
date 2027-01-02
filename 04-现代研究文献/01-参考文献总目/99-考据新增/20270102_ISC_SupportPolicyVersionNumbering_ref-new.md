# ISC's Software Support Policy and Version Numbering 引用卡

- **性质**：Internet Systems Consortium (ISC) 页面（`https://kb.isc.org/docs/aa-00896`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b247；source_url 四键查重见考据注）
- **source_url**：<https://kb.isc.org/docs/aa-00896>
- **quote（逐字，5 处）**：
  1. We have four types of major BIND 9 versions: Development, Stable, Extended Support (ESV), and Supported Preview (also known as "Subscription," or -S).
  2. Each even-numbered version is supported for a total of 4 years. It begins as a stable version, as it matures it is labelled as Extended Support, and finally, it receives vulnerability fixes only.
  3. Development versions are maintained for 24 months. At the end of the 24-month period, the stabilized Development version is re-labeled and re-released as the next Stable version, and we will begin a new Development branch.
  4. Stable branches of BIND get minor feature updates and bug fixes for approximately 12 months, but then are put into Extended Support mode and receive only critical fixes and eventually, only security patches. Within a Stable branch, users should be able to update from one minor version to another without worrying about a break in backward-compatibility.
  5. We observe a holiday freeze on announcing vulnerabilities over the year-end holiday period: this tends to mean Q1 frequently includes a security release, making Q2 a better target for a new stable version.
- **考据注**：本件是 ISC 知识库文章 aa-00896（页面标注 Updated on Nov 25, 2026；Published on Nov 1, 2014），记 BIND 9 与 Kea、Stork 的版本支持政策与版本编号。查重：references_fulltext 库 source_url 含 kb.isc.org 者零条、含 isc.org 者仅 ref11654（licenses）与 ref2512（bindhistory），V60 树内无此 URL，故新建。HTML 经页面抽取转文本，引文按抽取文本逐字。页面记：BIND 9 大版本分 Development、Stable、Extended Support（ESV）与 Supported Preview（-S）四类；偶数号版本共支持四年，先 Stable 后 ESV，末段只收漏洞修补；Stable 分支约十二个月内收小特性与缺陷修补；开发版维护二十四个月；年末假日期间不宣布漏洞，故新稳定版多定在第二季度。
- **考据日期**：2027-01-02（V60 补证批 b247；official_doc／L3）
