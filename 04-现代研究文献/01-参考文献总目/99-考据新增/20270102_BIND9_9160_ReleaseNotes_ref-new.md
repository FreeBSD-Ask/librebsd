# Release Notes for BIND Version 9.16.0 引用卡

- **性质**：Internet Systems Consortium 页面（`https://ftp.isc.org/isc/bind9/9.16.0/RELEASE-NOTES-bind-9.16.0.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b244；source_url 四键查重见考据注）
- **source_url**：<https://ftp.isc.org/isc/bind9/9.16.0/RELEASE-NOTES-bind-9.16.0.txt>
- **quote（逐字，3 处）**：
  1. A new asynchronous network communications system based on libuv is now
    used by named for listening for incoming requests and responding to
    them.
  2. As of BIND 9.13/9.14, BIND has adopted the "odd-unstable/even-stable"
release numbering convention.
  3. To build on UNIX-like systems, BIND requires support for POSIX.1c threads
(IEEE Std 1003.1c-1995), the Advanced Sockets API for IPv6 (RFC 3542), and
standard atomic operations provided by the C compiler.
- **考据注**：本件为 ISC ftp 站 BIND 9.16.0 发行说明纯文本（2020-03-06）。查重：库内 ftp.isc.org 的 source_url 零条，V60 树内无此 URL，故新建。页面记：BIND 9.16 为稳定分支；自 9.13/9.14 起采用奇开发、偶稳定编号；named 改用基于 libuv 的新异步网络通信系统；UNIX 类系统构建需 POSIX.1c 线程、IPv6 高级套接字 API（RFC 3542）与 C 编译器原子操作。引文按文本原文逐字。
- **考据日期**：2027-01-02（V60 补证批 b244；official_doc／L3）
