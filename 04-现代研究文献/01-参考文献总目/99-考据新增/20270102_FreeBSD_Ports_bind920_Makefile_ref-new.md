# FreeBSD ports: dns/bind920/Makefile 引用卡

- **性质**：FreeBSD Ports Collection 页面（`https://raw.githubusercontent.com/freebsd/freebsd-ports/main/dns/bind920/Makefile`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b247；source_url 四键查重见考据注）
- **source_url**：<https://raw.githubusercontent.com/freebsd/freebsd-ports/main/dns/bind920/Makefile>
- **quote（逐字，2 处）**：
  1. PORTNAME=	bind
DISTVERSION=	9.20.32
.if defined(BIND_TOOLS_SLAVE)
# dns/bind-tools here
PORTREVISION=	0
.else
# dns/bind920 here
PORTREVISION=	0
.endif
CATEGORIES=	dns net
MASTER_SITES=	ISC/bind9/${DISTVERSION}
  2. MAINTAINER=	mat@FreeBSD.org
.if defined(BIND_TOOLS_SLAVE)
COMMENT=	Command line tools from BIND: delv, dig, host, nslookup...
.else
COMMENT=	BIND DNS suite with updated DNSSEC and DNS64
.endif
WWW=		https://www.isc.org/bind/

# Uncomment when bind922 comes of age. +3 years if ESV, +1year otherwise, see
# https://kb.isc.org/docs/aa-00896
# DEPRECATED=	End of life, please migrate to a newer version of BIND9
# EXPIRATION_DATE=	2028-06-30
- **考据注**：本件是 FreeBSD ports 树 dns/bind920 移植的 Makefile（纯文本，制表符分隔）。查重：库内 source_url 含 freebsd-ports 者仅 ref12446（ports CHANGES），无本 URL，V60 树内无此 URL，故新建。按原文逐字读（制表符原样保留）。页面记：PORTNAME 为 bind，DISTVERSION 钉在 9.20.32，维护者为 mat@FreeBSD.org；注释写明待 bind922 成熟时按 ISC 支持政策（aa-00896）标注 DEPRECATED 与 EXPIRATION_DATE。
- **考据日期**：2027-01-02（V60 补证批 b247；official_doc／L3）
