# VAX-UNIX Networking Support Project: Implementation Description (IEN 168) 引用卡

- **性质**：Robert F. Gurwitz (Bolt Beranek and Newman, Inc.) 页面（`https://www.rfc-editor.org/ien/ien168.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b230；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/ien/ien168.txt>
- **quote（逐字，2 处）**：
  1. Specifically,  the
     project  centers  around  an  implementation  of the DoD standard
     host-host protocol, the Transmission Control Protocol (TCP)  [4].
     TCP  allows communication with ARPANET hosts, as well as hosts on
     networks outside the ARPANET, by its  use  of  the  DoD  standard
     Internet  Protocol  (IP) [3].  The implementation is designed for
     the VAX, running VM/UNIX, the   modified  version  of  UNIX  32/V
     developed  at  the  University of California, Berkeley [1].  This
     version of UNIX includes virtual paging capabilities.
  2. Use of the "traditional" UNIX file oriented  user  interface
     is   another   operating   system   dependent   feature  of  this
     implementation.  The user will access  the  network  software  by
     means  of  standard system file I/O calls: open, close, read, and
     write.
- **考据注**：本件是 RFC Editor 所载 IEN 168 纯文本（1981 年 1 月，Robert F. Gurwitz，Bolt Beranek and Newman）；卡目录与 references_fulltext.duckdb 以 source_url 查重：ien168 0 命中（新源；apply 时按 sha256／source_url 二次查重）。报告记 VAX-UNIX Networking Support Project 为 VAX 上的 VM/UNIX（伯克利 UNIX 32/V 修改版）实现 TCP/IP，网络软件为内核常驻系统进程，用户以 open／close／read／write 等标准文件 I/O 调用访问，另设 ioctl 查询连接状态。
- **考据日期**：2027-01-02（V60 补证批 b230；official_doc／L3）
