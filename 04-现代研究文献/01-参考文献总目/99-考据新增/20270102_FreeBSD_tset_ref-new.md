# tset(1) — FreeBSD 手册页（初始化或复位终端状态） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=tset&sektion=1`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b223；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=tset&sektion=1>
- **quote（逐字，1 处）**：
  1. The reset command is useful after a program dies leaving a terminal in an abnormal state: * you may have to type <LF>reset<LF> (the line-feed character is normally control-J) to get the terminal to work, as carriage-return may no longer work in the abnormal state. * Also, the terminal will often not echo the command.
- **考据注**：本件为 FreeBSD man.cgi 的 tset(1) 渲染页（ascii 格式页抽取；页面署 FreeBSD 15.2）。查重：库内 query=tset 零行，故新建。记 reset 命令适用于程序死后把终端留在异常状态的情形，及须键入 <LF>reset<LF> 的提示。引文为 ascii 渲染页抽取后连续空白并作单空格，逐字未改。
- **考据日期**：2027-01-02（V60 补证批 b223；official_doc／L3）
