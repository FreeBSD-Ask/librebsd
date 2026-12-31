# FreeBSD ports security/libressl（Makefile） 引用卡

- **性质**：The FreeBSD Project 官方页面（`https://cgit.freebsd.org/ports/plain/security/libressl/Makefile`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b204；source_url 四键查重见考据注）
- **source_url**：<https://cgit.freebsd.org/ports/plain/security/libressl/Makefile>
- **quote（逐字，4 处）**：
  1. COMMENT=	Free version of the SSL/TLS protocol forked from OpenSSL
  2. default_CONFLICTS_INSTALL=	openssl openssl[134]*
  3. PORTNAME=	libressl
  4. FLAVORS=	default libtls
- **考据注**：本件是 FreeBSD ports 仓库 security/libressl 的 Makefile 原文（cgit 抓取件）；记 COMMENT、FLAVORS（default／libtls）、与 openssl 包的 CONFLICTS_INSTALL。
- **考据日期**：2027-01-01（V60 补证批 b204；official_doc／L3）
