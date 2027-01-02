# Berkeley DB（FREENIX Track: 1999 USENIX Annual Technical Conference 论文） 引用卡

- **性质**：Michael A. Olson, Keith Bostic, Margo Seltzer 页面（`https://www.usenix.org/legacy/publications/library/proceedings/usenix99/full_papers/olson/olson.pdf`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b211；source_url 四键查重见考据注）
- **source_url**：<https://www.usenix.org/legacy/publications/library/proceedings/usenix99/full_papers/olson/olson.pdf>
- **quote（逐字，14 处）**：
  1. At roughly the same time, Seltzer and Olson developed a prototype transaction system based on Berkeley DB, called LIBTP [Selt92], but never released the code.
  2. Sleepycat released version 2.1 of Berkeley DB in mid-1997 with important new features, including support for concurrent access to databases.
  3. Berkeley DB is the embedded data manager in the majority of deployed directory servers today, including LDAP servers from Netscape, MessageDirect (formerly Isode), and others.
  4. Sleepycat makes compiled libraries and general binary distributions available to customers for a fee.
  5. The software is distributed as a library that can be linked directly into an application.
  6. By mid-1996, users wanted commercial support for the software. In response, Bostic and Seltzer formed Sleepycat Software.
  7. Berkeley DB runs on any operating system with a POSIX 1003.1 interface [IEEE96], which includes virtually every UNIX system.
  8. The source code includes build support for all supported platforms.
  9. It is not a database server that handles network requests. It is not an SQL engine that executes queries.
  10. Berkeley DB is embedded in a variety of proprietary and Open Source software packages.
  11. In response to customer demand, Berkeley DB 2.5 introduced support for the XA standard [Open94].
  12. The 4.4BSD UNIX release included Berkeley DB 1.85 in 1992.
  13. The first general release of Berkeley DB, in 1991, included some interface changes and a new B+tree access method.
  14. Sleepycat distributes Berkeley DB as an Open Source product. The company collects license fees for certain uses of the software and sells support and services.
- **考据注**：查重：库内无 usenix.org 本件来源（references_fulltext.duckdb reference.source_url 查无；另有 ref2445 同题论文 2007 IEEE DEBulletin 与 ref2446 ACM Queue 访谈，均无全文，非本件）。本件为 USENIX 官方存档的 FREENIX 1999 论文 PDF（Olson、Bostic、Seltzer，Sleepycat Software），逐字取自 pdftotext 抽取文本（空白归一）。论文记 LIBTP 原型未发布、2.1 版（1997 年中）加并发访问、Netscape LDAP 服务器以 Berkeley DB 为嵌入式数据管理器、收费二进制分发、POSIX 1003.1 可移植等。
- **考据日期**：2027-01-01（V60 补证批 b211；academic_work／L3）
