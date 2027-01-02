# BIND 9.0.0 发行包（README、Administrator Reference Manual、COPYRIGHT、doc/misc/migration、CHANGES） 引用卡

- **性质**：Internet Software Consortium 页面（`https://downloads.isc.org/isc/bind9/9.0.0/bind-9.0.0.tar.gz`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b245；source_url 四键查重见考据注）
- **source_url**：<https://downloads.isc.org/isc/bind9/9.0.0/bind-9.0.0.tar.gz>
- **quote（逐字，24 处）**：
  1. BIND 9 is now fully
multithreaded, allowing full utilization of multiprocessor systems for
installations that need it.
  2. BIND 9 currently requires a UNIX system with an ANSI C compiler,
	basic POSIX support, and a good pthreads implementation.
  3. BIND version 9 is a major rewrite of nearly all aspects of the
	underlying BIND architecture.  Some of the important features of
	BIND 9 are:
  4. BIND 9 is designed to be mostly upwards compatible with BIND 8, but
there is still a number of caveats you should be aware of when
upgrading an existing BIND 8 installation to use BIND 9.
  5. BIND 9 configuration is broadly similar to BIND 8.x; however, there are a
few new areas of configuration, such as views. BIND 8.x configuration files
should work with few alterations in BIND 9, although more complex
configurations should be reviewed to check if they can be more efficiently
implemented using the new features found in BIND 9.
  6. named-xfer         This option is obsolete. It was used in BIND 8 to
                    specify the pathname to the named-xfer program. In
                    BIND 9, no separate named-xfer program is needed; its
                    functionality is built into the name server.
  7. In BIND 9, named refuses to start if it detects an error in
named.conf.  Earlier versions would start despite errors, causing the
server to run with a partial configuration.
  8. BIND 9.0.0 supports most, but not all but not of the named.conf
options of BIND 8.  Unimplemented options include those for selective
(per-domain) forwarding, sortlists, statistics, and process limits;
for a complete list, see doc/misc/options.
  9. If your named.conf file uses an unimplemented option, named will log a
warning message.  A message is also logged about each option whose
default has changed unless the option is set explicitly in named.conf.
  10. Permission to use, copy, modify, and distribute this software for any
purpose with or without fee is hereby granted, provided that the above
copyright notice and this permission notice appear in all copies.
  11. Stub zones are not a standard part of the DNS; they are a
         peculiarity of BIND 4 and BIND 8 that relies heavily on the
         particular way the zone data is structured in those servers.
         BIND 9 attempts to emulate the BIND 4/8 stub zone feature for
         backwards compatibility, but we do not recommend its use in new
         configurations.
  12. BIND 4 configuration files can be converted to the new format using the
shell script
contrib/named-bootconf/named-bootconf.sh.
  13. The options statement sets up global options to be used by BIND. This
statement may appear only once in a configuration file. If more than one
occurrence is found, the first occurrence determines the actual options
used, and a warning will be generated. If there is no options statement, an
options block with each option set to its default will be used.
  14. In BIND 9, ACL names are case sensitive.  In BIND 8 they were case
insensitive.
  15. Another difference is that the "logging" statement only takes effect
after the entire named.conf file has been read.  This means that when
the server starts up, any messages about errors in the configuration
file are always logged to the default destination (syslog) when the
server first starts up, regardless of the contents of the "logging"
statement.  In BIND 8, the new logging configuration took effect
immediately after the "logging" statement was read.
  16. BIND 8 allowed you to omit all TTLs from a zone file, and used the
value of the SOA MINTTL field as a default for missing TTL values.
  17. BIND 8 supports a nonstandard master file directive "$GENERATE" for
automatically generating multiple instances of certain RRs from a
template.  This directive is currently unimplemented in BIND 9.
  18. Warn if the obsolete option "maintain-ixfr-base"
			is specified in named.conf. [RT #306]
  19. Warn if the unimplemented option "statistics-file"
			is specified in named.conf. [RT #301]
  20. The DNSSEC and IPv6 features of BIND 9 may prove to be quite CPU intensive
however, so organizations that make heavy use of these features may wish to
consider larger systems for these applications.
  21. CPU requirements for BIND 9 range from i486-class machines for serving of
static zones without caching, to enterprise-class machines if you intend to
process many dynamic updates and DNSSEC signed zones, serving many thousands
of queries per second.
  22. BIND 9.0.0 is the first "general availability" release of BIND
	version 9. It is aimed at early adopters and those who wish to 
	make use of new 9.0 features, such as IPv6 and DNSSEC secure
  23. Building with gcc is not supported, unless gcc is the vendor's usual
	compiler (e.g. the various BSD systems, Linux).
  24. BIND version 9 development has been underwritten by the following
	organizations:

		Sun Microsystems, Inc.
		Hewlett Packard
		Compaq Computer Corporation
		IBM
		Process Software Corporation
		Silicon Graphics, Inc.
		Network Associates, Inc.
		U.S. Defense Information Systems Agency
		USENIX Association
		Stichting NLnet - NLnet Foundation
- **考据注**：本件是 BIND 9.0.0 源码发行包（CHANGES 记 9.0.0 released，包内文件日期 2000-09-16），取证文件为包内 README、doc/arm/Bv9ARM.txt、COPYRIGHT、doc/misc/migration、CHANGES。查重：references_fulltext 库 source_url 无此 URL（新源；apply 时按 sha256／source_url 二次查重）。README 记 BIND 9 为架构重写并需良好 pthreads 实现；ARM 记 BIND 9 现已完全多线程化、配置与 BIND 8.x 大体相似、named-xfer 等选项标 obsolete；migration 记大体向上兼容与配置差异；COPYRIGHT 为 ISC 许可文句。
- **考据日期**：2027-01-02（V60 补证批 b245；official_doc／L3）
