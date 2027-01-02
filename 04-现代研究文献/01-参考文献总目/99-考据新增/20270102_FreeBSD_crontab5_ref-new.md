# FreeBSD crontab(5) manual page 引用卡

- **性质**：FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=crontab&sektion=5`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b248；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=crontab&sektion=5>
- **quote（逐字，2 处）**：
  1. Commands are executed by cron(8) when the minute, hour, and month of year
fields match the current time, and when at least one of the two day fields
(day of month, or day of week) matches the current time (see ``Note''
below).
  2. The format of a cron command is very much the V7 standard, with a number of
upward-compatible extensions.
- **考据注**：本件是 FreeBSD 15.2 的 crontab(5) 手册页（HTML，经页面抽取为文本；页脚 FreeBSD 15.2，May 10, 2024）。查重：库内 source_url 含 man.freebsd.org 的 crontab 0 条（另有 13570 为 ascii 本、URL 带 format=ascii，不同源），V60 树内 grep 该 URL 0 命中（新源）。页面记 cron(8) 在分、时、月份字段与当前时间匹配且日或星期字段至少其一匹配时执行命令，cron(8) 每分钟检查条目一次，并记命令格式沿袭 V7 标准。
- **考据日期**：2027-01-02（V60 补证批 b248；official_doc／L3）
