# SU(1)：su -- substitute user identity（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=su&sektion=1&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b253；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=su&sektion=1&format=ascii>
- **quote（逐字，9 处）**：
  1. By default, the environment is unmodified with the exception of USER, HOME,
     and SHELL.  HOME and SHELL are set to the target login's default values.
  2. -l      Simulate a full login.  The environment is discarded except for
	     HOME, SHELL, PATH, TERM, and USER.  HOME and SHELL are modified as
	     above.  USER is set to the target login.  PATH is set to
	     "/bin:/usr/bin".  TERM is imported from your current environment.
  3. -m      Leave the environment unmodified.	The invoked shell is your login
	     shell, and no directory changes are made.	As a security
	     precaution, if the target user's shell is a non-standard shell (as
	     defined by getusershell(3)) and the caller's real uid is non-zero,
	     su will fail.
  4. The -l (or -) and -m options are mutually exclusive; the last one specified
     overrides any previous ones.
  5. TERM  Provides terminal type which may be retained for the substituted user
	   ID.
  6. The su utility requests appropriate user credentials via PAM and switches
     to that user ID (the default user is the superuser).  A shell is then
     executed.
  7. PAM is used to set the policy su will use.  In particular, by default only
     users in the "wheel" group can switch to UID 0 ("root").  This group
     requirement may be changed by modifying the "pam_group" section of
     /etc/pam.d/su.
  8. su -m operator -c poweroff
	    Starts a shell as user operator, and runs the command poweroff.  You
	    will be asked for operator's password unless your real UID is 0.
	    Note that the -m option is required since user "operator" does not
	    have a valid shell by default.
  9. /etc/pam.d/su  PAM configuration for su.
- **考据注**：FreeBSD 15.2 su(1) 手册页 ascii 本（2027-01-02 curl 直取，5,176 字节；页脚 FreeBSD 15.2／June 11, 2025）。查重：库内仅 10955（query=su&sektion=1，FreeBSD 13.2 卡片，无 format=ascii），URL 不同且本件为 ascii 实取本，新建。记：DESCRIPTION 列 PAM 凭据与 wheel 组门控（改 /etc/pam.d/su 的 pam_group 段）；默认环境仅 USER、HOME、SHELL 例外；-l 环境仅留 HOME、SHELL、PATH、TERM、USER，PATH 置 "/bin:/usr/bin"；-m 环境不变、非标准 shell 且调用者真实 uid 非零时失败；-l 与 -m 互斥、后者覆盖前者；ENVIRONMENT 节列 TERM 为可保留的终端类型；FILES 节仅列 /etc/pam.d/su；EXAMPLES 节含 su -m operator -c poweroff 与 shutdown 两例。
- **考据日期**：2027-01-02（V60 补证批 b253；official_doc／L3）
