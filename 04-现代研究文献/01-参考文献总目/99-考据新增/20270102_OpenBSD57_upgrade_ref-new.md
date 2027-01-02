# OpenBSD Upgrade Guide: 5.6 to 5.7 引用卡

- **性质**：The OpenBSD Project 页面（`https://www.openbsd.org/faq/upgrade57.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b241；source_url 四键查重见考据注）
- **source_url**：<https://www.openbsd.org/faq/upgrade57.html>
- **quote（逐字，1 处）**：
  1. Sendmail has been removed from the base OS, but is available as a package in 5.7. The standard MTA is now smtpd(8). To switch to smtpd, make sure that no important mail is waiting in Sendmail's queue, remove the sendmail crontab entry from root's crontab, edit /etc/mailer.conf to make sure only smtpd is run, and run newaliases.
- **考据注**：本件是 OpenBSD 5.7 升级指南页（openbsd.org/faq/upgrade57.html，HTML，标签剥离、空白归一后读出）。查重：库内 openbsd.org 的 ref 为发行说明页（如 ref12898 为 56.html），本 URL 0 条；V60 树内 grep 0 命中（新源）。页面记 Sendmail 已从基本系统移除、5.7 起以软件包提供，标准 MTA 为 smtpd(8)，并列出切换步骤；新安装推荐 smtpd(8) 等为基本系统内替代。
- **考据日期**：2027-01-02（V60 补证批 b241；official_doc／L3）
