# AT(1)：at, batch, atq, atrm -- queue, examine or delete jobs for later execution（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=at&sektion=1&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b250；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=at&sektion=1&format=ascii>
- **quote（逐字，13 处）**：
  1. Specify the job time using the POSIX time format.	The argument
	     should be in the form [[CC]YY]MMDDhhmm[.SS] where each pair of
	     letters represents the following:
  2. Specifying a date past 2038 may not work on some systems.
  3. /var/at/jobs	     directory containing job files
     /var/at/spool	     directory containing output spool files
     /var/run/utx.active     login records
     /var/at/at.allow	     allow permission control
     /var/at/at.deny	     deny permission control
     /var/at/jobs/.lockfile  job-creation lock file
  4. For atq, shows completed but not yet deleted jobs in the queue;
	     otherwise shows the time the job will be executed.
  5. at, batch, atq, atrm -- queue, examine or delete jobs for later execution
  6. batch   executes commands when system load levels permit; in other words,
	     when the load average drops below 1.5 times number of active CPUs,
	     or the value specified in the invocation of atrun.
  7. Use the specified queue.  A queue designation consists of a single
	     letter; valid queue designations range from a to z and A to Z.  The
	     c queue is the default for at and the E queue for batch.  Queues
	     with higher letters run with increased niceness.  If a job is
	     submitted to a queue designated with an uppercase letter, it is
	     treated as if it had been submitted to batch at that time.
  8. Note that at is implemented through the cron(8) daemon by calling atrun(8)
     every five minutes.  This implies that the granularity of at might not be
     optimal for every deployment.  If a finer granularity is desired, the
     /etc/cron.d/at file can be edited and will be read by the system crontab,
     from which the SHELL and PATH environment variables are inherited.
  9. The superuser may use these commands in any case.	For other users,
     permission to use at is determined by the files /var/at/at.allow and
     /var/at/at.deny.
  10. If the file /var/at/at.allow exists, only usernames mentioned in it are
     allowed to use at.  In these two files, a user is considered to be listed
     only if the user name has no blank or other characters before it on its
     line and a newline character immediately after the name, even at the end of
     the file.	Other lines are ignored and may be used for comments.
  11. If /var/at/at.allow does not exist, /var/at/at.deny is checked, every
     username not mentioned in it is then allowed to use at.
  12. If neither exists, only the superuser is allowed use of at.  This is the
     default configuration.
  13. Time can also be specified as: [now] +
     count time-units, where the time-units can be minutes, hours, days, weeks,
     months or years and at may be told to run the job today by suffixing the
     time with today and to run the job tomorrow by suffixing the time with
     tomorrow.
- **考据注**：FreeBSD 15.2 at(1) 手册页 ascii 本（2027-01-02 curl 直取，7,292 字节；页脚 FreeBSD 15.2／September 18, 2023）。查重：库内 source_url 无 query=at&sektion=1 相关行（at.allow、batch、atq、atrm、atrun、crontab 关键词皆零条），新建。记：NAME 行列 at, batch, atq, atrm 四名；-t 选项 POSIX 时间格式 [[CC]YY]MMDDhhmm[.SS]；-q 选项 c 队列为 at 默认、E 队列为 batch 默认、大写队列视同提交到 batch；FILES 列 /var/at/jobs、/var/at/spool、/var/at/at.allow、/var/at/at.deny、/var/at/jobs/.lockfile；权限三态（at.allow 存在／at.deny 存在／两者皆无）；IMPLEMENTATION NOTES 记 at 经 cron(8) 每五分钟调用 atrun(8) 实现；BUGS 记 2038 告警与 at／batch 不适用于资源争用。
- **考据日期**：2027-01-02（V60 补证批 b250；official_doc／L3）
