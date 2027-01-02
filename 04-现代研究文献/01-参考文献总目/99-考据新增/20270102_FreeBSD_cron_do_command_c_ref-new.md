# do_command.c：FreeBSD 源码树 cron(8) 作业执行与输出投递（usr.sbin/cron/cron） 引用卡

- **性质**：The FreeBSD Project 页面（`https://cgit.freebsd.org/src/plain/usr.sbin/cron/cron/do_command.c`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b249；source_url 四键查重见考据注）
- **source_url**：<https://cgit.freebsd.org/src/plain/usr.sbin/cron/cron/do_command.c>
- **quote（逐字，4 处）**：
  1. 	/* use PAM to see if the user's account is available,
	 * i.e., not locked or expired or whatever.  skip this
	 * for system tasks from /etc/crontab -- they can run
	 * as any user.
	 */
	if (strcmp(u->name, SYS_NAME)) {	/* not equal */
  2. 		pam_err = pam_acct_mgmt(pamh, PAM_SILENT);
		/* Expired password shouldn't prevent the job from running. */
		if (pam_err != PAM_SUCCESS && pam_err != PAM_NEW_AUTHTOK_REQD) {
			log_it(usernm, getpid(), "USER", "account unavailable");
  3. 		/* u->name keeps crontab owner name while LOGNAME is the name
		 * of user to run command on behalf of.  they should be the
		 * same for a task from a per-user crontab.
		 */
		if (strcmp(u->name, usernm)) {
			log_it(usernm, getpid(), "username ambiguity", u->name);
			exit(ERROR_EXIT);
		}
  4. 	/*
	 * read output from the grandchild.  it's stderr has been redirected to
	 * it's stdout, which has been redirected to our pipe.  if there is any
	 * output, we'll be mailing it to the user whose crontab this is...
	 * when the grandchild exits, we'll get EOF.
	 */
- **考据注**：FreeBSD 源码树 usr.sbin/cron/cron/do_command.c 的 cgit plain 原文（2027-01-02 curl 直取，21,566 字节；文件头署 Copyright 1988,1990,1993,1994 by Paul Vixie 与 Copyright (c) 1997 by Internet Software Consortium）。查重：库内 cgit.freebsd.org 的 cron 源码行零条，新建。记：以 PAM 查账户是否可用（/etc/crontab 系统任务跳过）；pam_acct_mgmt 判定；u->name 与 LOGNAME 一致性校验；仅当孙进程有输出时寄信给表属主或 MAILTO；From／To／Subject／X-Cron-Env 头字段。
- **考据日期**：2027-01-02（V60 补证批 b249；official_doc／L3）
