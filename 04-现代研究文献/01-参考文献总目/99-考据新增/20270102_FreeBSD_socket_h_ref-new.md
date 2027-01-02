# FreeBSD sys/sys/socket.h (freebsd-src) 引用卡

- **性质**：The FreeBSD Project 页面（`https://raw.githubusercontent.com/freebsd/freebsd-src/main/sys/sys/socket.h`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b229；source_url 四键查重见考据注）
- **source_url**：<https://raw.githubusercontent.com/freebsd/freebsd-src/main/sys/sys/socket.h>
- **quote（逐字，1 处）**：
  1. #define	AF_MAX		47

/*
 * When allocating a new AF_ constant, please only allocate
 * even numbered constants for FreeBSD until 134 as odd numbered AF_
 * constants 39-133 are now reserved for vendors.
 */
- **考据注**：本件是 FreeBSD 源码树 sys/sys/socket.h 的 raw 文本（freebsd-src main 分支）；卡目录与树内 grep 该 URL 0 命中（新源）。源内 AF_INET 2、AF_INET6 28、AF_MAX 47，并注记新增 AF_ 常量只分配偶数号、39—133 的奇数号保留给厂商。
- **考据日期**：2027-01-02（V60 补证批 b229；official_doc／L3）
