# Kernel Debugging（FreeBSD Developers' Handbook 第 10 章） 引用卡

- **性质**：The FreeBSD Project 页面（`https://docs.freebsd.org/en/books/developers-handbook/kerneldebug/`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b206；source_url 四键查重见考据注）
- **source_url**：<https://docs.freebsd.org/en/books/developers-handbook/kerneldebug/>
- **quote（逐字，3 处）**：
  1. The FreeBSD kernel provides a second KDB backend for on-line debugging: gdb(4). GDB has supported remote debugging for a long time. This is done using a very simple protocol along a serial line.
  2. Unlike the other debugging methods described above, you will need two machines for doing this. One is the host providing the debugging environment, including all the sources, and a copy of the kernel binary with all the symbols in it. The other is the target machine that runs a copy of the very same kernel (optionally stripped of the debugging information).
  3. Initialize the remote debugging session (assuming the first serial port is being used) by: ( kgdb ) target remote /dev/cuau0
- **考据注**：本件是 FreeBSD Developers' Handbook 第 10 章 Kernel Debugging 正文抓取件；10.4 节记远程 GDB（gdb(4) 后端、串行线协议、target remote /dev/cuau0），10.2 节记 kgdb 与核心转储。
- **考据日期**：2027-01-01（V60 补证批 b206；official_doc／L3）
