# Sendmail 8.12.3 cf/README - Domains 引用卡

- **性质**：Eric Allman / The Sendmail Consortium 页面（`https://www.sendmail.org/~ca/email/doc8.12/cf/m4/domains.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b238；source_url 四键查重见考据注）
- **source_url**：<https://www.sendmail.org/~ca/email/doc8.12/cf/m4/domains.html>
- **quote（逐字，2 处）**：
  1. You will probably want to collect domain-dependent defines into one
file, referenced by the DOMAIN macro. For example, the Berkeley
domain file includes definitions for several internal distinguished
hosts:
  2. You do not have to define a domain -- in particular, if you are a
single machine sitting off somewhere, it is probably more work than
it's worth. This is just a mechanism for combining "domain dependent
knowledge" into one place.
- **考据注**：本件是 sendmail 8.12.3 的 cf/README 的 Domains 页（HTML，经页面抽取为文本，页脚 $Date: 2002/04/03）。查重：references_fulltext 库 source_url 含 sendmail 的 13 条无此 URL，V60 树内 grep 该 URL 0 命中（新源；apply 时按 sha256／source_url 二次查重）。页面记域相关定义宜收于一个文件、由 DOMAIN 宏引用，并称域文件只是把域相关常识合到一处的机制。
- **考据日期**：2027-01-02（V60 补证批 b238；official_doc／L3）
