# FreeBSD src commit 3881628990a1a5754835d2894df09f471fef7547: IPv6 support for syslogd 引用卡

- **性质**：Hajimu UMEMOTO 页面（`https://cgit.freebsd.org/src/patch/?id=3881628990a1a5754835d2894df09f471fef7547`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b251；source_url 四键查重见考据注）
- **source_url**：<https://cgit.freebsd.org/src/patch/?id=3881628990a1a5754835d2894df09f471fef7547>
- **quote（逐字，1 处）**：
  1. IPv6 support for syslogd.

Reviewed by:	freebsd-current
Obtained from:	NetBSD
- **考据注**：本件是 FreeBSD 源码树提交 3881628990a1a5754835d2894df09f471fef7547 的 cgit patch 纯文本（Hajimu UMEMOTO <ume@FreeBSD.org>，2000-12-16 18:25:48 +0000；Reviewed by: freebsd-current；Obtained from: NetBSD；svn revision 70099；2027-01-02 curl 直取，23,746 字节）。查重：库内 source_url 与提交号零条，V60 树内无此 URL，故新建。补丁在 syslogd.8 加入 .It Fl 4／.It Fl 6，getopt 串扩为 46Aa:df:kl:m:np:suv，case '4' 设 family = PF_INET、case '6' 设 family = PF_INET6（#ifdef INET6）；提交记 Obtained from NetBSD。
- **考据日期**：2027-01-02（V60 补证批 b251；official_doc／L3）
