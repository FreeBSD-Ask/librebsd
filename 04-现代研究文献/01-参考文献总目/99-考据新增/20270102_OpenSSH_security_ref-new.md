# OpenSSH: Security（OpenSSH 安全页面） 引用卡

- **性质**：OpenSSH Project 页面（`https://www.openssh.com/security.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b259；source_url 四键查重见考据注）
- **source_url**：<https://www.openssh.com/security.html>
- **quote（逐字，2 处）**：
  1. OpenSSH is developed with the same rigorous security process that the OpenBSD group is famous for.
  2. February 18, 2025 ssh(1) in OpenSSH versions 6.8p1 to 9.9p1 (inclusive). VerifyHostKeyDNS server impersonation. A logic error in ssh(1) allowed an on-path attacker to impersonate any server when the VerifyHostKeyDNS option is enabled. This option is disabled by default. This vulnerability has been assigned CVE-2025-26465. For more information, please refer to the release notes and the report from the Qualys Security Advisory Team who discovered the bug.
- **考据注**：OpenSSH 官方安全页面（2027-01-02 curl 直取，25,768 字节 HTML；页内最新条目 December 28, 2026）。查重：库内无 openssh.com/security.html 记录（openssh.org/security 亦无），新建。记：首段称 OpenSSH 以 OpenBSD 组成名的同一严格安全流程开发，安全报告发私有开发者列表 <openssh@openssh.org>；页面逐条列漏洞（2026-12-28 ssh(1) 多路复用代理模式 use-after-free；2025-04-09 sshd(8) DisableForwarding；2025-02-18 ssh(1) VerifyHostKeyDNS 冒充 CVE-2025-26465 与 sshd(8) 预认证 DoS CVE-2025-26466，均注 Qualys Security Advisory Team 发现；2024-07-01 sshd(8) 竞态 RCE 等）。
- **考据日期**：2027-01-02（V60 补证批 b259；official_doc／L3）
