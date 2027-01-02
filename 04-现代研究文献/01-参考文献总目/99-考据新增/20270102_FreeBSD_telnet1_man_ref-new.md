# telnet(1) — FreeBSD Manual Pages 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=telnet&sektion=1&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b232；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=telnet&sektion=1&format=ascii>
- **quote（逐字，4 处）**：
  1. The telnet command is used to communicate with another host using the
     TELNET protocol.  If telnet is invoked without the host argument, it enters
     command mode, indicated by its prompt ("telnet>").  In this mode, it
     accepts and executes the commands listed below.  If it is invoked with
     arguments, it performs an open command with those arguments.
  2. Once a connection has been opened, telnet will attempt to enable the TELNET
     LINEMODE option.  If this fails, then telnet will revert to one of two
     input modes: either "character at a time" or "old line by line" depending
     on what the remote system supports.
  3. -r      Specifies a user interface similar to rlogin(1).  In this mode, the
	     escape character is set to the tilde (~) character, unless modified
	     by the -e option.
  4. In "character at a time" mode, most text typed is immediately sent to the
     remote host for processing.
- **考据注**：本件是 FreeBSD 手册页服务 telnet(1) 页面（format=ascii，FreeBSD 15.2，2022-09-29）的正文抽取件；页面记 telnet 以 TELNET 协议与另一主机通信、不带主机参数进入“telnet>”命令模式、LINEMODE 失败后回退 character at a time 与 old line by line、-r 仿 rlogin 界面。库内 source_url 查重 0 行（新源）。
- **考据日期**：2027-01-02（V60 补证批 b232；official_doc／L3）
