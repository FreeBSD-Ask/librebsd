# A Short Introduction（sudo.ws 官方简介页） 引用卡

- **性质**：Sudo Project 页面（`https://www.sudo.ws/about/intro/`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b254；source_url 四键查重见考据注）
- **source_url**：<https://www.sudo.ws/about/intro/>
- **quote（逐字，4 处）**：
  1. The security policy, the sudoers file, can be configured in such a way that the same sudoers file may be used on multiple machines.
  2. Sudo (su “do”) allows a system administrator to delegate authority to give certain users (or groups of users) the ability to run some (or all) commands as root or another user while providing an audit trail of the commands and their arguments.
  3. Logging of commands run, providing a clear audit trail of who did what.
  4. When used in tandem with the system log daemon (usually syslogd) or sudo’s own log server ( sudo_logsrvd ), sudo can log all commands to a central host (as well as on the local host).
- **考据注**：sudo.ws 官方简介页（HTML；2027-01-02 curl 直取，87,894 字节；标签剥离、空白归一后读出）。查重：库内 source_url 无 sudo.ws/about/intro 行（sudo.ws 仅 ref5932 为 history 页），新建。记：sudo 允许系统管理员把以 root 或他用户运行命令的权限授给用户或用户组，并提供命令及其参数的审计线索；记同一 sudoers 文件可用于多台机器以集中管理；记记录命令运行、审计线索、与 syslogd 或 sudo_logsrvd 配合可汇往中央主机；记 5 分钟凭据缓存。
- **考据日期**：2027-01-02（V60 补证批 b254；official_doc／L3）
