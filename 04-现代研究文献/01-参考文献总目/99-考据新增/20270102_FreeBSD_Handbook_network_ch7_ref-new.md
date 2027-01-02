# FreeBSD Handbook, Chapter 7. Network 引用卡

- **性质**：The FreeBSD Documentation Project 页面（`https://docs.freebsd.org/en/books/handbook/network/`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b234；source_url 四键查重见考据注）
- **source_url**：<https://docs.freebsd.org/en/books/handbook/network/>
- **quote（逐字，2 处）**：
  1. When troubleshooting hardware and software configurations, check the simple things first. Is the network cable plugged in? Are the network services properly configured? Is the firewall configured correctly? Is the NIC supported by FreeBSD? Is the router working correctly?
  2. No route to host messages occur if the system is unable to route a packet to the destination host. This can happen if no default route is specified or if a cable is unplugged. Check the output of netstat -rn and make sure there is a valid route to the host. If there is not, read Gateways and Routes. ping: sendto: Permission denied error messages are often caused by a misconfigured firewall. If a firewall is enabled on FreeBSD but no rules have been defined, the default policy is to deny all traffic, even ping(8). Refer to Firewalls for more information.
- **考据注**：本件是 FreeBSD 文档门户 Handbook 第 7 章 Network 页面（7.7 Troubleshooting 节）的文本抽取件（页面页脚署 Last modified on: June 17, 2026）；卡目录与树内 grep 该 URL 0 命中（新源）。页面 7.7 节记排障先查简单项、No route to host 时查 netstat -rn、ping: sendto: Permission denied 多由防火墙配置错误引起。
- **考据日期**：2027-01-02（V60 补证批 b234；official_doc／L3）
