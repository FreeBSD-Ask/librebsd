# Csh Programming Considered Harmful 引用卡

- **性质**：Tom Christiansen 页面（`https://www.faqs.org/faqs/unix-faq/shell/csh-whynot/`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b221；source_url 四键查重见考据注）
- **source_url**：<https://www.faqs.org/faqs/unix-faq/shell/csh-whynot/>
- **quote（逐字，6 处）**：
  1. Resolved: The csh is a tool utterly inadequate for programming, 
and its use for such purposes should be strictly banned!
  2. The csh is seductive because the conditionals are more C-like, so the path
of least resistance is chosen and a csh script is written.  Sadly, this is
a lost cause, and the programmer seldom even realizes it, even when they
find that many simple things they wish to do range from cumbersome to
impossible in the csh.
  3. Do yourself a favor, and if you *have* to write a shell script, do it in the 
Bourne shell.  It's on every UNIX system out there.  However, behavior 
can vary.
  4. The Plan 9 shell, rc, is much cleaner in its parsing and evaluation; it is
not widely available, so you'd be significantly sacrificing portability.
  5. When 1003.2 becomes a real standard that companies
are forced to adhere to, then we'll be in much better shape.  Until
then, we'll be stuck with bug-incompatible versions of the sh lying about.
  6. I am continually shocked and dismayed to see people write test cases,
install scripts, and other random hackery using the csh.  Lack of
proficiency in the Bourne shell has been known to cause errors in /etc/rc
and .cronrc files, which is a problem, because you *must* write these files
in that language.
- **考据注**：本件是 comp.answers 定期文章《Csh Programming Considered Harmful》（Tom Christiansen，1996-10-06，Newsgroups 含 comp.unix.shell 等）在 faqs.org 的存档页文本抽取件；库内 %csh-whynot% 查重 0 行（新源）。页面头记 Date: 6 Oct 1996、Message-ID 与 Xref，正文分八节（FILE DESCRIPTORS 至 SUMMARY）。
- **考据日期**：2027-01-02（V60 补证批 b221；newsgroup-post／L3）
