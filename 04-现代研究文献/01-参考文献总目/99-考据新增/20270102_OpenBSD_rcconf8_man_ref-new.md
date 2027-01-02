# rc.conf(8)：rc.conf, rc.conf.local -- system daemon configuration database（OpenBSD 手册页） 引用卡

- **性质**：The OpenBSD Project 页面（`https://man.openbsd.org/rc.conf.8`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b256；source_url 四键查重见考据注）
- **source_url**：<https://man.openbsd.org/rc.conf.8>
- **quote（逐字，1 处）**：
  1. It is advisable to leave
rc.conf
untouched, and instead create and edit a new
rc.conf.local
file or use the
rcctl(8)
utility. Since only the last assignment to any variable takes effect,
variables set in this file override variables previously set in
rc.conf
.
- **考据注**：OpenBSD rc.conf(8) 手册页 HTML 页（2027-01-02 curl 直取，14,840 字节；页脚 OpenBSD-current／September 25, 2022）。查重：库内 rc.conf.8 零条，新建。记：rc.conf 为系统守护进程配置数据库，由 rc(8) 在启动早期及每次执行 rc.d(8) 脚本时读取；宜不动 rc.conf，另建 rc.conf.local 或用 rcctl(8)；同一变量最后一次赋值生效；引文按项目抽取式（行内标签独立成行）逐字保留。
- **考据日期**：2027-01-02（V60 补证批 b256；official_doc／L3）
