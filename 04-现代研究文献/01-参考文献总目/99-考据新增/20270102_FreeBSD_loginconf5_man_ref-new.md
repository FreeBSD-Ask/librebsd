# LOGIN.CONF(5)：login.conf -- login class capability database（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=login.conf&sektion=5&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b255；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=login.conf&sektion=5&format=ascii>
- **quote（逐字，6 处）**：
  1. The host.allow and host.deny entries are comma separated lists used for
     checking remote access to the system, and consist of a list of hostnames
     and/or IP addresses against which remote network logins are checked.
  2. The times.allow and times.deny entries consist of a comma-separated list of
     time periods during which the users in a class are allowed to be logged in.
     These are expressed as one or more day codes followed by a start and end
     times expressed in 24 hour format, separated by a hyphen or dash.
  3. The ttys.allow and ttys.deny entries contain a comma-separated list of tty
     devices (without the /dev/ prefix) that a user in a class may use to access
     the system, and/or a list of ttygroups (See getttyent(3) and ttys(5) for
     information on ttygroups).
  4. Note that login(1) enforces only that the actual login falls within periods
     allowed by these entries.	Further enforcement over the life of a session
     requires a separate daemon to monitor transitions from an allowed period to
     a non-allowed one.
  5. login-backoff    number	3	  The number of login attempts allowed
					  before the backoff delay is inserted
					  after each subsequent attempt.  The
					  backoff delay is the number of tries
					  above login-backoff multiplied by 5
					  seconds.
     login-retries    number	10	  The number of login attempts allowed
					  before the login fails.
  6. The file login.conf first appeared in FreeBSD 2.1.5.
- **考据注**：FreeBSD 15.2 login.conf(5) 手册页 ascii 本（2027-01-02 curl 直取，17,787 字节；页脚 FreeBSD 15.2／May 27, 2026）。查重：库内 source_url 仅 11165（query=login.conf&sektion=5&manpath=FreeBSD+15.0-RELEASE，无 fulltext），URL 不同，新建 ascii 本。记：AUTHENTICATION 节列 host.allow/host.deny、times.allow/times.deny、ttys.allow/ttys.deny、login-backoff 默认 3、login-retries 默认 10；记 login(1) 只在登录时判定时段，会话全程须另设守护进程；HISTORY 记首见于 FreeBSD 2.1.5。
- **考据日期**：2027-01-02（V60 补证批 b255；official_doc／L3）
