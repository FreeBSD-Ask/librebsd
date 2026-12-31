# OpenNTPD: Features（特性页） 引用卡

- **性质**：The OpenBSD Project 官方页面（`https://www.openntpd.org/features.html`）
- **数据库**：新建 ref（2026-12-31 V60 补证批 b200；source_url 四键查重：库内无 openntpd.org）
- **source_url**：<https://www.openntpd.org/features.html>
- **quote（逐字，3 处）**：
  1. Support for validation of received NTP time against an HTTPS-secured secondary source.
  2. Privilege separation that isolates the unprivileged networking code from the privileged time-setting code.
  3. Privilege-separated DNS support that works dynamically during runtime, permitting late resolution even if the network is down at startup.
- **考据注**：本件是 OpenNTPD 特性页（features.html）正文抓取件；页面列十项特性，含权限分离、chroot、动态 DNS 解析、细粒度时间调整、HTTPS 二次源校验、安全引导、rdomain 隔离、ntpctl 查询等。
- **考据日期**：2026-12-31（V60 补证批 b200；official_doc／L3）
