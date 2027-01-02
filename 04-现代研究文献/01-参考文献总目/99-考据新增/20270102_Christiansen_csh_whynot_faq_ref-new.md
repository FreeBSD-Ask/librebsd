# Csh Programming Considered Harmful（Tom Christiansen，news.answers 定期文章，Version 1.7，1996-10-06） 引用卡

- **性质**：Tom Christiansen 页面（`https://www.faqs.org/faqs/unix-faq/shell/csh-whynot/`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b222；source_url 四键查重见考据注）
- **source_url**：<https://www.faqs.org/faqs/unix-faq/shell/csh-whynot/>
- **quote（逐字，6 处）**：
  1. The following periodic article answers in excruciating detail the frequently asked question "Why shouldn't I program in csh?".
  2. It is available for anon FTP from perl.com in /pub/perl/versus/csh.whynot.gz
  3. Resolved: The csh is a tool utterly inadequate for programming, and its use for such purposes should be strictly banned!
  4. The most common problem encountered in csh programming is that you can't do file-descriptor manipulation. All you are able to do is redirect stdin, or stdout, or dup stderr into stdout. Bourne-compatible shells offer you an abundance of more exotic possibilities.
  5. While some vendors have fixed some of the csh's bugs (the tcsh also does much better here), many have added new ones. Most of its problems can never be solved because they're not actually bugs per se, but rather the direct consequences of braindead design decisions. It's inherently flawed.
  6. Do yourself a favor, and if you *have* to write a shell script, do it in the Bourne shell. It's on every UNIX system out there. However, behavior can vary.
- **考据注**：faqs.org 的 unix-faq/shell/csh-whynot 页（2027-01-02 curl 直取，HTML pre 段抽取）；库内 source_url 四键查重未见同 URL（2027-01-02 references_fulltext.duckdb 的 reference 表查重 0 行，库内 whynot 相关 source_url 为空）。记开篇问答句式、匿名 FTP 取用句（perl.com /pub/perl/versus/csh.whynot.gz）、决议句、第 1 节 FILE DESCRIPTORS 正文、第 8 节 SUMMARY 正文与末节建议句。
- **考据日期**：2027-01-02（V60 补证批 b222；web_archive／L3）
