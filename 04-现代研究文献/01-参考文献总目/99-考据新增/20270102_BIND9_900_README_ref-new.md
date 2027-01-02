# BIND 9.0.0 源码发行包（README 与 doc/misc/migration） 引用卡

- **性质**：Internet Systems Consortium 页面（`https://ftp.isc.org/isc/bind/9.0.0/bind-9.0.0.tar.gz`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b244；source_url 四键查重见考据注）
- **source_url**：<https://ftp.isc.org/isc/bind/9.0.0/bind-9.0.0.tar.gz>
- **quote（逐字，4 处）**：
  1. BIND version 9 is a major rewrite of nearly all aspects of the
	underlying BIND architecture.
  2. BIND 9 is designed to be mostly upwards compatible with BIND 8, but
there is still a number of caveats you should be aware of when
upgrading an existing BIND 8 installation to use BIND 9.
  3. In particular, applications that use the
	BIND 8 res_* functions to perform DNS queries or dynamic
	updates still need to be linked against the BIND 8 libraries.
  4. BIND 9.0.0 supports most, but not all but not of the named.conf
options of BIND 8.
- **考据注**：本件为 ISC ftp 站 BIND 9.0.0 源码发行包 bind-9.0.0.tar.gz 内的 README 与 doc/misc/migration（2000-09-16）。查重：库内 ftp.isc.org 的 source_url 零条，V60 树内无此 URL，故新建。取源方式：下载 tarball 后以 tar 解出 README 与 doc/misc/migration，引文按原文逐字（含制表符）。README 记：BIND 9 是对 BIND 架构几乎所有方面的重大改写；BIND 8 的 res_* 函数仍须链接 BIND 8 库。迁移说明记：BIND 9 设计为大体向上兼容 BIND 8，但仍有若干注意事项；BIND 9.0.0 未实现 BIND 8 的部分 named.conf 选项。
- **考据日期**：2027-01-02（V60 补证批 b244；official_doc／L3）
