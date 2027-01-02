# Sendmail 8.12.3 cf/README - Introduction And Example 引用卡

- **性质**：Eric Allman / The Sendmail Consortium 页面（`https://www.sendmail.org/~ca/email/doc8.12/cf/m4/intro.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b238；source_url 四键查重见考据注）
- **source_url**：<https://www.sendmail.org/~ca/email/doc8.12/cf/m4/intro.html>
- **quote（逐字，2 处）**：
  1. Configuration files are contained in the subdirectory "cf", with a
suffix ".mc". They must be run through "m4" to produce a ".cf" file.
  2. BE SURE YOU CUSTOMIZE THESE FILES!
They have some
Berkeley-specific assumptions built in, such as the name
of their UUCP-relay. You'll want to create your own
domain description, and use that in place of
domain/Berkeley.EDU.m4.
- **考据注**：本件是 sendmail 8.12.3 的 cf/README 的 Introduction And Example 页（HTML，经页面抽取为文本，页脚 $Date: 2002/04/03）。查重：库内 source_url 无此 URL，V60 树内 grep 0 命中。页面记配置文件在 cf 子目录、后缀 .mc、须经 m4 生成 .cf，并告诫样例自带 Berkeley 特定假设、须自建域描述。
- **考据日期**：2027-01-02（V60 补证批 b238；official_doc／L3）
