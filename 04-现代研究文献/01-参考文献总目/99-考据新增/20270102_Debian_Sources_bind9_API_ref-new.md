# Debian Sources API: bind9 引用卡

- **性质**：Debian Project 页面（`https://sources.debian.org/api/src/bind9/`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b247；source_url 四键查重见考据注）
- **source_url**：<https://sources.debian.org/api/src/bind9/>
- **quote（逐字，3 处）**：
  1. {"area":"main","suites":["bookworm","bookworm-proposed-updates"],"version":"1:9.18.49-1~deb12u1"}
  2. {"area":"main","suites":["trixie"],"version":"1:9.20.30-1~deb13u1"}
  3. {"area":"main","suites":["forky","sid"],"version":"1:9.20.32-1"}
- **考据注**：本件是 Debian 源码站（sources.debian.org）的 bind9 源码包 API 返回（JSON 原文）。查重：库内 source_url 含 sources.debian.org 者零条，V60 树内无此 URL，故新建。按 JSON 原文逐字引用（引文为 JSON 子串，非整行）。页面记：bookworm 为 1:9.18.49-1~deb12u1，trixie 为 1:9.20.30-1~deb13u1，sid 为 1:9.20.32-1，版本号带 epoch 前缀 1: 与发行方修订后缀。
- **考据日期**：2027-01-02（V60 补证批 b247；official_doc／L3）
