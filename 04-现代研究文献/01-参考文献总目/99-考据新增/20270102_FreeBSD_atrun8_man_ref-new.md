# ATRUN(8)：atrun -- run jobs queued for later execution（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=atrun&sektion=8&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b250；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=atrun&sektion=8&format=ascii>
- **quote（逐字，5 处）**：
  1. At every invocation, atrun starts all the jobs in the lowercase queues
     whose start time has elapsed.  In addition, if the load average over the
     last minute was less than the specified limit, then a maximum of one batch
     job (denoted by the uppercase queues) is started.
  2. Specify a limiting load factor, over which batch jobs should not be
	     run, instead of the default of 1.5 * number of active CPUs.
  3. For atrun to work, a cron(8) daemon must be running atrun periodically.
  4. The system crontab(5) file /etc/cron.d/at must contain the line

     */5     *	     *	     *	     *	     root    /usr/libexec/atrun

     so atrun is invoked every five minutes.
  5. The functionality of atrun should be merged into cron(8).
- **考据注**：FreeBSD 15.2 atrun(8) 手册页 ascii 本（2027-01-02 curl 直取，1,591 字节；页脚 FreeBSD 15.2／June 22, 2015）。查重：库内 atrun 关键词零条，新建。记：atrun 运行 at(1) 排队的作业；/etc/cron.d/at 须含 */5 一行；每次调用启动小写队列中启动时间已到的作业，负载低于上限时至多启动一个大写队列批处理作业；-l 负载上限默认 1.5 * number of active CPUs；WARNINGS 记须有 cron(8) 周期性运行 atrun；BUGS 记 atrun 功能应并入 cron(8)。
- **考据日期**：2027-01-02（V60 补证批 b250；official_doc／L3）
