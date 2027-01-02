# Prepare for more frequent BIND security updates 引用卡

- **性质**：Vicky Risk / Internet Systems Consortium (ISC) 页面（`https://www.isc.org/blogs/2026-05-12-bind-security-updates/`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b247；source_url 四键查重见考据注）
- **source_url**：<https://www.isc.org/blogs/2026-05-12-bind-security-updates/>
- **quote（逐字，5 处）**：
  1. For the foreseeable future, users should expect security fixes in every monthly BIND maintenance release.
  2. Although we have had an informal practice of limiting ourselves to a single security release per quarter, to relieve the pressure on operators to update frequently, the situation now demands some changes.
  3. Large language models (LLMs) are making it much easier to find software vulnerabilities in open source, lowering the bar for researchers and bad actors alike, and causing a temporary flood of vulnerability reports to us, and to many open source projects. We are currently triaging vulnerability reports, both from external reporters and our own LLM analysis, at a rate that exceeds 10X the historic levels.
  4. We develop these fixes in a private repository and merge them into the public repository right before release, to protect our users from early disclosure.
  5. We are deferring the release of the next stable branch, BIND 9.22, until at least the end of 2026.
- **考据注**：本件是 ISC 官方博客 2026 年 5 月 12 日文，宣布因大语言模型分析导致漏洞报告量超过历史水平十倍，调整 BIND 发布流程：推迟 9.22 稳定分支、9.18 按期于 2026 年 6 月底停维、每月维护发布均预期含安全修复。查重：库内无 isc.org/blogs 的 source_url，V60 树内无此 URL，故新建。HTML 经页面抽取转文本，引文按抽取文本逐字。
- **考据日期**：2027-01-02（V60 补证批 b247；news／L3）
