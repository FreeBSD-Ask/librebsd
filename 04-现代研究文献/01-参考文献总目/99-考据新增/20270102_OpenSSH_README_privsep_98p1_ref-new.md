# OpenSSH README.privsep（V_9_8_P1 修订，单二进制两进程模型） 引用卡

- **性质**：The OpenSSH Project 页面（`https://raw.githubusercontent.com/openssh/openssh-portable/V_9_8_P1/README.privsep`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b258；source_url 四键查重见考据注）
- **source_url**：<https://raw.githubusercontent.com/openssh/openssh-portable/V_9_8_P1/README.privsep>
- **quote（逐字，5 处）**：
  1. Privilege separation is now mandatory.  During the pre-authentication
phase sshd will chroot(2) to "/var/empty" and change its privileges to the
"sshd" user and its primary group.  sshd is a pseudo-account that should
not be used by other daemons, and must be locked and should contain a
"nologin" or invalid shell.
  2. You should do something like the following to prepare the privsep
preauth environment:

	# mkdir /var/empty
	# chown root:sys /var/empty
	# chmod 755 /var/empty
	# groupadd sshd
	# useradd -g sshd -c 'sshd privsep' -d /var/empty -s /bin/false sshd

/var/empty should not contain any files.
  3. On Cygwin, Tru64 Unix and OpenServer only the pre-authentication part
of privsep is supported.  Post-authentication privsep is disabled
automatically (so you won't see the additional process mentioned below).
  4. PAM-enabled OpenSSH is known to function with privsep on AIX, FreeBSD, 
HP-UX (including Trusted Mode), Linux, NetBSD and Solaris.
  5. Privilege separation, or privsep, is method in OpenSSH by which
operations that require root privilege are performed by a separate
privileged monitor process.  Its purpose is to prevent privilege
escalation by containing corruption to an unprivileged process.
More information is available at:
	http://www.citi.umich.edu/u/provos/ssh/privsep.html
- **考据注**：本件为 openssh-portable 标签 V_9_8_P1 的 README.privsep（GitHub raw 原文），记多二进制改造之前的降权分离设计：强制化、认证前 chroot(2) 至 /var/empty 并降为 sshd 用户与主组、/var/empty 不应包含任何文件、configure 两选项、PAM 已知可用平台与仅认证前的平台。查重：库内无此修订条目，故新建；与 r2 为同一文档的两个修订，分列以见模型之迁。引文取 raw 原文，句后双空格与制表符原样保留。
- **考据日期**：2027-01-02（V60 补证批 b258；official_doc／L3）
