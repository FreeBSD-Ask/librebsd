# OpenSSH README.privsep（openssh-portable 主分支，三二进制模型） 引用卡

- **性质**：The OpenSSH Project 页面（`https://raw.githubusercontent.com/openssh/openssh-portable/master/README.privsep`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b258；source_url 四键查重见考据注）
- **source_url**：<https://raw.githubusercontent.com/openssh/openssh-portable/master/README.privsep>
- **quote（逐字，6 处）**：
  1. Privilege separation, or privsep, is a method in OpenSSH by which
operations that require root privilege are performed by a separate
privileged monitor process. Its purpose is to prevent privilege
escalation and mitigate attacks by:

 - reducing the privileged attack surface by performing most
   operations involving untrusted data in unprivileged code,
 - facilitating OS-level sandboxing of the components that are most
   exposed to attack,
 - reducing information-sharing between privileged and
   unprivileged code, and
 - containing attacks as much as possible to the unprivileged
   process, should they occur.
  2. 

    --with-privsep-path=/path

Controls the directory that sshd-auth will chroot(2) to before
dropping privileges. This directory should be empty, not shared
with other system accounts and not readable or writable by the
sandbox user. The default privsep path is "/var/empty".
  3. 

    --with-privsep-user=user

Specifies the unprivileged user that sshd-auth will switch to
before it starts handling untrusted data. This user must not be
shared with any other system service, should own no files, should
have a locked password, a shell that denies access (such as
/bin/nologin or /bin/false) and the home directory set to the
privilege separation path. For most platforms the default user is
"sshd".
  4. On some platforms, only the pre-authentication part of privsep is
supported, and the post-authentication part is disabled due to lack
of support from the operating system.
  5. sshd-auth is the network-facing process that implements the initial
key agreement and authentication phase of the SSH protocol. It is
started with privilege, but will sandbox and/or chroot(2) itself
and drop privilege to an unprivileged account before processing
any network traffic.
  6. The monitor process implements a loose state machine that enforces
the required structure and order of operations that sshd-auth may
request.
- **考据注**：本件为 openssh-portable 仓库主分支的 README.privsep（GitHub raw 原文），记现行降权分离设计：三二进制（sshd 监听、sshd-session 监视、sshd-auth 网络面）与认证前／认证后两幅进程图，目的四条，--with-sandbox、--with-privsep-user、--with-privsep-path 编译选项，平台支持面。查重：库内无 README.privsep 条目（12311 为 portable.html，13102 为 sshd_config(5)，12984 为 privsep.html），故新建。引文取 raw 原文，行内空白（含制表符）原样保留。
- **考据日期**：2027-01-02（V60 补证批 b258；official_doc／L3）
