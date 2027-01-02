# Sudoers Manual：sudoers -- default sudo security policy plugin（sudo.ws 上游官方手册页） 引用卡

- **性质**：Todd C. Miller 页面（`https://www.sudo.ws/docs/man/sudoers.man/`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b254；source_url 四键查重见考据注）
- **source_url**：<https://www.sudo.ws/docs/man/sudoers.man/>
- **quote（逐字，15 处）**：
  1. A user specification determines which commands a user may run (and as what user) on specified hosts.
  2. The basic structure of a user specification is “who where = (as_whom) what”.
  3. It is possible to include other sudoers files from within the sudoers file currently being parsed using the @include and @includedir directives.
  4. The @includedir directive can be used to create a sudoers.d directory that the system package manager can drop sudoers file rules into as part of package installation.
  5. If a Cmnd has associated command line arguments, the arguments in the Cmnd must match those given by the user on the command line.
  6. When matching the command line arguments, however, a slash does get matched by wildcards since command line arguments may contain arbitrary strings and not just path names.
  7. Wildcards in command line arguments should be used with care. Wildcards can match any character, including white space. In most cases, it is safer to use a regular expression to match command line arguments.
  8. Per-command entries may not include command line arguments. If you need to specify arguments, define a Cmnd_Alias and reference that instead.
  9. Starting with version 1.9.10, it is possible to use regular expressions for path names and command line arguments.
  10. logfile Path to the sudo log file (not the syslog log file). Setting a path turns on logging to a file; negating this option turns it off. By default, sudo logs via syslog.
  11. syslog_badpri Syslog priority to use when the user is not allowed to run a command or when authentication is unsuccessful. Defaults to alert.
  12. syslog_goodpri Syslog priority to use when the user is allowed to run a command and authentication is successful. Defaults to notice.
  13. sudoers is also capable of running a command in a pseudo-terminal and logging input and/or output. The standard input, standard output, and standard error can be logged even when not associated with a terminal.
  14. log_input If set, sudo will run the command in a pseudo-terminal (if sudo was run from a terminal) and log all user input.
  15. syslog Syslog facility if syslog is being used for logging (negate to disable syslog logging). Defaults to auth.
- **考据注**：sudo.ws 官方 sudoers 手册页（HTML 渲染；2027-01-02 curl 直取，365,954 字节；标签剥离、空白归一后读出）。查重：库内 source_url 无 sudo.ws/docs/man/sudoers.man 行；同一手册的 FreeBSD ports 渲染本（1.9.17p2 ascii）已由 b253 登为 ref13661，其 fulltext 只含 7 处引文（均已被 b253 认领），本节所需条文（用户规范结构、@include、参数匹配、logfile 与 syslog 优先级、I/O 记录）不在其中，故另建上游页 ref。记：User specification 节记用户规范定义与 who where = (as_whom) what 结构；Including other files 节记 @include 与 @includedir；Cmnd_List 段记参数为空串只许不带参数运行；Wildcards 与 Regular expressions 节记通配与正则二途；Logging 节记伪终端 I/O 记录；logfile 项记默认经 syslog；syslog_badpri／syslog_goodpri 默认 alert／notice；log_input 与 log_output 默认关闭。与 1.9.17p2 渲染本之别：syslog 项默认值上游页作 auth（configure 默认），1.9.17p2 本作 authpriv。
- **考据日期**：2027-01-02（V60 补证批 b254；official_doc／L3）
