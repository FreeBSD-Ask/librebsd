# pts(4) — FreeBSD 手册页（伪终端驱动） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=pts&sektion=4`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b228；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=pts&sektion=4>
- **quote（逐字，1 处）**：
  1. The pts driver provides support for a device-pair termed a pseudo-terminal.
A pseudo-terminal is a pair of character devices, a master device and a
slave device.  The slave device provides to a process an interface
identical to that described in tty(4).  However, whereas all other devices
which provide the interface described in tty(4) have a hardware device of
some sort behind them, the slave device has, instead, another process
manipulating it through the master half of the pseudo-terminal.  That is,
anything written on the master device is given to the slave device as input
and anything written on the slave device is presented as input on the
master device.
- **考据注**：本件为 FreeBSD 15.2 手册页 pts(4) 的 ASCII 页面文本（页面日期 October 28, 2019）。查重：库内无 pts(4) 条目，故新建。页面记伪终端为主从一对字符设备、从设备接口与 tty(4) 相同、由另一进程经主半操纵，以及 TIOCPKT 等 ioctl 与 4.2BSD 首见、FreeBSD 8.0 改由 pts 驱动。
- **考据日期**：2027-01-02（V60 补证批 b228；official_doc／L3）
