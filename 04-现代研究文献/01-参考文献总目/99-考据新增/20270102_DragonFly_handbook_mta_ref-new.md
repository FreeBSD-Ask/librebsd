# DragonFlyBSD: mta — Switching Mail Transfer Agents 引用卡

- **性质**：DragonFly BSD Project 页面（`https://www.dragonflybsd.org/handbook/mta/`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b241；source_url 四键查重见考据注）
- **source_url**：<https://www.dragonflybsd.org/handbook/mta/>
- **quote（逐字，1 处）**：
  1. Every release of DragonFly BSD up to and including Release 4.0 came with Sendmail configured as the Mail Transfer Agent (MTA). Since Release 1.12, the DragonFly Mail Agent (DMA) has been available in base, but manual configuration has been required to activate it. On 15 March 2015, the default MTA has been switched to DMA in preparation of removing Sendmail version 8.14.5 from the base system.
- **考据注**：本件是 DragonFly BSD 手册 MTA 章（dragonflybsd.org/handbook/mta/，HTML，标签剥离、空白归一后读出）。查重：库内无此 URL，V60 树内 grep 0 命中（新源）。页面记截至 4.0 各发行版以 Sendmail 为 MTA、1.12 起 DMA 在基本系统内，2015 年 3 月 15 日默认 MTA 改为 DMA，为移除 Sendmail 8.14.5 作准备；DMA 不监听 25 端口。
- **考据日期**：2027-01-02（V60 补证批 b241；official_doc／L3）
