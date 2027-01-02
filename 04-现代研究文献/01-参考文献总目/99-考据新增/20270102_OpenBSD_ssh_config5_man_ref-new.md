# ssh_config(5) - OpenBSD manual pages 引用卡

- **性质**：The OpenBSD Project 页面（`https://man.openbsd.org/ssh_config.5`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b234；source_url 四键查重见考据注）
- **source_url**：<https://man.openbsd.org/ssh_config.5>
- **quote（逐字，1 处）**：
  1. This directive is useful in conjunction with nc(1) and its proxy support. For example, the following directive would connect via an HTTP proxy at 192.0.2.0: ProxyCommand /usr/bin/nc -X connect -x 192.0.2.0:8080 %h %p
- **考据注**：本件是 OpenBSD 手册页服务 ssh_config(5) 的页面文本抽取件（OpenBSD-current，页脚署 December 31, 2026）；卡目录与树内 grep 该 URL 0 命中（新源）。页面 ProxyCommand 段以 nc(1) 的代理支持为例，给出 /usr/bin/nc -X connect -x 192.0.2.0:8080 %h %p 的配置例。
- **考据日期**：2027-01-02（V60 补证批 b234；official_doc／L3）
