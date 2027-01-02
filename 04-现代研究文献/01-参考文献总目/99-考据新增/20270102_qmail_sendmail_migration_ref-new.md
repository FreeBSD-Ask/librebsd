# Moving large sendmail sites to qmail 引用卡

- **性质**：D. J. Bernstein 页面（`https://cr.yp.to/qmail/sendmail.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b240；source_url 四键查重见考据注）
- **source_url**：<https://cr.yp.to/qmail/sendmail.html>
- **quote（逐字，2 处）**：
  1. /etc/aliases
Install
fastforward
(already included in
precompiled var-qmail packages)
so that qmail uses /etc/aliases.
fastforward understands almost all of sendmail's /etc/aliases syntax.
It doesn't support file deliveries,
but fastforward's newaliases
checks for file delivery attempts and warns you about them,
so you can set up .qmail files for those aliases.
  2. Basic configuration
Make sure that /var/qmail/control/locals
and /var/qmail/control/rcpthosts
contain all the names that were listed in sendmail's Cw.
qmail disables relaying by default.
- **考据注**：本件是 qmail 的 sendmail 迁移清单页（cr.yp.to/qmail/sendmail.html，HTML）。查重：库内无此 URL，故新建。HTML 经 b211 抽取器转文本，引文按抽取文本逐字。页面记：升级自 sendmail 至 qmail 1.03 的兼容项清单——.forward 用 dot-forward、/var/spool/mail 用 /var/qmail/rc、/etc/aliases 用 fastforward；基本配置须把 /var/qmail/control/locals 与 rcpthosts 写全 sendmail 的 Cw 所列主机名，qmail 默认禁用中继；客户端 sendmail -bs 行为不同。
- **考据日期**：2027-01-02（V60 补证批 b240；official_doc／L3）
