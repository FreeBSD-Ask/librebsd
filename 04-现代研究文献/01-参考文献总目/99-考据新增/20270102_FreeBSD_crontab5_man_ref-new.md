# CRONTAB(5)：crontab -- tables for driving cron（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=crontab&sektion=5&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b250；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=crontab&sektion=5&format=ascii>
- **quote（逐字，2 处）**：
  1. A crontab file contains instructions to the cron(8) daemon of the general
     form: ``run this command at this time on this date''.  Each user has their
     own crontab, and commands in any given crontab will be executed as the user
     who owns the crontab.
  2. Commands are executed by cron(8) when the minute, hour, and month of year
     fields match the current time, and when at least one of the two day fields
     (day of month, or day of week) matches the current time (see ``Note''
     below).  cron(8) examines cron entries once every minute.
- **考据注**：FreeBSD 15.2 crontab(5) 手册页 ascii 本（2027-01-02 curl 直取，10,917 字节；页脚 FreeBSD 15.2／May 10, 2024；作者 Paul Vixie）。查重：库内 crontab(5) 关键词零条，新建。记：crontab 为给 cron(8) 的指令表，通式 ``run this command at this time on this date''；每用户各有 crontab；时间与日期五字段；命令由 cron(8) 在分、时、月字段匹配当前时间且两日字段至少其一匹配时执行；cron(8) 每分钟检查一次条目；用户表五字段后接命令，系统表五字段后接用户名再接命令。
- **考据日期**：2027-01-02（V60 补证批 b250；official_doc／L3）
