# SU(1)：su -- substitute user identity（OpenBSD 手册页） 引用卡

- **性质**：The OpenBSD Project 页面（`https://man.openbsd.org/su.1`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b253；source_url 四键查重见考据注）
- **source_url**：<https://man.openbsd.org/su.1>
- **quote（逐字，4 处）**：
  1. All of the real, effective, and saved user and
group IDs as well as all supplementary group IDs are always set according to
the target user.
  2. The TERM environment variable
is always preserved. The rest of the environment remains unmodified by
default.
  3. By default, the shell of the target login is invoked and the
SHELL and HOME environment
variables are set according to the target login, whereas the current working
directory remains unchanged.
  4. Simulate a full login. The shell of the target login is invoked and the
current working directory is changed to the home directory of the target
login. HOME, SHELL,
LOGNAME, and USER are set
to the default values for the target login. PATH
and the umask(2) value are set according to
login.conf(5). Except for preserving TERM,
the rest of the environment is discarded.
- **考据注**：OpenBSD su(1) 手册页（man.openbsd.org，mandoc 生成 HTML；2027-01-02 curl 直取，去标签抽取 6,567 字节文本；页脚 OpenBSD-current／December 22, 2022）。查重：库内 man.openbsd.org/su 零条，新建。记：DESCRIPTION 首段明文记实际、有效与保存的用户和组 ID 及全部附加组 ID 一律按目标用户设置；默认调用目标登录 shell、SHELL 与 HOME 按目标登录设置、当前目录不变、TERM 始终保留、其余环境不变；-l 除 TERM 外丢弃环境；-m 环境不变；BUGS 记 root 带 shell 参数时登录名不可省。
- **考据日期**：2027-01-02（V60 补证批 b253；official_doc／L3）
