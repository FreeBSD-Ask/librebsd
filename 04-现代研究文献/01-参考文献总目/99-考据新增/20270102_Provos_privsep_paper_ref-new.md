# Preventing Privilege Escalation（第 12 届 USENIX 安全研讨会论文，HTML 版） 引用卡

- **性质**：Niels Provos, Markus Friedl, Peter Honeyman 页面（`https://www.usenix.org/events/sec03/tech/full_papers/provos_et_al/provos_et_al_html/index.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b258；source_url 四键查重见考据注）
- **source_url**：<https://www.usenix.org/events/sec03/tech/full_papers/provos_et_al/provos_et_al_html/index.html>
- **quote（逐字，11 处）**：
  1. A privilege separated service can be in one of two phases:

 Pre-Authentication Phase: A user has contacted a system service
but is not yet authenticated. In this case, the unprivileged child
has no process privileges and no rights to access the file system.
  2. To prevent access to the file
system, the child changes the root of its file system to an empty
directory in which it is not allowed to create any files.
  3. She may attempt to use system calls that change the file system,
for example to create named pipes for interprocess communication or
device nodes. However, as a non-root user the slave process has
its file system root set to an empty read-only directory that the
adversary can not escape from.
  4. To find an appropriate group
the server consults the /etc/moduli file. However, because the
slave has no privileges to access the file system, it can not open the
file itself, so, it issues an informational request to
the monitor.
  5. Programming
errors occurring in the unprivileged parts can no longer be abused to
gain unauthorized privileges.
  6. The SSH-1 Daemon CRC32 Compensation Attack Detector
Vulnerability permits an adversary to gain superuser privileges
remotely without authenticating to the systems [31]. The
problem is caused by an integer overflow in a function that processes
network packets. With privilege separation, this function is executed
without any privileges, which makes it impossible for an adversary to
directly compromise the system.
  7. If the operating system does not
support file descriptor passing, privilege separation perforce ends
after the pre-authentication phase. To fully support the change of
identify request shared memory is required.
  8. We describe an
implementation of privilege separation that does not require special
support from the operating system kernel and as such may be
implemented on almost any Unix-like operating system.
  9. Using an alternative design, we can avoid the change of identity
request and shared memory. Instead of using only two processes:
monitor and slave, we use three processes: one monitor process and two
slave processes.
  10. We show that bugs in OpenSSH that led to
system compromise are completely contained by privilege separation.
  11. The adversary could send badly formatted requests in the hope of
exploiting programming errors in the monitor. For that reason, it is
important to carefully audit the interface to the monitor. In the
current implementation, the monitor imposes strict checks on all
requests.
- **考据注**：本件为第 12 届 USENIX 安全研讨会（2003 年 8 月，华盛顿特区）论文《Preventing Privilege Escalation》的官方 HTML 版（jLaTeX2HTML 单页，含摘要、第 1—9 节与参考文献）。查重：references_fulltext.duckdb 内 12986 为同会议同第一作者的另一篇论文（provos.pdf，《Improving Host Security with System Call Policies》，systrace），12984 为 CITI 的 privsep 项目页（privsep.html）；论文本身无同 URL 条目，99-考据新增 与 01-参考文献总目 亦无同源卡片，故新建。页面记特权分离的原则（监视进程与从进程、认证前与认证后两阶段）、OpenSSH 的实现（chroot 到空目录、uid/gid 改为未用用户、请求分信息性、能力、身份变更三类）、安全分析（代码行数表、CRC32 漏洞等历史漏洞的收窄）与移植条件（文件描述符传递、共享内存）。引文取页面抽取文本，逐字未改。
- **考据日期**：2027-01-02（V60 补证批 b258；academic_work／L3）
