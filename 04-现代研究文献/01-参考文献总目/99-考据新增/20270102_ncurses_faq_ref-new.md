# ncurses FAQ（invisible-island.net；Who wrote ncurses?／terminfo 数据库问答段） 引用卡

- **性质**：Thomas E. Dickey / ncurses project 页面（`https://invisible-island.net/ncurses/ncurses.faq.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b225；source_url 四键查重见考据注）
- **source_url**：<https://invisible-island.net/ncurses/ncurses.faq.html>
- **quote（逐字，12 处）**：
  1. UCB, however, stuck with termcap for quite a while (through 4.3BSD at least), merely bringing the termcap manual entry up to date with the SVR2 version of terminfo insofar as possible (I was the editor for the 4.3BSD termcap manual entry).
  2. there is no standard for termcap. That is a drawback to developing applications using termcap. Amusingly enough, many of the termcap capabilities in common use now are defined in terms of terminfo, much like the inch is defined in terms of a centimeter.
  3. Zeyd Ben-Halim started it from a previous package pcurses, written by Pavel Curtis. The first widely-used version (1.8.1 in November 1993) was not much larger than pcurses.
  4. Eric Raymond continued development, apparently starting in late 1993 or early 1994.
  5. Eric added those libraries to ncurses in August 1995, after I had started working with Eric and Zeyd in March 1995, before ncurses 1.9 was released.
  6. The most reliable terminfo database is that distributed with ncurses 5.0, or via followup development patches.
  7. The original process of incorporating terminal descriptions from various sources corrects some errors in the originals, but introduces others (either translation errors, or misconceptions). Besides working to resolve these, from time to time we incorporate new sources.
  8. Unix System V (mid/late-1980s) provided terminfo using a predefined set of terminal capabilities, which used 16-bit integers.
  9. If you wanted to change any of that, you had to modify the curses library and programs. AT&T did that, adding new capabilities, in its series of releases culminating in SVr4.
  10. Vendors probably continued to add capabilities.
  11. In 1999, ncurses 5.0 provided a way to add user-defined capabilities (i.e., no program changes were needed).
  12. As of January 2012, this is still true. A check with infocmp -x -F termtypes.master terminfo.src reports that there are 1807 differences for the entries which the two have in common, as well as 325 entries not in the “master” terminfo database.
- **考据注**：本件为 ncurses 项目 FAQ 页面（invisible-island.net）。查重：库内 ref10858 同 URL，但该 ref 无 fulltext 行（仅卡片 20261116_ncurses_faq_ref-new.md，载 2 处引文，无本批所需之“Who wrote ncurses?”与数据库维护诸段）；本件 2027-01-02 重新取证并载逐字引文，另建一卡以补全文。HTML 抽取后连续空白与换行并作单空格，引文逐字未改。
- **考据日期**：2027-01-02（V60 补证批 b225；official_doc／L3）
