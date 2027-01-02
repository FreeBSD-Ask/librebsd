# FreeBSD cron(8) manual page 引用卡

- **性质**：FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=cron&sektion=8`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b248；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=cron&sektion=8>
- **quote（逐字，2 处）**：
  1. The cron utility then wakes up every minute, examining all stored crontabs,
checking each command to see if it should be run in the current minute.
  2. Additionally, cron checks each minute to see if its spool directory's
modification time (or the modification time on /etc/crontab) has changed,
and if it has, cron will then examine the modification time on all crontabs
and reload those which have changed.
- **考据注**：本件是 FreeBSD 15.2 的 cron(8) 手册页（HTML，经页面抽取为文本；页脚 FreeBSD 15.2，April 29, 2026）。查重：库内 source_url 含 man.freebsd.org 的 cron 0 条（另有 13569 为 ascii 本、URL 带 format=ascii，不同源），V60 树内 grep 该 URL 0 命中（新源）。页面记 cron 每分钟醒来一次、检查所有已存 crontab，且每分钟检查 spool 目录与 /etc/crontab 的修改时间，作者记为 Paul Vixie。
- **考据日期**：2027-01-02（V60 补证批 b248；official_doc／L3）
